import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fast as F, sim
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); W0, Y = F.WARM, F.YEAR
Db, Dg = F.history(); full = "full" in sys.argv
WK = F.weekly(Db, Dg, None if full else sim.DEV[0]); N, SEED = 4000, 20261223; tag = "_full" if full else ""
mb, mg = WK["rb"].mean(), WK["rg"][WK["dg"]].mean(); sb, sg = WK["rb"].std(), WK["rg"][WK["dg"]].std()

def world(name, n=N, seed=SEED):
    P = F.resample(WK, n, W0 + Y, {"no memory (1-week blocks)": 1.0, "13-week blocks": 13.0}.get(name, 4.0), seed)
    k = {"half drift": .5, "no drift": 1.0, "reversed drift": 2.0}.get(name, 0.0)
    P["rb"] -= k * mb; P["rg"] -= k * mg * P["dg"]
    if name == "volatility x1.5":
        P["rb"] = np.maximum(mb + 1.5 * (P["rb"] - mb), -.95); P["rg"] = np.where(P["dg"], mg + 1.5 * (P["rg"] - mg), 0)
    if name == "gold tied to Bitcoin":
        z = .8 * (P["rb"] - mb) / sb + .6 * (P["rg"] - mg) / sg
        P["rg"] = np.where(P["dg"], mg + sg * z, 0)
    if name == "flat mean-reverting year":
        for r, m, dec in (("rb", mb, P["db"]), ("rg", mg, P["dg"])):
            e = np.log1p(P[r] - m * dec); x = np.zeros(n)
            for t in range(W0, W0 + Y):
                st = np.where(dec[:, t], e[:, t] - .05 * x, 0); x = x + st; P[r][:, t] = np.expm1(st)
    return P

def trades(H, net):
    """per-episode results pooled over paths, plain counting on decision-day labels"""
    o = []
    for h, x in zip(H, net):
        on = h > 1e-9; ch = np.flatnonzero(np.diff(np.r_[False, on, False].astype(int))); l = np.r_[0, np.cumsum(np.log1p(x))]
        o += [np.expm1(l[min(e + 2, len(x))] - l[s + 1]) for s, e in zip(ch[::2], ch[1::2])]
    return np.array(o)

def summary(P, cm=1.0):
    A = F.account(P, cm); x = A["acc"][:, W0:]; b = P and A["bh"][:, W0:]
    e, d, B, bd = np.prod(1 + x, 1) - 1, F.maxdd(x), np.prod(1 + b, 1) - 1, F.maxdd(b)
    tb = trades(A["Hb"][:800, W0:], A["b"][:800, W0:])
    nocost = np.prod(1 + F.account(dict(P, fb=P["fb"] * 0, fg=P["fg"] * 0), 0.0)["acc"][:, W0:], 1) - 1
    q = lambda v, p: round(100 * float(np.percentile(v, p)), 1)
    return dict(median=q(e, 50), p5=q(e, 5), p95=q(e, 95), profit_pct=round(100 * float((e > 0).mean())), beat_cash_pct=round(100 * float((e > .04).mean())),
                dd_median=q(d, 50), dd_worst5=q(d, 5), within20=round(100 * float((d > -.2).mean()), 1), within10=round(100 * float((d > -.1).mean()), 1),
                hold_median=q(B, 50), hold_dd_worst5=q(bd, 5), beats_hold_pct=round(100 * float((e > B).mean())), median_without_costs=q(nocost, 50),
                btc_cash_days=round(100 * float((A["Hb"][:, W0:] < 1e-9).mean())), btc_win=round(100 * float((tb > 0).mean())),
                btc_avg_win=round(100 * float(tb[tb > 0].mean()), 1), btc_avg_loss=round(100 * float(tb[tb <= 0].mean()), 1))

R = {"economies": {}, "shocks": {}}
for nm in ("as history", "half drift", "no drift", "reversed drift", "volatility x1.5", "no memory (1-week blocks)", "13-week blocks", "flat mean-reverting year", "gold tied to Bitcoin", "costs x2"):
    R["economies"][nm] = summary(world(nm), 2.0 if nm == "costs x2" else 1.0)
    print(nm, json.dumps(R["economies"][nm]), flush=True)

