"""Cat mot mau nho tu du lieu that de dua len git, giup viet va test code khi khong co du lieu day du.

  python -m src.ingestion.hsl.make_sample                     # ngay moi nhat co du lieu, 3 tuyen
  python -m src.ingestion.hsl.make_sample --oday 2026-12-28 --routes 2550,1018

Ket qua: tests/data/hsl_sample/{events,positions}.parquet va gtfs/*.txt
Mau nay chi de kiem tra code chay dung, KHONG dung de bao cao ket qua mo hinh.
"""
import argparse
import shutil
import tempfile
import zipfile
from datetime import date
from pathlib import Path

import duckdb

OUT = Path("tests/data/hsl_sample")
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def q(p):
    return str(p).replace("\\", "/").replace("'", "''")


def cut_hfp(con, bronze, oday, n_routes, routes, out):
    src = f"read_parquet('{q(bronze)}/{{t}}/oday={oday}/part-*.parquet', union_by_name=true)"
    if not routes:
        routes = [r[0] for r in con.execute(
            f"SELECT route FROM {src.format(t='events')} WHERE route IS NOT NULL "
            "GROUP BY route ORDER BY count(*) DESC, route LIMIT ?", [n_routes]).fetchall()]
    names = ",".join("'" + r.replace("'", "''") + "'" for r in routes)
    out.mkdir(parents=True, exist_ok=True)
    for t in ("events", "positions"):
        if not list((Path(bronze) / t / f"oday={oday}").glob("part-*.parquet")):
            continue
        con.execute(f"COPY (SELECT *, '{oday}' AS oday FROM {src.format(t=t)} "
                    f"WHERE route IN ({names}) ORDER BY tst) "
                    f"TO '{q(out / (t + '.parquet'))}' (FORMAT parquet, COMPRESSION zstd)")
    return routes


def cut_gtfs(con, zip_path, oday, routes, out):
    out.mkdir(parents=True, exist_ok=True)
    d = date.fromisoformat(oday)
    ymd, wd = d.strftime("%Y%m%d"), WEEKDAYS[d.weekday()]
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(zip_path) as z:
        have = set()
        for n in ("routes", "trips", "stop_times", "stops", "shapes", "calendar", "calendar_dates"):
            if f"{n}.txt" in z.namelist():
                with z.open(f"{n}.txt") as a, open(Path(tmp) / f"{n}.txt", "wb") as b:
                    shutil.copyfileobj(a, b)
                con.execute(f"CREATE OR REPLACE VIEW {n} AS SELECT * FROM "
                            f"read_csv('{q(tmp)}/{n}.txt', header=true, all_varchar=true)")
                have.add(n)
        parts = []
        if "calendar" in have:
            parts.append(f"SELECT service_id FROM calendar WHERE {wd}='1' "
                         f"AND '{ymd}' BETWEEN start_date AND end_date")
        if "calendar_dates" in have:
            parts.append(f"SELECT service_id FROM calendar_dates WHERE date='{ymd}' AND exception_type='1'")
        active = f"SELECT service_id FROM ({' UNION '.join(parts)})"
        if "calendar_dates" in have:
            active += (" WHERE service_id NOT IN (SELECT service_id FROM calendar_dates "
                       f"WHERE date='{ymd}' AND exception_type='2')")
        names = ",".join("'" + r.replace("'", "''") + "'" for r in routes)
        con.execute(f"CREATE OR REPLACE TABLE s_trips AS SELECT * FROM trips "
                    f"WHERE route_id IN ({names}) AND service_id IN ({active})")
        sel = {
            "routes": f"SELECT * FROM routes WHERE route_id IN ({names})",
            "trips": "SELECT * FROM s_trips",
            "stop_times": "SELECT * FROM stop_times WHERE trip_id IN (SELECT trip_id FROM s_trips)",
            "stops": "SELECT * FROM stops WHERE stop_id IN (SELECT stop_id FROM stop_times "
                     "WHERE trip_id IN (SELECT trip_id FROM s_trips))",
            "shapes": "SELECT * FROM shapes WHERE shape_id IN (SELECT shape_id FROM s_trips)",
            "calendar": "SELECT * FROM calendar WHERE service_id IN (SELECT service_id FROM s_trips)",
            "calendar_dates": "SELECT * FROM calendar_dates WHERE service_id IN (SELECT service_id FROM s_trips)",
        }
        for n in have:
            con.execute(f"COPY ({sel[n]}) TO '{q(out / (n + '.txt'))}' (HEADER, DELIMITER ',')")
        n_trips = con.execute("SELECT count(*) FROM s_trips").fetchone()[0]
        for n in have:  # bo view truoc khi xoa file tam (Windows)
            con.execute(f"DROP VIEW {n}")
    return n_trips


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--bronze", default="data/bronze")
    a.add_argument("--gtfs", help="mac dinh: file moi nhat trong data/gtfs")
    a.add_argument("--oday", help="mac dinh: ngay moi nhat co du lieu")
    a.add_argument("--routes", help="vd 2550,1018; mac dinh lay cac tuyen nhieu su kien nhat")
    a.add_argument("--n-routes", type=int, default=3)
    a.add_argument("--out", default=str(OUT))
    args = a.parse_args(argv)
    days = sorted(p.name[5:] for p in (Path(args.bronze) / "events").glob("oday=*"))
    if not days:
        raise SystemExit("Chua co du lieu trong data/bronze. Chay collector truoc.")
    oday = args.oday or days[-1]
    zips = sorted(Path("data/gtfs").glob("hsl-*.zip"))
    gtfs = args.gtfs or (zips[-1] if zips else None)
    if not gtfs:
        raise SystemExit("Chua co lich GTFS. Chay: python -m src.ingestion.hsl.fetch_gtfs")
    date.fromisoformat(oday)
    con, out = duckdb.connect(), Path(args.out)
    routes = cut_hfp(con, args.bronze, oday, args.n_routes,
                     args.routes.split(",") if args.routes else None, out)
    n = cut_gtfs(con, gtfs, oday, routes, out / "gtfs")
    mb = sum(f.stat().st_size for f in out.rglob("*") if f.is_file()) / 1e6
    print(f"Ngay {oday} | tuyen {', '.join(routes)} | {n} chuyen trong lich | {mb:.1f} MB -> {out}")
    if n == 0:
        print("CANH BAO: khong chuyen nao khop lich. Kiem lai ngay va file GTFS.")


if __name__ == "__main__":
    main()
