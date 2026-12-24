"""Trade rules of the paper engine replayed on minute closes, and the account they make."""
from nw import *
P, LO = minutes(); N = len(P); FUND = funding_daily()
RT = .20          # round trip cost in percent (bench: .10 a side)
def first_hit(i0, i1, side, tgt, stp, be=False):
    """Exit minute, price and reason. Stop looked at first; seen at minute closes; the fill is the close that crossed. tgt or stp = None: not used."""
    e = P[i0]; x = side * 100 * (P[i0 + 1:i1 + 1] / e - 1)
    if not len(x): return i1, "window"
    a = np.argmax(x <= -stp) if stp is not None and (x <= -stp).any() else 10 ** 9; c = np.argmax(x >= tgt) if tgt is not None and (x >= tgt).any() else 10 ** 9
    if be and tgt is not None and (x >= tgt / 2).any():
        h = int(np.argmax(x >= tgt / 2)); y = x[h + 1:]; z = h + 1 + int(np.argmax(y <= 0)) if (y <= 0).any() else 10 ** 9; a = min(a, z) if a > h else a
    if a <= c and a < 10 ** 9: return i0 + 1 + int(a), "stop"
    if c < 10 ** 9: return i0 + 1 + int(c), "target"
    return i1, "window"
def rules(r, kind, shift=0, side=None, delay=0):
    """List of trades (entry, exit, side, stop%, gross%, reason, row). shift: minutes late. side: replaces MINT's call. kind: ride, confirm, fade, adaptive, follow, end, notarget, ride_be."""
    O = []; s_ = r.side.values if side is None else side
    for k, (i, sd, mid, win, sw, tr, rc, sg, pb, ns) in enumerate(zip(r.i.values, s_, r.mid.values, r.win.values, r.sig_win.values, r.trend.values, r.react.values, r.sigma.values, r.prob.values, r.n_made.values)):
        if sd == 0: continue
        i = i + shift; end = int(i + win * 60)
        if end + 2 >= N: continue
        kd = kind
        if kind == "adaptive":
            rr = sd * rc / mid; ts = sd * tr / sg
            if mid / RT < 3: continue
            if rr >= 1.5: kd = "fade"
            elif rr <= -.5 or ts <= -1: continue
            else: kd = "ride" if pb >= (.65 if ns >= 2 else .70) and ts >= -.5 else "confirm"
        if kd in ("ride", "ride_be"):
            if mid < 3 * RT: continue
            e = i + 1 + delay; sp_ = max(mid, sw); x, why = first_hit(e, end, sd, mid, sp_, kd == "ride_be"); O.append((e, x, sd, sp_, why, k))
        elif kd == "confirm":
            if mid < 3 * RT: continue
            j = np.arange(i, int(i + .34 * win * 60) + 1, 5); mv = sd * 100 * (P[j] / P[i] - 1); q = np.where(mv >= .25 * mid)[0]
            if not len(q): continue
            left = mid - mv[q[0]]
            if left < 3 * RT: continue
            e = int(j[q[0]]) + 1; sp_ = max(left, sw); x, why = first_hit(e, end, sd, left, sp_); O.append((e, x, sd, sp_, why, k))
        elif kd == "fade":
            ref = P[i] / (1 + rc / 100) if shift == 0 else P[i - shift] / (1 + rc / 100); j = np.arange(i, int(i + .34 * win * 60) + 1, 5); mv = sd * 100 * (P[j] / ref - 1); q = np.where(mv >= 1.5 * mid)[0]
            if not len(q): continue
            t = .5 * (mv[q[0]] - mid)
            if t < 3 * RT: continue
            e = int(j[q[0]]) + 1; sp_ = max(t, .5 * sw); x, why = first_hit(e, end, -sd, t, sp_); O.append((e, x, -sd, sp_, why, k))
        else:                                                       # gates.py's standard trade: no cost hurdle
            e = i + 1; sp_ = max(mid, sw); x, why = first_hit(e, end, sd, *dict(follow=(mid, sp_), end=(None, None), notarget=(None, sp_))[kd]); O.append((e, x, sd, sp_, why, k))
    t = pd.DataFrame(O, columns=["e", "x", "side", "stop", "why", "k"]); t["gross"] = t.side * 100 * (P[t.x.values.astype(int)] / P[t.e.values.astype(int)] - 1) if len(t) else []; t["net"] = t.gross - RT; return t.sort_values("e").reset_index(drop=True)
def account(t, start, end, cm=1., risk=.01, cap=.5, mult=None, limit=2):
    """Daily marked return of a paper account trading the list: risk share at the stop, cap a trade, two open positions, no borrowing."""
    days = pd.date_range(start, end); d0 = int(days[0].timestamp() // 60) - LO; pnl = np.zeros(len(days)); used = np.zeros(len(days)); op = []; took = np.zeros(len(t), bool); fu = FUND.reindex(days).fillna(0).values
    for q, (e, x, sd, sp_) in enumerate(zip(t.e.values, t.x.values, t.side.values, t.stop.values)):
        op = [o for o in op if o[0] > e]; m = 1. if mult is None else mult[q]; w = min(risk * 100 / sp_, cap) * m; w = min(w, 1. - sum(o[1] for o in op))
        if len(op) >= limit or w <= 1e-6: continue
        op.append((x, w)); took[q] = True; a, z = (e - d0) // 1440, (x - d0) // 1440
        if a < 0 or z >= len(days): continue
        g = [e] + [d0 + 1440 * (y + 1) for y in range(a, z)] + [x]; v = P[np.array(g)] / P[e]; pnl[a:z + 1] += w * sd * np.diff(v); hrs = np.diff(g) / 1440; pnl[a:z + 1] -= w * sd * fu[a:z + 1] * hrs; used[a:z + 1] += w * hrs; pnl[a] -= w * COST * cm; pnl[z] -= w * COST * cm
    return pd.Series(pnl, days), t[took], float(used.mean())
def events_btc(tag="btc"): return pd.read_parquet(f"{W}/ev_{tag}.parquet")
def alerts(r): return r[(r.f != "B4") & ~r.old & (r.prob >= .55) & (r.side != 0)].reset_index(drop=True)
def span(r): return str(r.made.min().normalize())[:10], str(min(r.made.max().normalize() + 6 * D, END - D))[:10]
def day_blocks(t, col="net"):
    """Mean and error of a trade result with trades of one 5-day block kept together."""
    if len(t) < 3: return dict(n=len(t))
    g = t.groupby(t.e // 7200)[col].agg(["sum", "size"]); m = g["sum"].sum() / g["size"].sum(); u = g["sum"] - m * g["size"]; return dict(n=len(t), blocks=len(g), mean=float(m), se=float((u ** 2).sum() ** .5 / g["size"].sum()))
