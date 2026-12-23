"""After the event, not evidence: where Q1's panel gain comes from. Also Holm over the family."""
import sys; sys.argv = ["x", "none"]
from run import *
M = markets("e"); pr = json.load(open(f"{OUT}/practice.json")); w = pd.Series(pr["weights"]); lo = "2015-01-01"
def f1(m, c): inf = []; q = fdr(c, False, (.1,), inf)[0]; return m, pan_run(c, ref(c, False), fee(m)), pan_run(c, q, fee(m)), [d["year"] for d in inf if d["kept"] and d["year"] >= 2015]
r = Parallel(2)(delayed(f1)(m, c) for m, c in M.items()); A, B = {x[0]: x[1] for x in r}, {x[0]: x[2] for x in r}; k = {x[0]: x[3] for x in r if x[3]}; book_ = lambda R: (panel_book(R) * w).sum(axis=1); tot = {m: float(B[m][lo:].sum() * w[group_(m)] / sum(group_(z) == group_(m) for z in M)) for m in k}; s = sum(tot.values()); d = lambda R, out: {m: z for m, z in R.items() if m not in out}
one_ = lambda out: dict(zip(("gain", "se", "p"), months_boot(book_(d(A, out))[lo:], book_(d(B, out))[lo:])))
O = dict(q1_market_years={m: len(v) for m, v in k.items()}, q1_share_of_profit={m: v / s for m, v in sorted(tot.items(), key=lambda z: -z[1])}, all_markets=one_(()), without_USDTRY=one_(("USDTRY=X",)))
t = json.load(open(f"{OUT}/exam.json"))["tests"]; ps = sorted((t[f"q{i}"]["p"], f"q{i}") for i in range(1, 9)); h = {}; mx = 0
for i, (p_, n) in enumerate(ps): mx = max(mx, min(1, p_ * (8 - i))); h[n] = [p_, mx]
O["holm"] = h; g = rates(); O["lira_minus_dollar_rate_mean_since_2015"] = float((g.TRY - g.USD)["2015":].mean()); save("after", O)
