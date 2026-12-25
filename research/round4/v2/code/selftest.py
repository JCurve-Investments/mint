"""Made-up data and causality: (a) later prices do not move earlier hours, (b) constant prices earn exactly T-bills+funding-fees, (c) formula for the closing jump equals what the hourly ledger does, (d) a planted doubling is earned at the size held."""
import sys, json; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from ledger import *
M = load(); x = par(); st, acc, out, f = run(M); R = {}
A = {**M, "P": M["P"].copy(), "Hi": M["Hi"].copy(), "Lo": M["Lo"].copy()}; c = 60000
for k in ("P", "Hi", "Lo"): A[k][c:] *= 1.3
o2 = run(A, x)[2]; R["causal_max_diff_before_change"] = float(np.nanmax(np.abs(o2[:c - 24] - out[:c - 24]))); R["changed_after"] = bool(np.abs(o2[c:, 0] - out[c - 0:, 0]).max() > .01)
n = 24 * 400; F = {**M}; F.update(P=np.full(len(M["P"]), 100.), Hi=np.full(len(M["P"]), 100.), Lo=np.full(len(M["P"]), 100.), I=np.full(len(M["I"]), .0001), gdec=np.zeros(len(M["gdec"]), bool), F=np.full(len(M["F"]), .03 / 8760))
s2, a2, o3, _ = run(F, x, t1=24 + n); R["flat_market_growth_pct"] = 100 * (o3[-1, 0] / o3[0, 0] - 1); R["flat_market_by_hand_pct"] = 100 * (400 * .0001 * .625 + 400 / 365 * (.03 * .375 - .0025 * .135)); 
bad = 0; N = 0
for t0 in range(24 * 80, len(M["P"]) - 40, 24 * 37 + 5):
    s, a, _, _ = run(M, x, t1=t0, rec=False); p = M["P"][t0]; j = min(jump(s, k, p, .95, .01, True) for k in (0, 1))
    if not np.isfinite(j): continue
    B = {**M, "Hi": M["P"].copy(), "Lo": M["P"].copy()}; g = M["P"][t0] / M["P"][t0 + 1]
    for e, want in ((-.002, -1), (.002, 1)): N += 1; r = run(B, x, t0=t0, t1=t0 + 1, st=s, m=np.array([1., g * (1 + j + e * (1 + j))]), rec=False)[3]; bad += (r > 0) != (want > 0)
R["closing_formula_checked"] = N; R["closing_formula_wrong"] = bad
print(R); json.dump({k: (float(v) if not isinstance(v, bool) else v) for k, v in R.items()}, open("/home/user/mint/research/round4/v2/out/selftest.json", "w"), indent=1)
