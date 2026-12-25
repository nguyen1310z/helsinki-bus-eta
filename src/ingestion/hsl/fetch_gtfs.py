"""Tai lich GTFS cua HSL (tram, lo trinh, gio chay), luu theo ngay. Chay moi tuan mot lan."""
import shutil
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

URL = "http://dev.hsl.fi/gtfs/hsl.zip"  # file ~65 MB

out = Path("data/gtfs")
out.mkdir(parents=True, exist_ok=True)
dst, tmp = out / f"hsl-{date.today()}.zip", out / "_tmp.zip"
req = urllib.request.Request(URL, headers={"User-Agent": "helsinki-bus-eta"})
with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
    shutil.copyfileobj(r, f)
with zipfile.ZipFile(tmp) as z:
    missing = {"stops.txt", "shapes.txt", "stop_times.txt", "trips.txt"} - set(z.namelist())
if missing:
    raise SystemExit(f"File GTFS thieu {missing}, kiem lai URL")
tmp.replace(dst)
print(f"Da luu {dst} ({dst.stat().st_size / 1e6:.0f} MB)")
