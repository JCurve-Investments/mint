"""Marks 6 and 7: one exchange stops withdrawals on any past day; money stuck in a planted jump; ten years with failing companies."""
from ledger2 import *
o = {}; M, m, vb, (p, H, L) = J.world(.03); HR = range(0, 24, 3); RS = {h: J.go(.03, hour=h, **V2)[2] for h in HR}; i0 = M.days.get_loc(pd.Timestamp(W)); days = np.arange(i0, M.n - 8)
def drill(react, delay, a=.95, b=.01, jump=None):
    """exchange 1 is lost at 00:00 of every day, nothing back. The other opens the missing contracts after `react` hours, money comes after `delay` hours. jump: planted price path (total move, straight, over `delay` hours) instead of history."""
    cl = n = 0; loss = []; lost = []; when = []; bare = []
    for h in HR:
        x = RS[h]; e = x.E.values[days]; cx, D, ck, q = (x[k].values[days] / e for k in ("cx", "D", "ck", "q")); eq1 = np.maximum((cx + np.maximum(D, 0)) / 2, 0); X = cx + ck + q; S1 = cx / 2 + ck; q2 = X - S1; c2, d2 = cx / 2, D / 2; bad = np.zeros(len(days), bool); r = np.ones(len(days)); T0 = days * 24; pnl = np.zeros(len(days)); B = np.zeros(len(days))
        for t in range(delay):
            Q = q / 2 if t < react else q2                                    # value of the contract at the starting price
            if t == react: B = (S1 + q / 2 - X) * (r - 1)                       # what the bare part did meanwhile
            if jump is None: hi, lo, r1 = H[T0 + t] / p[T0], L[T0 + t] / p[T0], p[T0 + t + 1] / p[T0]
            else: r1 = np.full(len(days), (1 + jump) ** ((t + 1) / delay)); hi = lo = r1
            w = np.where(Q < 0, hi, lo); bad |= (Q != 0) & (a * c2 * w + d2 + pnl + Q * (w - r) < b * np.abs(Q) * w); pnl += Q * (r1 - r); r = r1
        if react >= delay: B = (S1 + q / 2 - X) * (r - 1)
        tot = 100 * (eq1 - np.minimum(B, 0) + .001 * np.abs(q2 - q / 2)); cl += bad.sum(); n += len(days); loss.append(tot); lost.append(100 * eq1); bare.append(100 * -B); when += [str(M.days[days[k]])[:10] for k in np.flatnonzero(bad)]
    z = np.concatenate(loss); return dict(closed_of=[int(cl), n], closed_share_pct=100 * cl / n, loss_avg=float(z.mean()), loss_worst=float(z.max()), bare_worst=float(np.concatenate(bare).max()), closed_dates=sorted(set(when))[:12], dates=len(set(when)))
for r in (1, 24):
    for d in (24, 72): o[f"stop, other exchange takes over after {r} h, money after {d} h"] = drill(r, d)
o["stop, 1 h, 72 h, at 80/5"] = drill(1, 72, .8, .05)
for u in (.1, .2, .3, .4): o[f"stop, 1 h, price +{100*u:.0f}% before the money comes (72 h)"] = drill(1, 72, jump=u)
for u in (.2, .4): o[f"stop, 24 h, price +{100*u:.0f}% before the money comes (72 h)"] = drill(24, 72, jump=u)
# ---- money stuck at both exchanges, price moves, no corrections; what one exchange then holds
def stuck(u, a, b):
    c = n = 0; w = []; v = []
    for h in HR:
        x = RS[h][W:]; cx, D, ck, q = (x[k].values / x.E.values for k in ("cx", "D", "ck", "q")); f = 1 + u; d2 = D + q * u; E = 1 + (cx + ck + q) * u; c += ((q * u < 0) & (a * cx * f + d2 < b * abs(q) * f)).sum(); n += len(cx); w.append((50 * (cx * f + np.maximum(d2, 0)) / E + 12.5 * np.maximum(-q * f, 0) / E).max()); v.append((50 * np.maximum(cx * f + d2, 0) / E + 12.5 * np.maximum(-q * f, 0) / E).max())
    return dict(closed_share_pct=100 * float(c / n), one_exchange_loss_worst=float(max(w)), debts_netted=float(max(v)))
o["stuck"] = {f"{100*u:+.0f}%, {n}": stuck(u, a, b) for u in (.2, .4, .6, -.25, -.5) for n, a, b in (("95/1", .95, .01), ("80/5", .8, .05))}
# ---- ten years: the reviewer's method and seed, three forms
x = RS[0][W:]; v1 = J.go(.03)[2]["2015-10-01":]; v2 = RS[0]["2015-10-01":]; sh = (-v2.q).clip(lower=0) / v2.E; Lr = (.5 + .25 * (-v1.q).clip(lower=0) / v1.E).values; F = {}; N = 400000; rng = np.random.default_rng(5)
Le = {"version 1": exch_loss(v1, "2015-10-01").values / 100, "version 2": exch_loss(v2, "2015-10-01").values / 100}; Lk = {"version 1": (v1.ck / v1.E / 2).values, "version 2": (v2.ck / v2.E / 2).values}
for P_ in (.005, .01, .03):
    for com in (0., .5):
        a = {k: np.ones(N) for k in ("record", *Le)}
        for y in range(10):
            i = rng.integers(0, len(Lr), N); c = rng.random(N) < P_ * com; f1 = c | (rng.random(N) < P_ * (1 - com)); f2 = c | (rng.random(N) < P_ * (1 - com)); g = [rng.random(N) < .001 for _ in range(2)]; a["record"] *= 1 - Lr[i] * f1
            for k in Le: a[k] *= 1 - Le[k][i] * f1 - Le[k][i] * f2; a[k] *= 1 - Lk[k][i] * g[0]; a[k] *= 1 - Lk[k][i] * g[1]
        F[f"{100*P_:g}% a year, {'half shared' if com else 'independent'}"] = {k: dict(expected=100 * float((1 - q).mean()), **{f"over {t}": 100 * float((1 - q > t / 100).mean()) for t in (10, 20, 40)}) for k, q in a.items()}
o["ten years"] = F; save("events", o)
for k, v in o.items(): print(k, dd.clean(v)) if k not in ("ten years", "stuck") else [print("  ", a, dd.clean(b)) for a, b in v.items()]
