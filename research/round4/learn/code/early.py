"""Earlier or better? One clue for each separate 5-day window, arriving L days after its start and used to its end; and news whose effect fades into the price with a half-life. Plus: how good is today's best warning of a fall?"""
import sys; sys.argv = ["x", "plan"]
from map import *
s = setup(.12); O = {}; H = 5; n = len(s.sig); w0 = np.arange(n) // (4 * H); y = ahead(s.P, s.sb, H); start = w0 * 4 * H; age = (np.arange(n) - start) / 4
yy = y[start]; z = nrank(np.where(np.repeat(s.S, 4)[start], yy, np.nan))
def gain(rho, L, rep=30):
    G = []
    for i in range(rep):
        g = np.random.default_rng([31, i]); c = (rho * z + (1 - rho * rho) ** .5 * g.standard_normal(w0[-1] + 1)[w0]); e = np.where(age >= L, rho * c * 73 ** .5, 0.); G.append([s.score(s.run(s.btc((s.sig + t * e / s.Son) * .4 / (s.sb * 365 ** .5), b)))[0] for t, b in ((.5, .2), (1., .2), (1., .45))])
    m = np.mean(G, 0) - np.array([0, 0, ctl(s, 4, 5)[0]]); return float(m.max())
R = (.05, .1, .15, .2, .25, .3, .4)
for L in (0, .25, 1, 2, 3): O[f"{L} days late"] = {str(r): gain(r, L) for r in R}; print(L, {k: round(v, 1) for k, v in O[f"{L} days late"].items()}, flush=True)
f = lambda L, v: at(np.array(R), np.array([O[f"{L} days late"][str(r)] for r in R]), v); O["link needed for +2, +5, +10 by delay"] = {str(L): [f(L, v) for v in (2, 5, 10)] for L in (0, .25, 1, 2, 3)}; print(clean(O["link needed for +2, +5, +10 by delay"]))
# news absorbed with half-life tau: capturing only what is left: link x 2^(-L/tau)
O["link that an early reader needs to equal a later one, by half-life"] = {f"half-life {t} days, 1 day earlier": 2 ** (-1 / t) for t in (.04, .25, 1, 3, 10)}
D = 5; mn = np.full(n, np.inf)
for k in range(1, 4 * D + 1): mn[:n - k] = np.minimum(mn[:n - k], s.P[k:n])
A = np.repeat(s.S, 4) & (np.arange(n) < n - 20); inv = A & (s.wb0 > .05); pred = s.sb
for F in (.10, .20):
    ev = mn / s.P[:n] - 1 <= -F; q = dict(base_rate_all=float(ev[A].mean()), base_rate_invested=float(ev[inv].mean())); p, e = pred[inv], ev[inv]; o = np.argsort(p); r = np.empty(len(p)); r[o] = np.arange(len(p)); q["AUC of today's swing"] = float((r[e].mean() - (e.sum() - 1) / 2) / (~e).sum())
    for top in (.05, .1, .2): thr = np.quantile(p, 1 - top); h = p >= thr; x = s.run(s.btc(np.where(pred >= thr, 0, s.sig * s.size))); q[f"out in the wildest {int(100*top)}%"] = dict(precision=float(e[h].mean()), recall=float(h[e].mean()), gain_fall=float(s.score(x)[0]))
    O[f"warning of a {int(100*F)}% fall from the swing itself"] = q; print(F, clean(q))
save("early", O)
