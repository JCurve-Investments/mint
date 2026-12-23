"""Does the gold brake's timing slip in fast.simulate (it sees the return to the next close) change SIM-1's results? Compares it with v1.leg, whose brake uses only known returns.
Needs ENGINE_ROOT and TRY=3."""
import json, os, sys
import numpy as np
os.environ["TRY"] = "3"; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "v1"))
import final as Z
V, F = Z.V, Z.F; R = {}
for nm in ("as history", "no drift", "reversed drift", "flat mean-reverting year"):
    P = V.world(Z.WK["recent"], nm, 3000, 9401); a = F.account(P, 1.0); b = V.account(P, "A0", 1.0, 1.0, **V.OLDC); f = lambda A: (lambda x: dict(median=round(100 * float(np.median(np.prod(1 + x, 1) - 1)), 2), within20=round(100 * float((F.maxdd(x) > -.2).mean()), 1)))(A["acc"][:, V.W0:]); g = lambda A: round(100 * float(np.median(np.prod(1 + A["g"][:, V.W0:], 1) - 1)), 2)
    R[nm] = dict(simulator=f(a), correct_timing=f(b), gold_median=[g(a), g(b)], gold_days_changed_pct=round(100 * float((np.abs(a["Hg"] - b["Hg"])[:, V.W0:] > 1e-9).mean()), 2), btc_days_changed_pct=round(100 * float((np.abs(a["Hb"] - b["Hb"])[:, V.W0:] > 1e-9).mean()), 2))
json.dump(R, open(f"{HERE}/out/check_brake.json", "w"), indent=1); print(json.dumps(R))
