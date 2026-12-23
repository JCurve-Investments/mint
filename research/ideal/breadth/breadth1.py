"""BREADTH-1 (PREREG_BREADTH1.md). Needs ENGINE_ROOT and TRY=3, like v1/final.py. usage: breadth1.py <etf.json>"""
import datetime as dt, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["TRY"] = "3"; sys.path.insert(0, os.path.join(HERE, "..", "v1"))
import final as Z
V, F = Z.V, Z.F
def v1():
    P = {k: v.reshape(1, -1) for k, v in Z.WK["full"].items()}; k = next(i for i, d in enumerate(Z.Db.days) if i > 5 and d.weekday() == 0); days = pd.DatetimeIndex(pd.to_datetime(Z.Db.days[k:k + P["rb"].shape[1]]))
    A = Z.run(P, "v1_low", Z.LOW); T = []
    for h, p, lag in ((A["Hb"][0], A["b"][0], 1), (A["Hg"][0], A["g"][0], 2)):      # same trade accounting as final.real
        on = h > 1e-9; ch = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); T += [(days[s], s + lag, e + lag, np.log1p(.5 * p)) for s, e in zip(ch[::2], ch[1::2])]
    return pd.Series(A["acc"][0], days), pd.Series(P["ir"][0], days), T
def sleeve(px, ir):
    """px: closes on fund trading days. Returns daily return on calendar days and per-trade contributions."""
    r = px.pct_change(); on = (px.rolling(50).mean() > px.rolling(200).mean()) & px.rolling(200).mean().notna(); iv = 1 / r.rolling(60).std().where(px.rolling(200).mean().notna()); w = (iv.div(iv.sum(axis=1), axis=0) * on).fillna(0)
    h = w.shift(2).fillna(0); trade = (h - h.shift(1).fillna(0)).abs() * .001; c = (h * r.fillna(0) - trade); g = c.sum(axis=1); idle = 1 - h.sum(axis=1); cal = ir.index
    return g.reindex(cal).fillna(0) + idle.reindex(cal).ffill().fillna(1) * ir, c, h
if __name__ == "__main__":
    D = json.load(open(sys.argv[1])); px = pd.DataFrame({k: pd.Series({pd.Timestamp(a): b for a, b in v}) for k, v in D.items()}).sort_index(); px = px[px.index <= "2025-06-30"].ffill(limit=5)
    a, ir, T = v1(); s, c, h = sleeve(px, ir); i = (a.index >= "2015-07-01") & (a.index <= "2025-06-30"); a, s, ir = a[i], s[i], ir[i]; b = .5 * a + .5 * s; k = b.std() / a.std(); e = k * a + (1 - k) * ir; n = len(a)
    ann = lambda x: 100 * (np.prod(1 + x.values) ** (365 / len(x)) - 1); dd = lambda x: 100 * float(F.maxdd(x.values[None])[0]); sh = lambda x: float(((x - ir).mean() / x.std()) * 365 ** .5)
    Y = {int(y): [round(100 * float(np.prod(1 + x[x.index.year == y]) - 1), 1) for x in (a, e, b, s)] for y in np.unique(a.index.year)}; weak = [y for y in Y if Y[y][0] < 5]
    rng = np.random.default_rng(91); L = 91; J = (rng.integers(0, n - L, (10000, n // L + 1))[:, :, None] + np.arange(L)).reshape(10000, -1)[:, :n]; A_, B_, I_ = a.values, b.values, ir.values; bo = []
    for j in J:
        x, y, z = A_[j], B_[j], I_[j]; q = y.std() / x.std(); bo.append(365 * (y.mean() - (q * x + (1 - q) * z).mean()))
    bo = np.array(bo); g = 365 * (B_.mean() - (k * A_ + (1 - k) * I_).mean()); p = float((bo - bo.mean() >= g).mean())
    tr = [.5 * float(l[max(u, 0):v].sum()) for d, u, v, l in T if d >= a.index[0]]
    for m in c:
        o = (h[m] > 0).values.astype(int); ch = np.flatnonzero(np.diff(np.r_[0, o, 0])); tr += [.5 * float(c[m].values[u:v].sum()) for u, v in zip(ch[::2], ch[1::2]) if px.index[u] >= a.index[0]]
    tr = np.sort(tr)[::-1]; top = 100 * tr[:3].sum() / float(np.log1p(b).sum()); ta = np.sort([float(l[max(u, 0):v].sum()) for d, u, v, l in T if d >= a.index[0]])[::-1]
    R = dict(names="v1 | v1 at equal risk | half and half | sleeve alone", per_year=[round(ann(x), 1) for x in (a, e, b, s)], worst_fall=[round(dd(x), 1) for x in (a, e, b, s)], sharpe=[round(sh(x), 2) for x in (a, e, b, s)], vol=[round(100 * x.std() * 365 ** .5, 1) for x in (a, e, b, s)], share_v1=round(k, 2),
             gain=round(100 * g, 2), se=round(100 * bo.std(), 2), p=round(p, 4), correlation=round(float(np.corrcoef(a, s)[0, 1]), 2), years=Y, weak_years=weak, top3_share_v1=round(100 * ta[:3].sum() / float(np.log1p(a).sum()), 1), top3_share=round(top, 1), trades=len(tr), sleeve_trades_won_pct=round(100 * float((tr > 0).mean()), 1))
    R |= dict(W1=bool(g > 0 and p < .05), W2=bool(abs(R["worst_fall"][2]) < abs(R["worst_fall"][1])), W3=bool(weak and np.mean([Y[y][2] - Y[y][1] for y in weak]) > 0), W4=bool(top <= 66)); R["pass"] = R["W1"] and R["W2"] and R["W3"] and R["W4"]; json.dump(R, open(f"{HERE}/out/breadth1.json", "w"), indent=1); print(json.dumps(R))
