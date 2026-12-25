"""After the look: Holm, upper limits, learning apart from the start mix, half against half of the market sets."""
from real import *
R = json.load(open(f"{OUT}/real_conf.json")); DV = json.load(open(f"{OUT}/real_dev.json")); L = list(LEARN); p = sorted((R["learners"][k]["both"][2], k) for k in L); h = 0; O = {"registered": {}}
for i, (q, k) in enumerate(p): h = max(h, min(1, q * (7 - i))); b = R["learners"][k]["both"]; O["registered"][k] = dict(gain=b[0], se=b[1], p=q, holm=h, upper95=b[0] + 1.645 * b[1], dev=DV["learners"][k]["both"][:2], double_cost=R["double cost"][k]["both"][0])
G = prepare(conf()); PR = {"MIX": mix, "MIX start": REF["start mix, never learns"], "MIX-FORGET": mixforget, "YEARLY": yearly, "YEARLY foreign": placebo(yearly), "SHRUNK": shrunk, "SHRUNK foreign": placebo(shrunk), "MIX foreign": placebo(mix)}; D, _ = evaluate(G, PR)
for a, b in (("MIX", "MIX start"), ("MIX-FORGET", "MIX start"), ("MIX", "MIX-FORGET"), ("MIX", "MIX foreign"), ("YEARLY", "YEARLY foreign"), ("SHRUNK", "SHRUNK foreign")): z = block({m: (D[a][m][0] - D[b][m][0], D[a][m][1]) for m in D[a]}, PP, W2); O[f"{a} less {b}"] = {g: [v["diff"], v["se"]] for g, v in z.items()}
for k, v in O.items(): print(k, json.dumps(clean(v), indent=0) if k == "registered" else clean(v))
save("after", O)
