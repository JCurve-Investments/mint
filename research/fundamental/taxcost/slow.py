"""Part 4: do slower rules do better after tax, and does that survive choosing on earlier years only?"""
from led import *
import json
LOOK = {"30": (30,), "60": (60,), "90": (90,), "150": (150,), "mix": (30, 60, 90, 150)}; MODE = {"band .2": (.2, 0), "band .4": (.4, 0), "size fixed": (.2, 1)}
def rule(look, band, fixed, cap=.85):
    O = {}
    for h0 in (0, 6, 12, 18):
        q = H1[H1.index.hour == h0]; p = q.values; n = len(p); r = np.r_[0, p[1:] / p[:-1] - 1]; lam = .5 ** (24 / 480); on = np.zeros(n)
        for m in look: on[m:] += (p[m:] > p[:-m]) / len(look)
        v = np.nan; h = 0.; eq = pk = 1.; W = np.zeros(n)
        for i in range(1, n):
            eq *= 1 + h * r[i]; pk = max(pk, eq); v = r[i] ** 2 if v != v else lam * v + (1 - lam) * r[i] ** 2; w = min(on[i] * min(.4 / (v * 365) ** .5, 1) * (.5 if eq < .85 * pk else 1), cap)
            if fixed: h = 0. if w == 0 else (w if h == 0 else h)
            elif abs(w - h) > band or (w == 0 and h > 0): h = w
            W[i] = h
        O[h0] = pd.Series(W, q.index).reindex(IDX)
    return pd.DataFrame(O).ffill().fillna(0)
S = dict(pair=False, tbb=1.); RUL = {f"{l} days, {m}": rule(LOOK[l], *MODE[m]) for l in LOOK for m in MODE}; NOW = "30 days, band .2"
WINS = dict(pick1=("2016-01-01", "2020-01-01"), test1=("2020-01-01", "2025-06-27"), pick2=("2016-01-01", "2022-01-01"), test2=("2022-01-01", "2025-06-27"))
OUT = dict(history_starts=str(H1.index[0]), table={}, choice={}, structure="perpetual, no pair, idle cash in T-bills")
A = {}
for w, (a, b) in WINS.items():
    v0 = run(a, b, W=RUL[NOW], **S)["vol"]
    for n, W in RUL.items():
        k = scale(v0, start=a, end=b, W=W, **S)
        for t in ("ZERO", "IN-VDA", "NET30", "IN-SPEC"): A[w, n, t] = r = after(t, start=a, end=b, W=W, k=k, **S); OUT["table"].setdefault(w, {}).setdefault(n, {"k": k, "orders": r["orders_btc"], "maxexp": r["maxexp"]})[t] = r["cagr"]
for t in ("ZERO", "IN-VDA", "NET30", "IN-SPEC"):
    for i in "12":
        c = {n: A["pick" + i, n, t]["cagr"] for n in RUL}; best = max(c, key=c.get); d = diff(A["test" + i, best, t], A["test" + i, NOW, t]); T = {n: A["test" + i, n, t]["cagr"] for n in RUL}
        hs = [n for n in RUL if n != NOW]; OUT["choice"][f"{t} split {i}"] = dict(picked=best, pick_score=c[best], pick_now=c[NOW], test_picked=T[best], test_now=T[NOW], diff=d, rank_of_picked=sorted(T.values(), reverse=True).index(T[best]) + 1, rank_of_now=sorted(T.values(), reverse=True).index(T[NOW]) + 1, best_in_test=max(T, key=T.get), rank_link=float(pd.Series(c).corr(pd.Series(T), method="spearman")))
json.dump(OUT, open("/tmp/work/taxcost/slow.json", "w"), default=float)
print(pd.DataFrame({(w, t): {n: OUT["table"][w][n][t] for n in RUL} for w in WINS for t in ("ZERO", "IN-VDA", "NET30")}).round(1).to_string()); print({n: round(OUT["table"]["test1"][n]["orders"]) for n in RUL}, "k", {n: round(OUT["table"]["test1"][n]["k"], 2) for n in RUL})
for k, v in OUT["choice"].items(): print(k, v)
