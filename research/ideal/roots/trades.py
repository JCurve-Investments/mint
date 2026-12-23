"""Where version 1 (try 3) made and lost money. Descriptive, data already seen, nothing tuned here. Points = % of the whole account a year, low funding."""
import json, os, sys, datetime as dt
os.environ["TRY"] = "3"
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "v1"))
import final as Z
V, F = Z.V, Z.F; T0 = dt.date(2015, 7, 1); O = {}
P = {k: v.reshape(1, -1) for k, v in Z.WK["full"].items()}; k0 = next(i for i, d in enumerate(Z.Db.days) if i > 5 and d.weekday() == 0); days = np.array(Z.Db.days[k0:k0 + P["rb"].shape[1]])
A = Z.run(P, "v1_low", Z.LOW); per = {"2020-25": (days >= dt.date(2020, 1, 1)) & (days <= dt.date(2025, 6, 30)), "2015-19": (days >= T0) & (days < dt.date(2020, 1, 1))}

def eps(h):
    on = h > 1e-9; c = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); return list(zip(c[::2], c[1::2]))

for a, H, p, rx, lag in (("btc", A["Hb"][0], A["b"][0], P["rb"][0], 1), ("gold", A["Hg"][0], A["g"][0], P["rg"][0], 2)):
    px = np.cumprod(1 + rx); l = np.r_[0, np.cumsum(p)]; mk = np.r_[0, rx[1:]] ; hl = np.r_[np.zeros(lag), H[:-lag]]  # exposure that earned day i's move
    for nm, m in per.items():
        yrs = m.sum() / 365.25; E = [(s, e) for s, e in eps(H * m)]; R = []
        for s, e in E:
            i0, i1 = min(s + lag - 1, len(px) - 1), min(e + lag - 1, len(px) - 1); seg = px[i0:i1 + 1]
            R.append(dict(start=str(days[s]), days=int(e - s), pts=100 * .5 * float(l[min(e + lag, len(p))] - l[min(s + lag, len(p))]), move=100 * (seg[-1] / seg[0] - 1), peak=100 * (seg.max() / seg[0] - 1)))
        t = lambda f: dict(n=sum(1 for r in R if f(r)), pts_a_year=round(sum(r["pts"] for r in R if f(r)) / yrs, 2), wins=sum(1 for r in R if f(r) and r["pts"] > 0))
        gb = [r for r in R if r["pts"] > 1]
        # exposure vs timing: average exposure held all the time earns avg(h) x market; the rest is timing
        ex = .5 * hl[m].mean() * rx[m].sum() / yrs * 100; tot = .5 * (hl[m] * rx[m]).sum() / yrs * 100
        out = m & (hl < 1e-9); isin = m & (hl > 1e-9); d = np.sort(rx[out])[::-1]
        # when out: gain within 10 days before each entry versus the rest
        pre = np.zeros(len(px), bool)
        for s, e in E: pre[max(0, s + lag - 1 - 9):s + lag] = True
        O[f"{a} {nm}"] = dict(trades=len(R), up_to_10d=t(lambda r: r["days"] <= 10), d11_30=t(lambda r: 10 < r["days"] <= 30), d31_90=t(lambda r: 30 < r["days"] <= 90), over_90d=t(lambda r: r["days"] > 90),
            gross_pts=round(tot, 2), from_being_invested=round(ex, 2), from_timing=round(tot - ex, 2), market_when_in_ann=round(100 * float(rx[isin].mean() * 365), 1), market_when_out_ann=round(100 * float(rx[out].mean() * 365), 1),
            out_se_ann=round(100 * float(rx[out].std() / out.sum() ** .5 * 365), 0), out_days=int(out.sum()), missed_best5_out_days_sum=round(100 * float(d[:5].sum()), 1), out_gain_last10d_before_entry_sum=round(100 * float(rx[out & pre].sum()), 1), out_gain_other_sum=round(100 * float(rx[out & ~pre].sum()), 1),
            winners=dict(n=len(gb), avg_move=round(np.mean([r["move"] for r in gb]), 1), avg_peak=round(np.mean([r["peak"] for r in gb]), 1)), top=[(r["start"], r["days"], round(r["pts"], 1)) for r in sorted(R, key=lambda r: -r["pts"])[:4]], avg_exposure=round(float(hl[m].mean()), 2))
        O[f"{a} {nm}"]["by_year"] = {y: [round(100 * .5 * float(p[m & (np.array([d.year for d in days]) == y)].sum()), 1), sum(1 for r in R if r["start"][:4] == str(y))] for y in sorted({d.year for d in days[m]})}
json.dump(O, open(f"{HERE}/trades.json", "w"), indent=1)
for k, v in O.items(): print(k, json.dumps(v))
# made-up worlds: what a flat year is made of, and how concentrated profit normally is
W = Z.WK["recent"]
for nm in ("as history", "flat mean-reverting year", "no drift"):
    Q = V.world(W, nm, 3000, 9301); B = Z.run(Q, "v1_low", Z.LOW); s = slice(F.WARM, None); n = B["Hb"].shape[1] - F.WARM
    tr = [np.mean((np.diff((H[:, s] > 1e-9).astype(int), axis=1) == 1).sum(1)) for H in (B["Hb"], B["Hg"])]
    c = 100 * B["cost"][:, s].sum(1).mean(); f = 100 * B["fund"][:, s].sum(1).mean(); tt = 100 * B["acc"][:, s].sum(1).mean(); bt, gt = 50 * B["b"][:, s].sum(1).mean(), 50 * B["g"][:, s].sum(1).mean()
    print(nm, dict(entries_btc=round(tr[0], 1), entries_gold=round(tr[1], 1), total=round(tt, 2), costs=round(c, 2), fund=round(f, 2), before_costs=round(tt + c - f, 2), btc=round(bt, 2), gold=round(gt, 2)))
