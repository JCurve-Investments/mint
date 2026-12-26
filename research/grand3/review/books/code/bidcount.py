"""Only counts and cash of the live list of Kalshi bids (no result, no price statistic). Cash = 100 contracts x bid. Order inside the cash limit: yesterday's volume / bid, as registered."""
import gzip, json, glob, numpy as np
for f in sorted(glob.glob("/mnt/project-files/round3_records/bids/log/*.bids.jsonl.gz")):
    L = [json.loads(l) for l in gzip.open(f, "rt")]; N = [l for l in L if l["k"] == "N"]; c = np.array([l["b"] for l in N], float); a = np.array([l.get("qb") if l.get("qb") is not None else 1e9 for l in N], float); v = np.array([l["v"] for l in N], float); b = L[0]
    print(f[-30:], "bids", len(N), "cash for all", int(c.sum()), "a bid", round(c.mean(), 1), "| under 500 ahead", int((a < 500).sum()), "cash", int(c[a < 500].sum()), "| under 1,500", int((a < 1500).sum()), "cash", int(c[a < 1500].sum()), "| with any volume yesterday", int((v > 0).sum()), "cash", int(c[v > 0].sum()))
    o = np.argsort(-(v / c)); cs = np.cumsum(c[o]); u = np.lexsort((np.random.default_rng(1).random(len(c)),)); cu = np.cumsum(c[u])
    for C in (500, 1000, 2000, 5000, 10000, 20000, 50000): k = int((cs <= C).sum()); q = cs <= C; print(f"  ${C}: {k} bids ({100 * k / len(N):.0f}%) ranked, {int((cu <= C).sum())} at random; of the ranked, under 500 ahead {int((a[o][q] < 500).sum())}")
