"""Stage 5b: how fast would a genuine-surprise trader need to be? Entry L minutes after the 08:30 release (L = 1, 2, 3, 5),
exit at release + 15 min. Direction = sign(z) x response sign estimated on TRAIN events (before 2025) from the 0-15 min move.
Uses true_surprise.py's events. Costs 0.18%. Test = 2025 onward. (A 1-minute entry needs a dedicated job that reads the
official figure at 08:30:00; MINT's 5-minute GitHub schedule cannot do it - GitHub cron can be delayed by many minutes.)"""
import io, contextlib, numpy as np, json
with contextlib.redirect_stdout(io.StringIO()):
    import true_surprise as T
C = T.C; out = {}
for a, s in T.A.items():
    for L in (1, 2, 3, 5):
        tr = []
        for t in ("CPI", "CORE", "NFP"):
            ev = [e for e in T.EVT if e["type"] == t and abs(e["z"]) >= T.DEAD]
            trn = [(np.sign(e["z"]), T.mv(s, C.idx(e["rel"]), C.idx(e["rel"]) + 15)) for e in ev if e["rel"] < T.SPLIT]
            beta = np.sign(np.nansum([z * r for z, r in trn]))
            for e in ev:
                if e["rel"] < T.SPLIT or not beta: continue
                i0 = C.idx(e["rel"]); x = C.trade(s, i0 + L, 15 - L, int(beta * np.sign(e["z"])))
                if x is not None: tr.append((i0, x))
        m = C.metrics(tr); out[f"{a} L={L}"] = m
        print(a, f"L={L}min", {k: m.get(k) for k in ("n", "mean_bp", "ci_bp", "hit", "sharpe")})
json.dump(out, open("instant.json", "w"), indent=1, default=str)
