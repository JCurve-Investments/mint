"""How much the rule trades: measured on the shares of the old test (Yahoo, 290 names) and on 261 US shares. Units a year for one unit bought plus one unit sold, buys and sells both counted."""
from core import *
def frame():
    N = pd.read_parquet(f"{RAW}/r153_quant/new.parquet", columns=["date", "adj", "m", "kind"]); N = N[N.kind.str.startswith("share") & (N.kind != "share_TR") & (N.date < END)]; P = N.pivot_table(index="date", columns="m", values="adj").resample("ME").last(); return P, N.drop_duplicates("m").set_index("m").kind
def turn(P, cols, years="2000"):
    P = P[cols]; s = np.log(P.shift(1)) - np.log(P.shift(12)); k = s.rank(axis=1, pct=True); r = P.pct_change(fill_method=None).fillna(0); T = 0
    for side in (k > 2 / 3, k <= 1 / 3): w = side.astype(float); w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0); g = w.shift(1) * (1 + r); g = g.div(g.sum(axis=1).replace(0, np.nan), axis=0).fillna(0); T = T + (w - g).abs().sum(axis=1)
    return float(T[years:].mean() * 12)
if __name__ == "__main__":
    P, K = frame(); T = {g[6:]: turn(P, K.index[K == g]) for g in K.unique()}; y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["date", "adj", "m", "kind"]); y = y[(y.kind == "share") & (y.date < END)]; U = y.pivot_table(index="date", columns="m", values="adj").resample("ME").last(); T["261 US shares"] = turn(U, list(U)); T["used"] = float(np.median(list(T.values()))); save("turnover", T); print(T)
