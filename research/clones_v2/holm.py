"""All counted exam p-values, Holm-corrected."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); L = lambda n: json.load(open(f"{H}/out/{n}.json")); v, d, s, l, o, r, m, n, f = map(L, "vol_exam dips_exam signals_exam fast_laggards_exam fast_orders_exam fast_risk_exam fast_monthend_exam news_exam fast_fed_old".split())
P = dict(E1=v["E1_forecast"]["p"], E2=v["E2_trading"]["p"], E3=v["E3_risk_steadiness"]["p"], E4=min(1, 2 * min(d["funds"]["test"]["p"], d["shares"]["test"]["p"])), E5=s["E5"]["p"], E6=l["0.5 60 resting"]["p"], E7=min(1, 2 * min(m["TLT"]["p"], m["IEF"]["p"])), E8=o["pooled"]["p"], E9=r["pooled"]["p"], E10=n["E10"]["p"], E11=n["E11"]["p"], E12=n["E12"]["price and news warning"]["test"]["p"], E13a=f["E13a_shares"]["p"], E13b=f["E13b_bitcoin"]["p"], E14=L("fast_monthend_old")["p"], E10b=L("news_exam2")["E10b"]["p"], E8b=L("fast_orders2_exam")["pooled"]["p"], E9b=L("fast_risk2_exam")["24 h, weak trend"]["p"])
q = 0; O = {}
for i, k in enumerate(sorted(P, key=P.get)): q = max(q, min(1, P[k] * (len(P) - i))); O[k] = [round(P[k], 4), round(q, 3)]
json.dump(O, open(f"{H}/out/holm.json", "w"), indent=1); print(O)
