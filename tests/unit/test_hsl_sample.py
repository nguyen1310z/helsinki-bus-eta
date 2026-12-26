import json
import zipfile

import duckdb

from src.ingestion.hsl.collector import Writer, parse_message
from src.ingestion.hsl.make_sample import main

from tests.unit.test_hsl_collector import BASE, topic


def test_make_sample(tmp_path, capsys):
    w = Writer(tmp_path / "bronze")
    for route, n in (("2550", 5), ("1018N", 2)):
        for i in range(n):
            for ev in ("arr", "vp"):
                w.add(*parse_message(topic(ev), json.dumps({ev.upper(): BASE | {"route": route}})))
    w.flush()
    z = tmp_path / "hsl.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("routes.txt", "route_id,route_short_name\n2550,550\n1018N,18N\n")
        f.writestr("trips.txt", "route_id,service_id,trip_id,shape_id\n2550,A,t1,s1\n2550,B,t2,s1\n2550,C,t4,s1\n1018N,A,t3,s2\n")
        f.writestr("stop_times.txt", "trip_id,stop_id,stop_sequence\nt1,0100,1\nt2,0100,1\nt3,0200,1\n")
        f.writestr("stops.txt", "stop_id,stop_name\n0100,X\n0200,Y\n")
        f.writestr("shapes.txt", "shape_id,shape_pt_sequence\ns1,1\ns2,1\n")
        f.writestr("calendar.txt", "service_id,monday,tuesday,wednesday,thursday,friday,saturday,sunday,start_date,end_date\n"
                   "A,1,1,1,1,1,0,0,20261201,20261231\nB,1,1,1,1,0,0,0,20261201,20261231\nC,1,1,1,1,1,0,0,20261201,20261231\n")
        f.writestr("calendar_dates.txt", "service_id,date,exception_type\nC,20261225,2\n")
    out = tmp_path / "out"
    main(["--bronze", str(tmp_path / "bronze"), "--gtfs", str(z), "--n-routes", "1", "--out", str(out)])
    ev = duckdb.sql(f"SELECT DISTINCT route, oday::VARCHAR FROM '{out}/events.parquet'").fetchall()
    assert ev == [("2550", "2026-12-25")]
    assert (out / "gtfs/trips.txt").read_text().split() == ["route_id,service_id,trip_id,shape_id", "2550,A,t1,s1"]
    assert "0100" in (out / "gtfs/stops.txt").read_text() and "0200" not in (out / "gtfs/stops.txt").read_text()
