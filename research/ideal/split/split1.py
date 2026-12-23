"""SPLIT-1 (PREREG_SPLIT1.md). Needs ENGINE_ROOT and TRY=3. usage: split1.py <dir with Binance hourly zips> [check]"""
import csv, datetime as dt, glob, io, json, os, sys, zipfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["TRY"] = "3"; sys.path.insert(0, os.path.join(HERE, "..", "v1"))
import final as Z
V, F = Z.V, Z.F; ann = 365 ** .5; HOURS = (0, 6, 12, 18); T0, TS, T1 = (pd.Timestamp(x) for x in ("2015-07-20", "2015-10-01", "2025-07-01"))


def hourly(zdir):
    """Close known at each full hour (label = end of the hour)."""
    z0 = pd.Timestamp("2017-08-17"); d = {pd.Timestamp(x[0], unit="s") + pd.Timedelta(hours=1): float(x[4]) for x in json.load(open(f"{HERE}/../filter/data/cb.json")) if pd.Timestamp(x[0], unit="s") < z0}
    for f in sorted(glob.glob(f"{zdir}/BTCUSDT-1h-*.zip")):
        z = zipfile.ZipFile(f)
        for x in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if x[0].isdigit():
                t = pd.Timestamp(int(x[0]) // (10 ** 6 if len(x[0]) > 14 else 10 ** 3), unit="s")
                if z0 <= t < T1: d[t + pd.Timedelta(hours=1)] = float(x[4])
    s = pd.Series(d).sort_index(); g = s.reindex(pd.date_range(T0 + pd.Timedelta(days=1), T1, freq="6h")); print("6-hour prices missing (last known price used):", int(g.isna().sum()), "of", len(g)); return s.reindex(g.index, method="ffill")


def book(p, h):
    """Version 1's Bitcoin rule deciding at hour h. Net profit per 6-hour step ending at each time, and turnover."""
    q = p[p.index.hour == h]; x = q.values[None]; H, _, C, _ = V.leg("btc", x, np.ones_like(x, bool), np.zeros_like(x), np.zeros_like(x), "A0", band=.2, cap=Z.NEW["cap"])
    hold = pd.Series(H[0], q.index).reindex(p.index).ffill().shift(1).fillna(0); ref = q.reindex(p.index).ffill().shift(1); cost = pd.Series(C[0], q.index).reindex(p.index).fillna(0)
    return (hold * p.diff() / ref).fillna(0) - cost - hold * .03 / 1460, H[0], cost


sharpe = lambda x: x.mean() / x.std() * ann
gain = lambda a, b: 100 * (sharpe(b) - sharpe(a)) * a.std() * ann
dd = lambda x: round(100 * float(F.maxdd(np.asarray(x)[None])[0]), 1)
if __name__ == "__main__":
    p = hourly(sys.argv[1]); B = {h: book(p, h) for h in HOURS}; day = lambda s: s.groupby((s.index - pd.Timedelta(seconds=1)).normalize()).sum()[TS:T1 - pd.Timedelta(days=1)]
    if "check" in sys.argv:      # the 6-hour marking must add up to the engine's own daily profit; no result printed
        q = p[p.index.hour == 0]; x = q.values[None]; n = V.leg("btc", x, np.ones_like(x, bool), np.full_like(x, .03 / 365), 0 * x, "A0", band=.2, cap=Z.NEW["cap"]); e = pd.Series((n[1] + n[2])[0], q.index).shift(1).fillna(0) - pd.Series(n[2][0], q.index); m = B[0][0].groupby(B[0][0].index.ceil("D")).sum(); print("largest daily difference", float((e - m).abs()[1:].max())); sys.exit()
    D = pd.DataFrame({h: day(b[0]) for h, b in B.items()}); a, s = D[0], D.mean(axis=1); x, y, M = a.values, s.values, D.values; yr = a.index.year.values; G = gain(x, y); Y = {int(t): round(float(gain(x[yr == t], y[yr == t])), 2) for t in np.unique(yr) if x[yr == t].std() > 0 and y[yr == t].std() > 0}; best = max(Y, key=Y.get)
    avg = lambda y_, M_: 100 * (sharpe(y_) - np.mean([sharpe(c) for c in M_.T])) * np.mean([c.std() for c in M_.T]) * ann
    T, L = len(x), 91; bo = []; ba = []
    for r in np.random.default_rng(94).integers(0, T - L, (10000, T // L + 1)):
        j = (r[:, None] + np.arange(L)).ravel()[:T]; bo.append(gain(x[j], y[j])); ba.append(avg(y[j], M[j]))
    bo, ba = np.array(bo), np.array(ba); an = lambda z: round(100 * float(np.prod(1 + z) ** (365 / len(z)) - 1), 1)
    P = {k: v.reshape(1, -1) for k, v in Z.WK["full"].items()}; k = next(i for i, d in enumerate(Z.Db.days) if i > 5 and d.weekday() == 0); days = pd.DatetimeIndex(pd.to_datetime(Z.Db.days[k:k + P["rb"].shape[1]])); A = Z.run(P, "v1_low", Z.LOW); g = pd.Series(A["g"][0], days); carry = pd.Series(.75 * P["fb"][0] * Z.LOW - .01 / 365, days)
    acc = {n: (.5 * z + .5 * g.reindex(z.index).fillna(0) + .5 * carry.reindex(z.index).fillna(0)) for n, z in (("one", a), ("split", s))}
    R = dict(gain=round(float(G), 2), se=round(float(bo.std()), 2), p=round(float((bo - bo.mean() >= G).mean()), 4), smallest_reliable=round(2.5 * float(bo.std()), 2), gain_over_average_hour=round(float(avg(y, M)), 2), se_average=round(float(ba.std()), 2), years=Y, without_best_year=round(float(gain(x[yr != best], y[yr != best])), 2),
             per_year={"split": an(y), **{f"{h:02d}:00": an(M[:, i]) for i, h in enumerate(HOURS)}}, worst_fall={"split": dd(y), **{f"{h:02d}:00": dd(M[:, i]) for i, h in enumerate(HOURS)}}, sharpe={"split": round(float(sharpe(y)), 2), **{f"{h:02d}:00": round(float(sharpe(M[:, i])), 2) for i, h in enumerate(HOURS)}},
             cost_per_year={h: round(100 * float(day(B[h][2]).mean() * 365), 2) for h in HOURS}, account_per_year={n: an(z.values) for n, z in acc.items()}, account_worst_fall={n: dd(z.values) for n, z in acc.items()}, v1_engine_account=[an(z := A["acc"][0][(days >= TS) & (days < T1)]), dd(z)])
    up = sum(v > 0 for v in Y.values()); R |= dict(years_better=f"{up}/{len(Y)}", M1=bool(G > 0 and R["p"] < .05), M2=R["gain_over_average_hour"] >= .5, M3=bool(up >= .6 * len(Y) and R["without_best_year"] > 0), M4=R["account_worst_fall"]["split"] >= R["account_worst_fall"]["one"]); R["pass"] = all(R[f"M{i}"] for i in range(1, 5)); json.dump(R, open(f"{HERE}/out/split1.json", "w"), indent=1); print(json.dumps(R))
