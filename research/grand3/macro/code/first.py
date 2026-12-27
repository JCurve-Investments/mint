"""First look at A1, A2, A3, A5 (years before the final ones only) and the controls."""
import json, sys
from clues import *
R, C, K = load(); CUT = {"A1": "2007-12-31", "A2": "2007-12-31", "A3": "2007-12-31", "A5": "2016-12-31"}
def shift_control(S, a, b, n=60, seed=0, k=0.):
    g = np.random.default_rng(seed); out = []; first = S.dropna(how="all").index[0]; X = S.loc[first:]; sd = swing(R)
    for _ in range(n):
        j = int(g.integers(500, len(X) - 500)); Q = pd.DataFrame(np.roll(X.fillna(0).values, j, 0), X.index, X.columns).reindex(CAL).where(S.notna())
        save = R.copy()
        if k: globals()["R"] = R + (k * Q.shift(2).fillna(0) * sd)
        t = book(Q, globals()["R"], C, K); globals()["R"] = save; r = stat(t, a, b, n=300); out.append(r["t"])
    return [float(np.mean(np.array(out) > 1.645)), float(np.mean(out)), float(np.std(out))]
if __name__ == "__main__":
    O = {}
    for n in CUT:
        S = pd.read_parquet(RUN + f"S_{n}.parquet"); r = R.loc[:CUT[n]].reindex(CAL); t, cl, H = book(S.loc[:CUT[n]].reindex(CAL), r, C, K, parts=True); g = book(S.loc[:CUT[n]].reindex(CAL), r, C, K, gross=True)
        O[n] = dict(net=stat(t, None, CUT[n]), gross=stat(g, None, CUT[n]), classes={c: stat(cl[c], None, CUT[n]) for c in cl}); print(n, O[n]["net"], "gross", O[n]["gross"].get("sharpe")); print({c: (v.get("sharpe"), v.get("se")) for c, v in O[n]["classes"].items()})
        if len(sys.argv) > 1: O[n]["control_none"] = shift_control(S, None, CUT[n]); O[n]["control_planted"] = shift_control(S, None, CUT[n], n=30, k=.05); print("   none", O[n]["control_none"], "planted", O[n]["control_planted"])
    json.dump(O, open("../out/first_look.json", "w"), indent=1)
