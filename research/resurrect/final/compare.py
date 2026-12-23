"""Report 2: every version of MINT on the same days. No new test: nothing here is counted or adopted. usage: compare.py  (after exposure.py, inv1/run.py, inv1/fix.py, dips_income/mix.py)"""
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from common import *
W = "/tmp/work/fin"; A, Z = "2020-01-01", "2025-06-26"; ix = pd.date_range(A, Z)
B = best().reindex(ix); X = pd.read_parquet(f"{W}/exposure.parquet").reindex(ix).fillna(0); I = pd.read_parquet(f"{RAW}/t3/inv1_series.parquet").reindex(ix); C = pd.read_parquet(f"{RAW}/t3/inv1_capped.parquet").reindex(ix); M = pd.read_parquet(f"{RAW}/dips_income/combination.parquet").best_plus_mix.reindex(ix)
tm = {a: json.load(open(f"{W}/tm_{a}.json")) for a in ("btc", "gold")}                       # git show origin/claude/timemachine-hybrid:docs/timemachine/replay_hybrid_*.json
def line(a, v, late): s = pd.Series(v, pd.to_datetime([d[0] for d in tm[a]["days"]])); s = s.shift(1) if late else s; return s.reindex(pd.date_range("2019-12-31", Z)).ffill().pct_change().fillna(0).reindex(ix)
half = lambda f: .5 * f("btc", False) + .5 * f("gold", True)                                 # gold's lines are labelled one session early (found by TM datefix), so they are moved one session on
eq = lambda k: half(lambda a, l: line(a, tm[a]["equity"][k], l)); spot = lambda a: line(a, [d[1] for d in tm[a]["days"]], a == "gold")
rb, rg = spot("btc"), spot("gold"); to = lambda k: .5 * sum(tm[a]["meta"]["summary"][{"original": "ORIG", "hybrid_frozen": "HYBF", "hybrid": "HYB"}[k] if not (a == "gold" and k == "hybrid") else "REGIME"]["turnover_yr"] for a in tm)
yrs = len(ix) / 365; turn = lambda mb, mg: float((.5 * (X.btc_turn * mb) + .5 * X.gold * 0 + .5 * (X.gold_turn * mg)).sum() / yrs + (.5 * X.btc * pd.Series(mb, ix).diff().abs().fillna(0)).sum() / yrs + (.5 * X.gold * pd.Series(mg, ix).diff().abs().fillna(0)).sum() / yrs)
o = np.ones(len(ix)); S = {
 "Original MINT (Time Machine learner)": (eq("original"), to("original")), "Hybrid MINT, learning": (eq("hybrid"), to("hybrid")), "Hybrid MINT, frozen": (eq("hybrid_frozen"), to("hybrid_frozen")),
 "Best MINT today (no intelligence)": (B.best, turn(o, o)), "Trend only, no income part": (.5 * B.btc + .5 * B.gold, turn(o, o)),
 "Big-winner sizing, as published": (I.candidate, turn(C.size_btc.values, C.size_gold.values)), "Big-winner sizing, cap kept": (C.capped, turn(C.size_btc_capped.values, C.size_gold.values)), "Its clue-free twin": (I.twin, turn(o * twin(C.size_btc, B.btc != 0), o * twin(C.size_gold, B.gold != 0))),
 "Core plus overlay": (I.core, turn(C.size_btc_core.values, C.size_gold_core.values)), "Best MINT plus income mix at 20%": (M, None), "Buy and hold, half Bitcoin half gold": (.5 * rb + .5 * rg, None), "Buy and hold Bitcoin": (rb, None)}
mb = rb.resample("MS").apply(lambda x: (1 + x).prod() - 1); top = mb.nlargest(13).index; mk = np.isin(ix.to_period("M"), top.to_period("M")); q = rb.groupby(ix.to_period("Q")).transform(lambda x: (1 + x).prod() - 1); reg = {"rising": (q > .2).values, "falling": (q < -.1).values}; reg["sideways"] = ~reg["rising"] & ~reg["falling"]
b = B.best.values; R = {}
for n, (s, t) in S.items():
    s = s.fillna(0); x = s.values; e = x * b.std() / x.std(); w = s.rolling(30).sum(); k = np.sort(x)[:max(1, round(.01 * len(x)))]
    R[n] = dict(per_year=100 * cagr(x), risk=100 * x.std() * 365 ** .5, sharpe=sharpe(x), worst_daily_fall=100 * drawdown(x), average_worst_1pct_day=100 * k.mean(), worst_month=100 * float(s.resample("MS").apply(lambda z: (1 + z).prod() - 1).min()), turnover=t, extra=None if s is S["Best MINT today (no intelligence)"][0].fillna(0) or np.allclose(x, b) else {i: v for i, v in gain(b, x).items() if i in ("gain", "se", "range90")},
                kept_of_best_months=100 * float(e[mk].sum() / b[mk].sum()), by_market={r: 100 * 365 * float(x[m].mean()) for r, m in reg.items()}, by_year={int(y): 100 * float(np.prod(1 + x[ix.year == y]) - 1) for y in range(2020, 2026)})
O = dict(window=[A, Z], quarters={r: int(len(set(ix.to_period("Q")[m]))) for r, m in reg.items()}, best_months=[str(z)[:7] for z in sorted(top)], check=dict(best_2020_to_june_2025=100 * cagr(best("2020-01-01")["best"]), original_btc=100 * cagr(line("btc", tm["btc"]["equity"]["original"], False)), original_gold=100 * cagr(line("gold", tm["gold"]["equity"]["original"], True)), holding_explains_btc=float(np.corrcoef(X.btc * rb, B.btc)[0, 1])), versions=R)
P = dict(R1=.6581, R2=.9764, R3=.6796, R4=.6677) | {"P1": .105, "P2": .55, "P3": .997, "P4": .55, "N1": .29, "N2": .30, "V1": 1e-4, "V2": .26, "C1": .249, "C2": .005, "D1": 5e-4, "D2": 1., "K1": .18, "K2": 1., "K3": 1., "K4": 1.}; O["holm over the audit's 20 counted tests"] = {k: dict(p=P[k], holm=v) for k, v in holm(P).items()}
save(HERE, "compare", O); print(pd.DataFrame({n: {k: v for k, v in r.items() if not isinstance(v, dict)} | {"gain": (r["extra"] or {}).get("gain"), "se": (r["extra"] or {}).get("se"), **r["by_market"]} for n, r in R.items()}).T.astype(float).round(2).to_string()); print(O["check"], O["quarters"])
