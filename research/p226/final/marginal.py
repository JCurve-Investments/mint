"""What each entry changes in the hindsight mix of the positive entries (July 2020 to June 2025). usage: marginal.py -> out/marginal.json
Members of the mix are taken out, all others are added, at the mix's own scale. Hindsight only: a description, not proof."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); from bench import *
V = {r["code"]: r for r in json.load(open(f"{H}/../out/verdicts.json"))["rows"]}; O = json.load(open(f"{H}/../out/combined.json")); M = mint()["best"]; i = M.index >= "2020-07-01"; b = M.values[i]
X = {}
for c, r in V.items():
    f = f"{RAW}/p226/{c}.parquet"
    if r["inside"] or not r["traded"] or not os.path.exists(f): continue
    s = pd.read_parquet(f).r; w = r["real"].get("window"); s = s[w[0]:w[1]].dropna(); d = (s - M.reindex(s.index)).dropna() * (.2 / r["real"]["added_risk"] if "added_risk" in r["real"] else 1.)
    if c == "FUNDING-PARK": d = d - .32 / 36500                                                       # same correction as combine.py
    d = d.reindex(M.index)[i]
    if d.notna().sum() >= 365: X[c] = d.fillna(0).values
h = O["hindsight_all_positive"]; k = h["scale_used"]; J = h["codes"]; mix = sum(X[c] for c in J) * k
def daily(d): y = b + d; return (y * b.std() / y.std() - b) * 36500
full = daily(mix); print("mix", full.mean(), h["joint_capped"]["eq_pp"]); R = {}
for c, d in X.items():
    e = (full - daily(mix - k * d)) if c in J else (daily(mix + k * d) - full); n = len(e) // 91; q = e[:n * 91].reshape(n, 91).mean(1)
    R[c] = dict(change=float(e.mean()), se=float(q.std(ddof=1) / n ** .5), in_mix=c in J, years_picked=[y for y, p in O["honest"]["picks"].items() if c in p])
json.dump(clean(R), open(f"{H}/../out/marginal.json", "w"), indent=0); print(len(R)); print(sorted(((round(r["change"], 2), c) for c, r in R.items()), reverse=True)[:15])
