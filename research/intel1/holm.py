"""All counted exam p-values, Holm-corrected."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); L = lambda n: json.load(open(f"{H}/out/{n}.json"))
def g(d, *k):
    for x in k: d = d[x]
    return d["p"]
s = L("causes_shares"); m = L("matched_funds"); f = L("matched_falls"); o = L("options_exam")
P = dict(C1=g(L("causes_btc"), "C1", "better"), C2=g(L("causes_gold"), "C2", "better"), C3=g(L("causes_coins"), "C3", "better"), C5=g(L("causes_newsdrift"), "after_costs"), C6a=g(L("causes_newsexam"), "C6a_after_costs"), C6b=g(L("causes_newsexam"), "C6b_news_minus_none"), M1=.025, M2=.94, M3a=g(f, "futures"), M3b=g(f, "coins"), S=g(L("profit_exam"), "S against all votes"), P1=g(o, "P1 Ethereum", "test"), P2=g(o, "P2 Bitcoin", "test"))
for k in s:
    if "all own" not in k: P["C4 " + k] = g(s, k, "net")
q = 0; O = {}
for i, k in enumerate(sorted(P, key=P.get)): q = max(q, min(1, P[k] * (len(P) - i))); O[k] = [round(P[k], 4), round(q, 3)]
json.dump(O, open(f"{H}/out/holm.json", "w"), indent=1); print(O)
