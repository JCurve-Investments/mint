"""Reads part A: the three-level model, MINT's points, old and new evidence."""
from rl import *
ID = "TM-BTCOTH REV1-TRAIL SCALE1-TIME SCALE1-PROOF BEHIND-HALF SLOW-DRIFT Q2-JUMP Q6-HIGH MI1-E-REGIME MI1-E-CONF".split()
Z = {}
for n in ("btc0", "early", "goldlike", "mineshare", "shares2", "oldcoins", "oldshares", "index", "raw", "money"):
    for s in ("", "_jump"):
        f = f"{WD}/A_{n}{s}.pkl"
        if os.path.exists(f):
            for (c, h, cm), T in pickle.load(open(f, "rb")).items(): Z.setdefault((c, h, cm), {})[n] = T
SETS = dict(new=dict(coins=("early", "mineshare"), gold=("goldlike",), shares=("shares2",)), all=dict(coins=("early", "oldcoins", "mineshare"), gold=("goldlike",), shares=("shares2", "oldshares"), index=("index",), raw=("raw",), money=("money",)))
E0 = lambda c: json.load(open([p for t in ("quant", "risk") if os.path.exists(p := f"/home/user/mint/research/resolve153/teams/{t}/entries/{c}.json")][0]))
def model(c, cm=1, which="all", own=True):
    e = E0(c); out = {}; pts = 0; C_ = {}
    for h, target, K, half in ((0, "coins", KB, "btc"), (1, "gold", KG, "gold")):
        if (c, h, cm) not in Z: continue
        z = Z[c, h, cm]; C = {}
        for cl, ns in SETS[which].items():
            T = {f"{n}:{m}": s for n in ns if n in z for m, s in z[n].items()}
            if c == 'Q2-JUMP': T = {m: s for m, s in T.items() if abs(s[1] - s[3]).sum() + abs(s[2] - s[4]).sum() > 1e-9}      # the switch needs 500 days of learning: leave out markets where it never acted
            if len(T) >= 4: C[cl] = klass(draws(T, 365 if cl == "coins" else 252))
        ob = []
        if h == 0 and z.get("btc0"): q0 = draws(z["btc0"], 365); q0 = (float(q0[0][0]), float(np.nanstd(q0[1]))); ob.append(q0); out["btc0"] = q0
        q = e.get(half)
        if own and isinstance(q, dict) and q.get("gain") is not None and cm == 1: ob.append((q["gain"] / K, q["se"] / K))
        x, om = predict(C, target, ob if (own or which == "new") else ()); pts = pts + K * x; out[half] = dict(points=summ(K * x), between_classes=om, by_class={k: (round(v["mean"], 4), round(v["se"], 4), "tau", round(v["tau"], 4), v["n"], round(v["better"], 2)) for k, v in C.items()}); C_[half] = C
    s = summ(pts); d = status.shrink(s["est"], s["se"]); return dict(points=s, chance=d[2], verdict=status.verdict(s["est"], s["se"]), rule_2b=s["upper95"] <= .10, mean_only=None) | out
if __name__ == "__main__":
    O = {}
    for c in ID:
        if (c, 0, 1) not in Z: continue
        O[c] = dict(all=model(c), new=model(c, which="new", own=False), doubled=model(c, 2)); r, n, d = O[c]["all"], O[c]["new"], O[c]["doubled"]; p = 1 - n["points"]["p_pos"]
        print(f"\n{c}: ALL {r['points']['est']:+.2f} ({r['points']['se']:.2f}) upper {r['points']['upper95']:+.2f} chance {r['chance']:.3f} {r['verdict']} 2b {r['rule_2b']} | NEW {n['points']['est']:+.2f} ({n['points']['se']:.2f}) up {n['points']['upper95']:+.2f} p {p:.3f} | x2 {d['points']['est']:+.2f} | settle", status.settle(r["points"]["est"], r["points"]["se"], 10, 5))
        for h in ("btc", "gold"):
            if h in r: print("  ", h, {k: round(v, 2) for k, v in r[h]["points"].items()}, "omega", round(r[h]["between_classes"], 3), r[h]["by_class"], r.get("btc0") if h == "btc" else "")
    json.dump(b.clean(O), open(f"{WD}/A_read.json", "w"), indent=1)
