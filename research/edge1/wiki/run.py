"""usage: run.py practice | exam. Rules in PREREG.md; statistics from inv1/run.py."""
import sys, json; W = "/home/user/wt/e8/research/edge1"; sys.path.insert(0, f"{W}/inv1"); A = sys.argv[1]; sys.argv = sys.argv[:1]
import importlib.util; q = importlib.util.spec_from_file_location("r1", f"{W}/inv1/run.py"); R = importlib.util.module_from_spec(q); q.loader.exec_module(R)
import numpy as np, pandas as pd
def views(*k):
    S = []
    for n in k: s = pd.Series(json.load(open(f"/tmp/e8/raw/e1/wiki/{n}.json"))).astype(float); s.index = pd.to_datetime(s.index); S.append(s[s.index < "2025-07-01"].asfreq("D"))
    return pd.concat(S, axis=1).sum(axis=1, min_count=len(S))
def clue(a, k, e=0, n=7, b=28): v = views(*k); return R.onto(np.log(v.rolling(n).mean() / v.shift(n).rolling(b).mean()), R.base(a)[0].index, 2 + e, 5)
SIX = ["en_Bitcoin"] + [f"{l}_Bitcoin" for l in ("de", "es", "fr", "ru", "ja")]
C = {"btc": (["en_Bitcoin"], "2015-09-01", "2021-01-01", dict(b91=dict(b=91), d3=dict(n=3), six=dict(k=SIX))), "gold": (["en_Gold_as_an_investment"], "2015-09-01", "2020-01-01", dict(b91=dict(b=91), d3=dict(n=3), gold=dict(k=["en_Gold"])))}
O = {}
for a, (k, s0, s1, nb) in C.items():
    e0 = str(pd.Timestamp(s1) - R.D)[:10]; e5 = str(pd.Timestamp(s1) - 32 * R.D)[:10]; x = clue(a, k); N = {m: clue(a, **{"k": k, **p}) for m, p in nb.items()}
    if A == "exam" and not json.load(open(f"{W}/wiki/out/practice.json"))[a]["to_exam"]: continue
    s, e = (s0, e5) if A == "practice" else (s1, "2025-06-30"); m = "2025-06-30" if A == "exam" else e0; L = R.link(x, a, s, e); z = R.scale(x, s0, e0)
    O[a] = dict(link=L, days21=R.link(x, a, s, e, 21), late=R.link(clue(a, k, 1), a, s, e, B=300)["link"], neighbours={n: R.link(y, a, s, e, B=300)["link"] for n, y in N.items()}, money=R.money(z, a, s, m), to_exam=bool(L["link"] > 0 and L["p"] < .2))
    if A == "exam": O[a]["right"] = {H: R.right(x, a, s, e, s0, e5, H) for H in (5, 21)}
    print(a, json.dumps(O[a], default=lambda v: round(float(v), 4)))
json.dump(O, open(f"{W}/wiki/out/{A}.json", "w"), indent=1, default=float)
