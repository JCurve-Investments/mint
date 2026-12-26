"""Check on days before July 2025 (not used by the paper test): the accounts of compare.py against Round IV's published engine.
Needs /tmp/past (research/round4/final with its data, see REVIEW notes). usage: replay.py"""
import sys, json, datetime as dt
sys.path.insert(0, '/tmp/past/research/round4/final/code')
import numpy as np, pandas as pd
import eng as G
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import compare as C
F, X = C.F, C.X
A, Z, LG = G.A, G.Z, G.LG
out = {}


# ---- 1. the decision rule, one book after the other, through own_decisions
def rule_check(M):
    W, V = G.btc_books(M, True, True)
    p6 = M.p[::6][:-1]
    bad = tot = 0
    for h in range(4):
        q = p6[h::4]; v = G.evol(q); s = np.zeros(len(q)); s[30:] = q[30:] > q[:-30]; m = pd.Series(q).rolling(200).mean().values; lo = np.where(m == m, q < m, False)
        H = G.book(q, s, v, lo, .4, 365., True, True, .15, False)[0]
        o = dict(held=0., idx=1., pk=1., px=q[0], low=False, br=False)
        for i in range(1, len(q)):
            e = o['idx'] * (1 + o['held'] * (q[i] / o['px'] - 1)); k = max(o['pk'], e); b = e < .85 * k
            w = C.wish(s[i], v[i], .40, 365, lo[i], b) if v[i] == v[i] else 0.
            n = w if C.trades_now(w, o['held'], lo[i], o['low'], b, o['br']) else o['held']
            bad += abs(n - H[i]) > 1e-9; tot += 1
            o = dict(held=n, idx=e, pk=k, px=q[i], low=lo[i], br=b)
    return bad, tot


def days_of(M, I, start):
    d0 = G.DAYS.get_loc(pd.Timestamp(start)); D = []
    for d in range(d0, G.ND):
        s = 24 * d
        g = [[str(G.DAYS[d].date()), float(I.pg[d]), float(I.wg[d - 1])]] if I.ses[d] else []      # filled at today's close: the size decided a session ago
        D.append(dict(day=str(C.START + dt.timedelta(d - d0)), real=G.DAYS[d], price=[float(x) for x in M.p[s:s + 25]], contract=[float(x) for x in M.p[s:s + 25]], high=[float(x) for x in M.H[s:s + 24]], low=[float(x) for x in M.L[s:s + 24]],
                      funding=float(M.fund[d]), bill=float(M.ir[d]), size=[float(x) for x in I.wb[4 * d:4 * d + 4]], vol=[float(x) for x in I.vb[4 * d:4 * d + 4]], gap=[None] * 4, gold=g, crash=float(M.kd[d]) * .10, notes=[], best_mint=0.))
    k = d0 - 1
    D[0]["gold_before"] = ["", float(I.pg[k]), float(I.wg[k - 1])]
    return D


def curve(rows, start):
    e = np.array([float(r["return"]) for r in rows]); return pd.Series(e, pd.date_range(start, periods=len(e)))


for fu in (.03, 'real'):
    M = G.world(fu)
    if fu == .03:
        out['decision rule: sizes that differ, of'] = rule_check(M)
    for name, ev, k in ((C.GROWTH, False, dict(k=.9)), (C.FULL, True, {})):
        I = G.inputs(M, True, ev); eng = G.ret(G.v2(M, I, **k))
        # wg in the engine is the size traded after close d; gold_book already lags the decision by one session
        D = days_of(M, I, '2019-12-01')
        for j, r in enumerate(D):
            d = G.DAYS.get_loc(r["real"])
            r["gold"] = [[r["day"], float(I.pg[d]), float(I.wg[d])]] if I.ses[d] else []
        d = G.DAYS.get_loc(pd.Timestamp('2019-12-01')); D[0]["gold_before"] = ["", float(I.pg[d - 1]), float(I.wg[d - 1])]
        rows, trades = [], []
        for a, b in C.trend_walk(name, D):
            rows.append(a); trades += b
        mine = curve(rows, '2019-12-01')
        x, y = mine[A:Z], eng[A:Z]
        out[f'{name} | {fu}'] = dict(mine=[round(G.cagr(x), 2), round(G.fall(x), 2)], published=[round(G.cagr(y), 2), round(G.fall(y), 2)], link=round(float(np.corrcoef(x, y)[0, 1]), 5), largest_day=round(float(100 * np.abs(x - y).max()), 3),
                                     closed=sum(int(r["closed_by_exchange"]) for r in rows), lowest_free_cash=min(float(r["free_cash"]) for r in rows), trades=len(trades), by_part=[round(sum(float(r[z]) for r in rows)) for z in ('bitcoin', 'gold', 'other')], worst_exchange=max(float(r["one_exchange_loss"]) for r in rows),
                                     realised_plus_open=round(float(rows[-1]["realised"]) + float(rows[-1]["unrealised"]) - (float(rows[-1]["equity"]) - 10000), 6),
                                     realised_check=round(sum(t.get("realised", 0) for t in trades)))

# ---- 2. CORE: trend pool against the engine's New York ledger; the reserve rests in T-bills here on both sides
M = G.world(.03); I = G.inputs(M, True); c = G.fundtrend(M, I); dv, f16, _ = G.ny(M)
y = pd.Series(.6 * c.r + .3 * M.ir + .1 * M.kd, G.DAYS)
d0 = 331; real = [x.date() for x in G.DAYS]
shift = dt.timedelta(0)
C.START = X.START = real[d0]                       # the calendar of New York must be the real one
half = X.half
D = []
ib, gl = f16 / 1000 * np.exp(-.0025 / 365 * np.arange(G.ND)), I.pg / 10 * np.exp(-.001 / 365 * np.arange(G.ND))
wgh = pd.Series(np.where(I.ses, I.wg, np.nan)).ffill().fillna(0).values
for d in range(d0, G.ND):
    live = X.nyse(real[d]) and bool(I.ses[d])
    D.append(dict(day=str(real[d]), ny15=float(dv[d]), ny16=float(f16[d]), px=dict(IBIT=[float(ib[d]), 0., 1.], GLDM=[float(gl[d]), 0., 1.], BITI=[20., 0., 1.]) if live else {}, future=None, bill=float(M.ir[d] * 365 + .0025), gold=[float(wgh[d]), .01], crash=float(M.kd[d]) * .10, notes=[], best_mint=0.))
D[0]["warm"] = dict(ny=[(str(real[d]), float(dv[d]), float(f16[d])) for d in range(d0 - 330, d0)], premium=[])
keep = X.half
for whole in (False, True):
    rows, trades = [], []
    X.half = lambda d: False                       # the engine trades half days too
    for a, b in C.core_walk(D, whole):
        rows.append(a); trades += b
    x = curve(rows, G.DAYS[331]); u, v = x[A:Z], y[A:Z]
    out[f'CORE, reserve idle, {"whole shares" if whole else "parts of shares"}'] = dict(mine=[round(G.cagr(u), 2), round(G.fall(u), 2)], published=[round(G.cagr(v), 2), round(G.fall(v), 2)], link=round(float(np.corrcoef(u, v)[0, 1]), 4),
        link_by_week=round(float(np.corrcoef(u.resample('W-FRI').sum(), v.resample('W-FRI').sum())[0, 1]), 4), trades=len(trades), by_part=[round(sum(float(r[z]) for r in rows)) for z in ('bitcoin', 'gold', 'other')])
X.half = keep
print(json.dumps(out, indent=1, default=float))
