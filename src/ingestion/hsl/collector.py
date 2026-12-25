"""Gom du lieu xe buyt Helsinki (HSL HFP v2, MQTT) ra Parquet.

  python -m src.ingestion.hsl.collector                 # su kien tai tram + vi tri xe da loc bot
  python -m src.ingestion.hsl.collector --no-vp         # chi su kien tai tram (nhe nhat)
  python -m src.ingestion.hsl.collector --minutes 5     # chay thu 5 phut

Ket qua: data/bronze/{events,positions}/oday=YYYY-MM-DD/part-*.parquet
Nguon: HSL / Digitransit.
"""
import argparse
import json
import logging
import re
import signal
import ssl
import threading
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import paho.mqtt.client as mqtt
import pyarrow as pa
import pyarrow.parquet as pq

log = logging.getLogger("collector")

# arr/dep: vao/ra ban kinh tram, ars/pde: da toi/san sang roi, pas: chay qua khong dung
STOP_EVENTS = ("arr", "dep", "ars", "pde", "pas")
# geohash_level = muc thay doi vi tri. Muc 0-3 ~ moi khi xe qua o luoi 0,001 do;
# bo muc 4-5 giam khoang 87% ban tin ma broker loc san, khong ton bang thong.
VP_LEVELS = (0, 1, 2, 3)

SCHEMA = pa.schema([
    ("event", pa.string()), ("tst", pa.timestamp("ms", tz="UTC")),
    ("received_at", pa.timestamp("ms", tz="UTC")),
    ("oday", pa.string()), ("start", pa.string()),
    ("route", pa.string()), ("dir", pa.int8()), ("desi", pa.string()),
    ("oper", pa.int32()), ("topic_oper", pa.int32()), ("veh", pa.int32()),
    ("stop", pa.string()), ("next_stop", pa.string()),
    ("lat", pa.float64()), ("long", pa.float64()), ("loc", pa.string()),
    ("spd", pa.float32()), ("hdg", pa.int16()), ("acc", pa.float32()),
    ("odo", pa.int32()), ("dl", pa.int32()), ("drst", pa.int8()),
    ("occu", pa.int16()),
    ("ttarr", pa.timestamp("ms", tz="UTC")), ("ttdep", pa.timestamp("ms", tz="UTC")),
])
INTS = ("oper", "veh", "hdg", "odo", "dl", "drst", "occu")
FLOATS = ("lat", "long", "spd", "acc")
ODAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
START_RE = re.compile(r"^\d{2}:\d{2}$")


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def build_topics(vp=True, routes=None):
    base = "/hfp/v2/journey/ongoing"
    topics = []
    for r in routes or ["+"]:
        topics += [f"{base}/{e}/bus/+/+/{r}/#" for e in STOP_EVENTS]
        if vp:  # .../oper/veh/route/dir/headsign/start/next_stop/level/#
            topics += [f"{base}/vp/bus/+/+/{r}/+/+/+/+/{lv}/#" for lv in VP_LEVELS]
    return topics


def parse_message(topic, payload, now=None):
    """Tra ve (bang, dong). Nem ValueError/KeyError/TypeError neu ban tin hong."""
    p = topic.split("/")
    (key, d), = json.loads(payload).items()
    if not ODAY_RE.match(d["oday"]):  # oday thanh ten thu muc nen phai kiem
        raise ValueError(f"oday sai: {d['oday']!r}")
    row = {c: None for c in SCHEMA.names}
    row.update(event=key.lower(), tst=parse_ts(d["tst"]),
               received_at=now or datetime.now(timezone.utc),
               oday=d["oday"], start=d.get("start"), route=d.get("route"),
               dir=int(d["dir"]), desi=d.get("desi"), topic_oper=int(p[7]),
               stop=None if d.get("stop") is None else str(d["stop"]),
               loc=d.get("loc"),
               ttarr=parse_ts(d.get("ttarr")), ttdep=parse_ts(d.get("ttdep")))
    # headsign co the chua '/', nen chi lay next_stop khi start_time nam dung cho
    if len(p) > 13 and START_RE.match(p[12]):
        row["next_stop"] = p[13] or None
    for c in INTS:
        row[c] = None if d.get(c) is None else int(d[c])
    for c in FLOATS:
        row[c] = None if d.get(c) is None else float(d[c])
    return ("positions" if key == "VP" else "events"), row