P0 = world("as history", 2000, SEED + 1); A0 = F.account(P0); n = len(P0["rb"]); ar = np.arange(n)
expo = .5 * A0["Hb"] + .5 * np.c_[np.zeros(n), A0["Hg"][:, :-1]]
ok = np.zeros_like(expo, bool); ok[:, W0 + 5:W0 + 300] = P0["dg"][:, W0 + 6:W0 + 301]
hi, lo = np.where(ok, expo, -1).argmax(1), np.where(ok, expo, 9).argmin(1)
R["exposure_at_shock"] = dict(high=float(np.median(expo[ar, hi])), low=float(np.median(expo[ar, lo])), btc_high=float(np.median(A0["Hb"][ar, hi])))

def shock(at, b0, g0, bd=0., gd=0., days=20, freeze=0, fund=False, clue=None, base=P0):
    P = {k: v.copy() for k, v in base.items()}; s = at + 1; T = P["rb"].shape[1]; t = np.arange(T)[None]
    P["rb"][ar, s] = (1 + P["rb"][ar, s]) * (1 + b0) - 1; P["rg"][ar, s] = (1 + P["rg"][ar, s]) * (1 + g0) - 1
    after = (t > s[:, None]) & (t <= (s + days)[:, None])
    P["rb"] += after * bd; P["rg"] += after * gd * P["dg"]
    if fund: P["fb"] = np.where((t >= s[:, None]) & (t < (s + 30)[:, None]), 1 / 365, P["fb"])
    kw = {}
    if freeze: kw["freeze"] = (t >= s[:, None]) & (t < (s + freeze)[:, None])
    if clue is not None: kw["ov"] = ((t >= s[:, None]) & (t < (s + days)[:, None]), np.full((n, T), float(clue)))
    A = F.account(P, **kw); x = A["acc"]
    rel = np.cumprod(1 + x, 1); pre = rel[ar, s - 1]; h = np.minimum(s + 30, T - 1)
    seg = np.where((t >= s[:, None]) & (t <= h[:, None]), rel, np.inf).min(1)
    b = np.cumprod(1 + .5 * P["rb"] + .5 * P["rg"], 1)
    q = lambda v: [round(100 * float(z), 1) for z in np.percentile(v, [5, 50, 95])]
    return dict(first_day=q(rel[ar, s] / pre - 1), worst_30d=q(np.minimum(seg / pre - 1, 0)), after_30d=q(rel[ar, h] / pre - 1), hold_after_30d=q(b[ar, h] / b[ar, s - 1] - 1), _a=rel[ar, h] / pre - 1)

S = {"Bitcoin -40% overnight": shock(hi, -.4, 0), "Bitcoin -30% and gold -10% together": shock(hi, -.3, -.1),
     "Bad news, keeps falling": shock(hi, -.1, -.04, -.01, -.004), "Bad news, bounces back": shock(hi, -.1, -.04, .01, .004),
     "Bad news, keeps falling, orders blocked 5 days": shock(hi, -.1, -.04, -.01, -.004, freeze=5),
     "Good news, keeps rising (MINT in cash)": shock(lo, .12, .04, .01, .004), "Good news, fades (MINT in cash)": shock(lo, .12, .04, -.01, -.004),
     "Bitcoin funding 100% a year for 30 days": shock(hi, 0, 0, fund=True), "No shock (same days)": shock(hi, 0, 0)}
C = {}
for nm, at, a in (("bad", hi, ((-.1, -.04, -.01, -.004), (-.1, -.04, .01, .004))), ("good", lo, ((.12, .04, .01, .004), (.12, .04, -.01, -.004)))):
    cont, rev = a; up = nm == "good"
    rule = [shock(at, *cont)["_a"].mean(), shock(at, *rev)["_a"].mean()]
    right = [shock(at, *cont, clue=float(up))["_a"].mean(), shock(at, *rev, clue=float(not up))["_a"].mean()]
    wrong = [shock(at, *cont, clue=float(not up))["_a"].mean(), shock(at, *rev, clue=float(up))["_a"].mean()]
    f = lambda p: p * np.mean(right) + (1 - p) * np.mean(wrong)
    C[nm] = dict(rule_continue=100 * rule[0], rule_reverse=100 * rule[1], rule_avg=100 * np.mean(rule), clue_perfect=100 * f(1), clue_65=100 * f(.65), clue_50=100 * f(.5), breakeven_accuracy=float((np.mean(rule) - np.mean(wrong)) / (np.mean(right) - np.mean(wrong))))
for v in S.values(): v.pop("_a")
R["shocks"], R["clue_value_30d_pct"] = S, C
json.dump(R, open(f"{OUT}/part_c{tag}.json", "w"), indent=1, default=float)
print(json.dumps({k: R[k] for k in ("exposure_at_shock", "shocks", "clue_value_30d_pct")}, indent=0, default=float).replace("\n", " ").replace("}, ", "},\n"))
