"""RESTING-1, after looking: is the bad-fill cost on Kraken's coin market due to hedging at the END of the minute? The hedge leg is priced from Binance one-second Bitcoin prices, 1, 2, 5, 10, 30 seconds after the fill (the perpetual itself is only known by the minute here)."""
import io, sys, os, subprocess, zipfile; sys.argv = sys.argv[:1]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from fills import *
from concurrent.futures import ThreadPoolExecutor
X = pd.read_parquet("/tmp/w/kspot_res.parquet"); K = pd.read_parquet("/tmp/w/kspot.parquet"); os.makedirs("/tmp/w/s1", exist_ok=True)
def load(d):
    n = f"BTCUSDT-1s-{str(pd.Timestamp(d, unit='s'))[:10]}.zip"; f = f"/tmp/w/s1/{n}"
    if not os.path.exists(f): subprocess.run(["curl", "-sf", "--retry", "3", "-o", f, f"https://data.binance.vision/data/spot/daily/klines/BTCUSDT/1s/{n}"])
    try: x = pd.read_csv(f, header=None, usecols=[0, 4], nrows=7800)
    except Exception: return d, None
    t = x[0].values; t = t // (10**6 if t[0] > 1e14 else 1000); return d, pd.Series(x[4].values, t).reindex(np.arange(d, d + 7700)).ffill().values
with ThreadPoolExecutor(6) as ex: S = dict(ex.map(load, sorted(X.t.unique())))
R = []
for r in X.itertuples():
    s = S.get(r.t)
    if s is None: continue
    q = dict(t=r.t, own=r.own); k = 60 + (r.sec if r.f else 3599); b = s[59]
    x = K[K.day == r.t]; pr = x[x.t < r.t + 60]; lim = pr[pr.side == ("s" if r.g > 0 else "b")].p.iloc[-1]
    co = 1.
    if not r.f: z = x[(x.t < r.t + 3660) & (x.side == ("b" if r.g > 0 else "s"))]; co = z.p.iloc[-1] / lim
    for h in (0, 1, 2, 5, 10, 30, 60): q[f"h{h}"] = 1e4 * r.g * (co - s[int(k) + h] / b)
    q["minute_end"] = 1e4 * r.g * (co - s[min(int((r.t % 60 + k) // 60 * 60 + 59), 7600)] / b); R.append(q)
R = pd.DataFrame(R); O = dict(missing=len(X) - len(R))
for n, z in (("sample", R[R.own == 0]), ("own", R[R.own == 1])): O[n] = {c: blk(z[c], z.t) for c in R if c not in ("t", "own")} | {"n": len(z), "2 s, without the worst day": float(np.sort(z.h2)[:-1].mean()), "2 s, share of a .15 gap kept": blk((15 - z.h2) / 15, z.t), "2 s, share of a .40 gap kept": blk((40 - z.h2) / 40, z.t)}
save("fast_hedge", O)
