"""One final look at A1, A2, A3 and their mix, 2008 to June 2025."""
import json
from clues import *
R, C, K = load(); A = "2008-01-01"; O = {}; B = {}
def show(n, t, cl=None):
    O[n] = dict(net=stat(t, A), first=stat(t, None, "2007-12-31"), all=stat(t), by5={f"{a}-{a+4}": stat(t, str(a), str(a + 4)).get("sharpe") for a in (1993, 1998, 2003, 2008, 2013, 2018, 2021)}); print(n, O[n]["net"]); print("  all years", O[n]["all"]["sharpe"], O[n]["all"]["se"], O[n]["all"]["t"], O[n]["by5"])
    if cl is not None: O[n]["classes"] = {c: stat(cl[c], A) for c in cl}; print("  ", {c: (v.get("sharpe"), v.get("se")) for c, v in O[n]["classes"].items()})
SS = {n: pd.read_parquet(RUN + f"S_{n}.parquet") for n in ("A1", "A2", "A3")}
for n, S in SS.items(): t, cl, H = book(S, R, C, K, parts=True); B[n] = t; show(n, t, cl); O[n]["gross"] = stat(book(S, R, C, K, gross=True), A)
B = pd.DataFrame(B); B.to_parquet(RUN + "books_a.parquet"); mix = B.mean(axis=1); show("MIX3", mix); O["links between books"] = B.loc[A:].corr().round(2).to_dict(); print(B.loc[A:].corr().round(2))
g = np.random.default_rng(5); P = {n: [] for n in list(SS) + ["MIX3"]}; sh = lambda t: float(t.loc[A:].mean() / t.loc[A:].std() * 252 ** .5)
for _ in range(200):
    q = {}
    for n, S in SS.items():
        X = S.loc[S.dropna(how="all").index[0]:]; j = int(g.integers(500, len(X) - 500)); q[n] = book(pd.DataFrame(np.roll(X.fillna(0).values, j, 0), X.index, X.columns).reindex(CAL).where(S.notna()), R, C, K); P[n].append(sh(q[n]))
    P["MIX3"].append(sh(pd.DataFrame(q).mean(axis=1)))
for n in P: r = sh(B[n] if n in B else mix); O[n]["placebo_p"] = (1 + sum(x >= r for x in P[n])) / 201; O[n]["placebo_mean_sd"] = [float(np.mean(P[n])), float(np.std(P[n]))]; print(n, "placebo p", round(O[n]["placebo_p"], 3), np.round(O[n]["placebo_mean_sd"], 2))
json.dump(O, open("../out/final_a.json", "w"), indent=1)
