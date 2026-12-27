"""A4: US share and rate moves of day t, foreign indexes from the close of t+1 to the close of t+2. usage: spill.py first|final"""
import sys, json
from clues import *
R, C, K = load(); last = "2007-12-31" if sys.argv[1] == "first" else "2025-06-30"; R = R.loc[:last]
F = [m for m in IDX if m != "^GSPC"]; o, c = yahoo(F, "o").loc[:last], yahoo(F, "c").loc[:last]; oc = np.log(c / o).where(o != c.shift(1)); oc = oc.where(oc.abs() < .15)
v = swing(R[F + ["^GSPC"]]); us = R["^GSPC"] / v["^GSPC"].shift(1); y = day("DGS10", 10).loc[:last]; dy = y.diff(); dy = dy / ((dy ** 2).ewm(halflife=60, min_periods=60).mean() ** .5).shift(1); z = R[F] / v[F].shift(1)
clip = lambda x: x.clip(-4, 4); live = c.loc[:last].notna()
# row = day d (= t+1): US moves of d-1, own move of d; outcome day d+1
X = {m: pd.DataFrame(dict(us=clip(us.shift(1)), dy=clip(dy.shift(1)), own=clip(z[m]), us0=clip(us.shift(1)) * clip(dy.shift(1)) / 2)) for m in F}
def run(target, cols, hold_cost, use=None):
    out = pd.DataFrame(0., R.index, F); W = out.copy(); coef = {}
    for yr in range(1994, int(last[:4]) + 1):
        a, b = [], []
        for m in F:
            q = pd.concat([X[m][cols], target[m].rename("y")], axis=1).loc[:f"{yr-1}-12-26"].dropna(); q = q[live[m].reindex(q.index)]; a.append(q[cols].values); b.append(q.y.values)
        a, b = np.vstack(a), np.concatenate(b); b = np.clip(b, -5, 5); w = np.linalg.solve(a.T @ a + np.eye(len(cols)) * 1000, a.T @ (b)); coef[yr] = w.round(3).tolist()
        for m in F: W.loc[str(yr), m] = (X[m][cols].loc[str(yr)].fillna(0).values @ (w if use is None else w * np.array(use)))
    W = (W / .05).clip(-2, 2).where(live & R[F].notna(), 0.); return W, coef
def pay(W, ret, cost, lag):
    H = (W * .10 / (v[F] * 252 ** .5).clip(lower=.03)); g = H * ret; k = (H.diff().abs() if lag else 2 * H.abs()) * cost; n = live.sum(axis=1).clip(lower=1); return g.sum(axis=1) / n, (g - k).sum(axis=1) / n
nxt = (z.shift(-1)); O = {}
for name, cols in (("shares and rates", ["us", "dy", "own"]), ("shares only", ["us", "own"])):
    W, w = run(nxt, cols, 3e-4); g, n = pay(W, R[F].shift(-1).fillna(0), 3e-4, True); a = None if last < "2008" else "2008-01-01"
    O[name] = dict(gross=stat(g, a), net=stat(n, a), coef_last=w[max(w)], turnover_day=float((W.diff().abs().mean(axis=1)).mean())); print(name, O[name])
W, w = run(nxt, ["us", "dy", "own"], 3e-4, (1, 1, 0)); g, n = pay(W, R[F].shift(-1).fillna(0), 3e-4, True); O["US part only"] = dict(gross=stat(g, a), net=stat(n, a)); print("US part only", O["US part only"])
W, w = run(nxt, ["us", "dy", "own"], 3e-4, (0, 1, 0)); g, n = pay(W, R[F].shift(-1).fillna(0), 3e-4, True); O["rate part only"] = dict(gross=stat(g, a), net=stat(n, a)); print("rate part only", O["rate part only"])
# own-move part traded in the US-listed country funds, which have no stale prices
P = {"^N225": "EWJ", "^GDAXI": "EWG", "^FTSE": "EWU", "^FCHI": "EWQ", "^AXJO": "EWA", "^HSI": "EWH", "^GSPTSE": "EWC", "^AEX": "EWN", "^IBEX": "EWP", "^SSMI": "EWL", "^STI": "EWS", "^KLSE": "EWM", "^MXX": "EWW", "^KS11": "EWY", "^TWII": "EWT", "^BVSP": "EWZ"}
e = clean(yahoo(P.values(), "adj"), .3).loc[:last]; ev = swing(e) * 252 ** .5; ez = e / (ev.shift(1) / 252 ** .5); r = [ez[x].corr(ez[x].shift(1)) for x in P.values()]; ri = [z[x].corr(z[x].shift(1)) for x in P]
O["day-to-day link of own move"] = dict(index=float(np.mean(ri)), fund=float(np.mean(r))); print(O["day-to-day link of own move"])
zo = (oc / v[F].shift(1)); W, w = run(zo.shift(0), ["us", "dy"], 3e-4); g, n = pay(W, oc.fillna(0), 3e-4, False); O["upper bound, open to close"] = dict(gross=stat(g, a), net=stat(n, a), coef=w[max(w)]); print(O["upper bound, open to close"])
json.dump(O, open(f"../out/spill_{sys.argv[1]}.json", "w"), indent=1)
