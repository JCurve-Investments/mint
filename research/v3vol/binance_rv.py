"""V3-VOL: daily realised measures for BTC from Binance Vision 5-minute spot klines (BTCUSDT), 2017-08 .. 2025-06.
Writes data/btc_rv_daily.csv: UTC day, rv (sum of squared 5-min log returns, incl. none overnight: 24h market),
rv_pos/rv_neg (realised semivariances), rq (realised quarticity), bpv (bipower variation), n (bars),
quote_vol (USDT volume), taker_buy_quote, trades. Day D values are known at D+1 00:00 UTC.
Raw zips go to a scratch folder (argument 1) and are not committed."""
import os, sys, io, zipfile, subprocess, math, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SCR = sys.argv[1] if len(sys.argv) > 1 else "/tmp/bv"
OUT = os.path.join(HERE, "data", "btc_rv_daily.csv")


def months():
    y, m = 2017, 8
    while (y, m) <= (2025, 6):
        yield f"{y}-{m:02d}"
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def main():
    os.makedirs(SCR, exist_ok=True)
    rows = []
    for ym in months():
        fn = os.path.join(SCR, f"BTCUSDT-5m-{ym}.zip")
        if not os.path.exists(fn):
            url = f"https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/5m/BTCUSDT-5m-{ym}.zip"
            subprocess.run(["curl", "-s", "-f", "-m", "120", "-o", fn, url], check=True)
        z = zipfile.ZipFile(fn)
        a = np.loadtxt(io.TextIOWrapper(z.open(z.namelist()[0])), delimiter=",", usecols=(0, 4, 7, 8, 10))
        t = a[:, 0]
        t = np.where(t > 1e14, t / 1000, t)  # 2025 files use microseconds
        day = (t // 86_400_000).astype(int)
        lc = np.log(a[:, 1])
        r = np.r_[np.nan, np.diff(lc)]
        r[np.r_[True, np.diff(t) != 300_000]] = np.nan  # no return across gaps
        for d in np.unique(day):
            k = day == d
            x = r[k]; x = x[np.isfinite(x)]
            if len(x) < 200:
                continue
            ab = np.abs(x)
            rows.append((dt.date(1970, 1, 1) + dt.timedelta(days=int(d)), float((x ** 2).sum()),
                         float((x[x > 0] ** 2).sum()), float((x[x < 0] ** 2).sum()),
                         float(len(x) / 3 * (x ** 4).sum()), float(math.pi / 2 * (ab[1:] * ab[:-1]).sum()), len(x),
                         float(a[k, 2].sum()), float(a[k, 4].sum()), float(a[k, 3].sum())))
        print(ym, len(rows), flush=True)
    with open(OUT, "w") as f:
        f.write("date,rv,rv_pos,rv_neg,rq,bpv,n,quote_vol,taker_buy_quote,trades\n")
        for r in rows:
            if r[0] < dt.date(2025, 7, 1):
                f.write(",".join([r[0].isoformat()] + [f"{v:.10g}" for v in r[1:]]) + "\n")


if __name__ == "__main__":
    main()
