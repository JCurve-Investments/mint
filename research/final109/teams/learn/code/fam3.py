"""Test A, trades and forecasts: C5-DIPS CLONES-FOUR MI1-E-LEARN on the new shares and the old years. Functions cut from RESOLVE-153's exam3.py, unchanged."""
from base import *; from base import _s
from sklearn.linear_model import Ridge
src = open("/home/user/mint/research/resolve153/teams/learn/code/exam3.py").read(); cut_ = lambda a, z: exec(src[src.index(a):src.index(z, src.index(a))], globals())
cut_("def weekly_sum(", "# -----"); cut_("def breaks(", "SETS ="); SE_ = "SETS"; cut_("def dips(", "vz ="); vz = macro()[0].vix; O = {}
DV = daily("dev"); shl = [m for m in DV["P"] if DV["g"][m] == "share" or m.startswith("^")]; use = lambda nm: {k: (v[list(pan(nm)["m"])] if hasattr(v, "columns") else v) for k, v in daily(nm).items()}; ST_ = ("us", "land", "new", "new4")
def two(tag, T, good, spans=(("new sets", ("us", "land"), CUT, "2026"), ("old years", ST_, "1995-01-04", CUT), ("all sets", ST_, CUT, "2026"))):
    """Better half against all: difference per trade in normal moves and reward for risk of the weekly sums, each share set at half (or equal) weight."""
    o = {}
    for n, sets, a, z in spans:
        q = T[(T.t >= a) & (T.t < z) & T.s.isin(sets)]; print("  ", n, len(q), end=" "); o[n] = picks(q.t.values, q.y.values, good[q.index.values], q.c.values, tag)
    o["primary"] = ST.pool([(o[n]["money"]["gain"], o[n]["money"]["se"]) for n in ("new sets", "old years")]); o["all"] = ST.pool([(o[n]["money"]["gain"], o[n]["money"]["se"]) for n in ("all sets", "old years")]); print(tag, "PRIMARY %.3f (%.3f) ALL %.3f (%.3f)" % (*o["primary"], *o["all"])); return o
def frozen(D0, D1, cols, pen, extra=None):
    """Score frozen at end 1994 for the old years, end 2004 after."""
    s = np.zeros(len(D1)); med = np.zeros(len(D1))
    for f, a, z in (("1994-12-01", "1995", CUT), ("2004-12-01", CUT, "2026")):
        tr = D0[(D0.t < f) & (D0.t > "1987")]; k = ((D1.t >= a) & (D1.t < z)).values; mu, sd = tr[cols].mean(), tr[cols].std(); Z = lambda q: ((q[cols] - mu) / sd).clip(-3, 3).fillna(0).values; w = 1 / tr.t.dt.to_period("W").map(tr.t.dt.to_period("W").value_counts()).astype(float).values; mod = Ridge(pen).fit(Z(tr), tr.y - tr.y.mean(), sample_weight=w); s[k] = mod.predict(Z(D1[k])); med[k] = np.median(mod.predict(Z(tr)))
    return s, med
D0 = dips(DV, shl, vz); D1 = pd.concat([dips(use(n), list(use(n)["P"]), vz).assign(s=n) for n in ST_], ignore_index=True); s, m = frozen(D0, D1, "depth jump fear breadth low".split(), 60.); O["C5-DIPS"] = two("C5-DIPS", D1, s > m); O["C5-DIPS"]["link"] = {n: evlink(D1.t.values[k], s[k], D1.y.values[k]) for n, k in (("new sets", (D1.t >= CUT) & D1.s.isin(["us", "land"])), ("old years", (D1.t < CUT) & (D1.t >= "1995")))}; print({k: sl(v) for k, v in O["C5-DIPS"]["link"].items()})
E0 = breaks(DV, list(DV["P"].columns)); E1 = pd.concat([breaks(use(n), list(use(n)["P"])).assign(s=n) for n in ST_], ignore_index=True); s, m = np.zeros(len(E1)), np.zeros(len(E1)); tc = [c for c in E0 if c.startswith("t_")]
for sd in (1, -1): k = (E1.side == sd).values; s[k], m[k] = frozen(E0[E0.side == sd], E1[k], tc, 300.)
O["CLONES-FOUR"] = two("CLONES-FOUR", E1, s > m); O["CLONES-FOUR"]["link"] = {n: evlink(E1.t.values[k], s[k], E1.y.values[k], E1.side.values[k]) for n, k in (("new sets", (E1.t >= CUT) & E1.s.isin(["us", "land"])), ("old years", (E1.t < CUT) & (E1.t >= "1995")), ("new sets, down", (E1.t >= CUT) & E1.s.isin(["us", "land"]) & (E1.side < 0)), ("old years, down", (E1.t < CUT) & (E1.t >= "1995") & (E1.side < 0)))}; print({k: sl(v) for k, v in O["CLONES-FOUR"]["link"].items()})
for sd, n in ((1, "up"), (-1, "down")): q = E1[E1.side == sd]; g = pd.Series(s > m)[q.index].values; q = q.reset_index(drop=True); O["CLONES-FOUR " + n] = two("clones " + n, q, g)
save("fam3", O)
