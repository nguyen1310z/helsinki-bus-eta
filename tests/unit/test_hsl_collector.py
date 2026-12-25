import json

import pytest

from src.ingestion.hsl.collector import Writer, build_topics, parse_message

BASE = dict(desi="550", dir="1", oper=12, veh=1306, tst="2026-12-25T07:55:01.123Z",
            tsi=1, spd=8.5, hdg=90, lat=60.2, long=24.9, acc=0.1, dl=-35, odo=1200,
            drst=0, oday="2026-12-25", start="09:40", loc="GPS", stop=1454121,
            route="2550", occu=0)


def topic(ev="vp", head="Itakeskus"):
    return f"/hfp/v2/journey/ongoing/{ev}/bus/0012/01306/2550/1/{head}/09:40/1454121/3/60;24/29/00/00/"


def test_position():
    table, r = parse_message(topic(), json.dumps({"VP": BASE}))
    assert table == "positions" and r["next_stop"] == "1454121"
    assert (r["dir"], r["dl"], r["stop"]) == (1, -35, "1454121")


def test_stop_event():
    d = BASE | {"ttarr": "2026-12-25T07:54:00Z", "ttdep": "2026-12-25T07:54:00Z"}
    table, r = parse_message(topic("arr"), json.dumps({"ARR": d}))
    assert table == "events" and r["event"] == "arr" and r["ttarr"].minute == 54


def test_nulls_and_slash_in_headsign(tmp_path):
    d = BASE | dict(lat=None, long=None, spd=None, odo=None, drst=None, stop=None)
    table, r = parse_message(topic(head="A/B"), json.dumps({"VP": d}))
    assert r["next_stop"] is None and r["lat"] is None
    w = Writer(tmp_path)
    w.add(table, r)
    assert w.flush() == 1


@pytest.mark.parametrize("oday", ["../../x", "", "2026"])
def test_bad_oday(oday):
    with pytest.raises(ValueError):
        parse_message(topic(), json.dumps({"VP": BASE | {"oday": oday}}))


def test_topics():
    assert len(build_topics()) == 9 and len(build_topics(False, ["2550", "1018"])) == 10
