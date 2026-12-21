#!/usr/bin/env python3
"""HYB-2 carry: fetch free Binance Vision daily klines for the futures-basis component (dev period only).

python3 research/hybrid/carry/fetch_basis.py [RAW_DIR]
  -> research/hybrid/carry/data/basis_daily.csv  (one row per UTC day and contract; dev period only, <= 2025-06-30)

Sources (public bulk files, no key):
  spot     data/spot/monthly/klines/BTCUSDT/1d
  perp     data/futures/um/monthly/klines/BTCUSDT/1d       (USDT-margined perpetual)
  dated    data/futures/cm/monthly/klines/BTCUSD_<YYMMDD>/1d   (coin-margined quarterly futures, USD-quoted)
Months after 2025-06 are never downloaded (holdout locked). Raw zips stay outside the repo (RAW_DIR).
"""
import os, sys, io, csv, zipfile, re, urllib.request, datetime as dt

BASE = "https://data.binance.vision/"
LIST = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix="
LAST_MONTH = "2025-06"
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/raw_carry")


def keys(prefix):
    out, marker = [], ""
    while True:
        url = LIST + prefix + (f"&marker={marker}" if marker else "")
        txt = urllib.request.urlopen(url, timeout=60).read().decode()
        ks = re.findall(r"<Key>([^<]*)</Key>", txt)
        out += [k for k in ks if k.endswith(".zip")]
        if "<IsTruncated>true</IsTruncated>" not in txt or not ks:
            return out
        marker = ks[-1]


def get(key):
    path = os.path.join(RAW, key.replace("/", "_"))
    if not os.path.exists(path):
        data = urllib.request.urlopen(BASE + key, timeout=120).read()
        with open(path, "wb") as f:
            f.write(data)
    with zipfile.ZipFile(path) as z:
        rows = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
    return [r for r in rows if r and r[0].isdigit()]


def month_ok(key):
    m = re.search(r"-(\d{4}-\d{2})\.zip$", key)
    return m and m.group(1) <= LAST_MONTH


def main():
    os.makedirs(RAW, exist_ok=True)
    out = []
    jobs = [("spot", "BTCUSDT", "data/spot/monthly/klines/BTCUSDT/1d/"),
            ("perp", "BTCUSDT_PERP", "data/futures/um/monthly/klines/BTCUSDT/1d/")]
    for exp in ("200925", "201225", "210326", "210625", "210924", "211231", "220325", "220624", "220930", "221230",
                "230331", "230630", "230929", "231229", "240329", "240628", "240927", "241227", "250328", "250627",
                "250926"):
        jobs.append(("dated", f"BTCUSD_{exp}", f"data/futures/cm/monthly/klines/BTCUSD_{exp}/1d/"))
    for kind, sym, pre in jobs:
        ks = [k for k in keys(pre) if month_ok(k)]
        for k in sorted(ks):
            for r in get(k):
                t = int(r[0])
                t = t // 1000 if t > 10**14 else t  # spot files switched to microseconds in 2025
                day = dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).date()
                if day.isoformat() > "2025-06-30":
                    continue
                out.append(dict(day=day.isoformat(), kind=kind, symbol=sym, open=r[1], close=r[4], volume=r[5],
                                quote_volume=r[7]))
        print(sym, len(ks), "files", flush=True)
    out.sort(key=lambda r: (r["day"], r["kind"], r["symbol"]))
    with open(os.path.join(HERE, "data", "basis_daily.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("rows", len(out))


if __name__ == "__main__":
    main()
