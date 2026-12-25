"""Xem nhanh du lieu da gom: so dong, so xe, dung luong va khoang trong moi ngay."""
import sys
from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq

root = Path(sys.argv[1] if len(sys.argv) > 1 else "data/bronze")
GAP_MIN = 10
for table in ("events", "positions"):
    print(f"\n== {table} ==")
    for day in sorted((root / table).glob("oday=*")):
        files = sorted(day.glob("part-*.parquet"))
        if not files:
            continue
        t = pq.ParquetDataset(files).read(
            columns=["received_at", "topic_oper", "veh", "route"])
        ts = sorted(t["received_at"].cast("int64").to_pylist())
        gaps = [(b - a) / 60000 for a, b in zip(ts, ts[1:]) if b - a > GAP_MIN * 60000]
        buses = t.group_by(["topic_oper", "veh"]).aggregate([]).num_rows
        mb = sum(f.stat().st_size for f in files) / 1e6
        print(f"{day.name[5:]}: {t.num_rows:>10,} dong | {buses:>5} xe | "
              f"{pc.count_distinct(t['route']).as_py():>4} tuyen | {mb:8.1f} MB | "
              f"{len(gaps)} khoang trong > {GAP_MIN} phut"
              + (f" (dai nhat {max(gaps):.0f} phut)" if gaps else ""))
