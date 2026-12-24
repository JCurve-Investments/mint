"""RESTING-1: the funding pair on Kraken's own coin trades (see the addition to PREREG.md)."""
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from fills import *
K = pd.read_parquet(os.environ.get("KSPOT", "/tmp/w/kspot.parquet")); assert K.t.max() < END; own = pd.read_parquet("/tmp/w/own_pairs.parquet"); al = pd.read_parquet("/tmp/w/pairs.parquet"); G0 = dict(zip(own.t, own.g)); A0 = dict(zip(al.t, al.g))
a = int(pd.Timestamp("2020-06-24").timestamp()); P1, P2 = grid("trade_PI_XBTUSD", a), grid("trade_PF_XBTUSD", a); sw = int(pd.Timestamp("2022-05-01").timestamp()); R = []; skipped = []
samp = set(al.t.tolist()[::8])
for d, x in K.groupby("day"):
    x = x.sort_values("t", kind="stable"); t, p, q, s = x.t.values, x.p.values, x.q.values, x.side.values; ar = d + 60; pre = t < ar; w = pre & (t >= ar - 600)
    if not (w & (s == "b")).any() or not (w & (s == "s")).any(): skipped.append(int(d)); continue
    ask, bid = p[pre & (s == "b")][-1], p[pre & (s == "s")][-1]; P = P1 if d < sw else P2; c = P["c"]; i = (d - a) // 60 + 1; p0 = c[i - 1]
    if not np.isfinite([p0, c[i + 62]]).all(): skipped.append(int(d)); continue
    for g, own_day, smp in ([(G0[d], 1, 0)] if d in G0 else []) + ([(A0[d], 0, 1)] if d in samp else []):
        lim, far = (bid, ask) if g > 0 else (ask, bid); aft = (t >= ar) & (t < ar + 3600); r = dict(t=d, g=g, own=own_day, gap=1e4 * abs(ask / bid - 1), signed_half_gap=1e4 * g * (far / lim - 1) / 2, trades=int(aft.sum()))
        for nm, m in (("", 0), ("_2", 2e-4), ("_5", 5e-4)):
            y = aft & (g * (lim * (1 - g * m) - p) > 0); f = y.any(); tf = t[y][0] if f else ar + 3599; e = int((tf - a) // 60); near = t < ar + 3600; co = lim if f else p[near & (s == ("b" if g > 0 else "s"))][-1]
            leg = lambda j: 1e4 * (g * (co / lim - 1) - g * (c[j] / p0 - 1)); r["f" + nm] = int(f); r["sec" + nm] = tf - ar if f else np.nan; r["cost" + nm] = leg(e); r["late" + nm] = leg(e + 1)
        R.append(r)
X = pd.DataFrame(R); O = dict(skipped_days=len(skipped))
for n, z in (("sample, every 8th day", X[X.own == 0]), ("MINT's own resize days", X[X.own == 1])):
    k = blk((15 * z.f - z.cost) / 15, z.t); w = np.sort(z.cost.values); O[n] = dict(n=len(z), days=[str(pd.Timestamp(v, unit="s"))[:10] for v in (z.t.min(), z.t.max())], share_of_gap_kept=k, p_at_least_half=float(st.norm.sf((k["value"] - .5) / k["se"])), filled=float(z.f.mean()), median_seconds_to_fill=float(z.sec.median()), filled_in_5_min=float((z.sec <= 300).mean()), cost=blk(z.cost, z.t), hedge_a_minute_late=blk(z.late, z.t), without_worst=float(w[:-1].mean()), worst=w[::-1][:4].round(1).tolist(), half_gap_on_coins=blk(z.signed_half_gap, z.t), median_gap=float(z.gap.median()), price_must_go_02_beyond=dict(filled=float(z.f_2.mean()), cost=blk(z.cost_2, z.t)["value"]), price_must_go_05_beyond=dict(filled=float(z.f_5.mean()), cost=blk(z.cost_5, z.t)["value"]))
if len(sys.argv) > 1: save("kraken_spot", O); X.to_parquet("/tmp/w/kspot_res.parquet")
else: print(json.dumps({n: (v if not isinstance(v, dict) else v["n"]) for n, v in O.items()}))