class Writer:
    def __init__(self, root):
        self.root = Path(root)
        self.lock = threading.Lock()
        self.buf = defaultdict(list)

    def add(self, table, row):
        with self.lock:
            self.buf[(table, row["oday"])].append(row)

    def flush(self):
        with self.lock:
            buf, self.buf = self.buf, defaultdict(list)
        total = 0
        for (table, oday), rows in buf.items():
            try:
                out = self.root / table / f"oday={oday}"
                out.mkdir(parents=True, exist_ok=True)
                name = f"part-{time.time_ns()}"
                tmp = out / f"_{name}.tmp"
                schema = SCHEMA.remove(SCHEMA.get_field_index("oday"))
                pq.write_table(pa.Table.from_pylist(rows, schema=schema), tmp,
                               compression="zstd")
                tmp.rename(out / f"{name}.parquet")  # khong bao gio de lai file do dang
                total += len(rows)
            except OSError as e:  # vd het dia: giu lai de lan sau ghi tiep
                log.error("Khong ghi duoc %s/%s: %s", table, oday, e)
                with self.lock:
                    self.buf[(table, oday)] = rows + self.buf[(table, oday)]
        return total


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--out", default="data/bronze")
    a.add_argument("--no-vp", action="store_true", help="khong lay vi tri xe")
    a.add_argument("--routes", help="chi lay cac route_id nay, vd 2550,1018")
    a.add_argument("--flush-seconds", type=float, default=300)
    a.add_argument("--minutes", type=float, help="tu dung sau N phut")
    a.add_argument("--stale-seconds", type=float, default=120,
                   help="ket noi lai neu im lang qua lau")
    a.add_argument("--host", default="mqtt.hsl.fi")
    a.add_argument("--port", type=int, default=8883)
    a.add_argument("--no-tls", action="store_true", help="chi de test")
    args = a.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    routes = args.routes.split(",") if args.routes else None
    topics = build_topics(not args.no_vp, routes)
    writer, stop = Writer(args.out), threading.Event()
    stats = {"ok": 0, "bad": 0, "last": time.monotonic()}

    def on_connect(client, _u, _f, reason, _p):
        if reason.is_failure:
            log.error("Ket noi that bai: %s", reason)
            return
        log.info("Da ket noi, dang ky %d topic", len(topics))
        client.subscribe([(t, 0) for t in topics])  # dang ky lai moi lan noi lai

    def on_disconnect(_c, _u, _f, reason, _p):
        if not stop.is_set():
            log.warning("Mat ket noi (%s), se tu noi lai", reason)

    def on_message(_c, _u, msg):
        stats["last"] = time.monotonic()
        try:
            writer.add(*parse_message(msg.topic, msg.payload))
            stats["ok"] += 1
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as e:
            stats["bad"] += 1
            if stats["bad"] <= 5:
                log.warning("Bo ban tin hong: %r | %s", e, msg.payload[:200])

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect, client.on_disconnect = on_connect, on_disconnect
    client.on_message = on_message
    if not args.no_tls:
        client.tls_set(cert_reqs=ssl.CERT_REQUIRED)
    client.reconnect_delay_set(1, 60)
    for s in (signal.SIGINT, signal.SIGTERM):
        signal.signal(s, lambda *_: stop.set())

    client.connect_async(args.host, args.port, keepalive=60)
    client.loop_start()
    t0 = last_flush = time.monotonic()
    while not stop.wait(0.5):
        now = time.monotonic()
        if now - last_flush >= args.flush_seconds:
            n, last_flush = writer.flush(), now
            log.info("Ghi %d dong | tong %d | hong %d", n, stats["ok"], stats["bad"])
        if now - stats["last"] > args.stale_seconds:
            log.warning("Khong co ban tin trong %.0fs, noi lai", now - stats["last"])
            stats["last"] = now
            try:
                client.reconnect()
            except OSError as e:
                log.warning("Chua noi lai duoc: %s", e)
        if args.minutes and now - t0 >= args.minutes * 60:
            break
    stop.set()
    client.disconnect()
    client.loop_stop()
    n = writer.flush()
    log.info("Dung. Ghi not %d dong | tong %d | hong %d", n, stats["ok"], stats["bad"])


if __name__ == "__main__":
    main()
