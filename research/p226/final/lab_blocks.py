"""Second laboratory maker (real 60-day blocks) for every entry that used lab_clue. usage: lab_blocks.py <part> <parts>"""
import glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); import bench as b
V = {r["code"]: r for r in json.load(open(f"{H}/../out/verdicts.json"))["rows"]}; J = {}
for f in sorted(glob.glob(f"{H}/../teams/*/entries/*.json")):
    e = json.load(open(f)); l = e.get("lab") or {}
    if l.get("format") not in b.FORMATS + ("stream",) or "moderate" not in (l.get("results") or {}): continue
    m = (e.get("forecast") or {}).get("link") if "as_measured" in l["results"] else None; k = (l["format"], l["asset"], l["horizon_days"], l.get("clue_halflife", 5), l.get("active_share", 1.), l.get("markets", 1), l.get("extra_late", 0), None if m is None else round(m, 3)); J.setdefault(k, []).append(e["code"])
K = sorted(J, key=str)[int(sys.argv[1])::int(sys.argv[2])]; O = {}
for k in K:
    r = b.lab_clue(k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], n=60, exam=False)["results"]
    for c in J[k]: O[c] = {i: r[i]["gain"] for i in ("none", "weak", "moderate", "strong", "as_measured") if i in r}
json.dump(b.clean(O), open(f"/tmp/work/final/blocks_{sys.argv[1]}.json", "w")); print(len(K), len(O))
