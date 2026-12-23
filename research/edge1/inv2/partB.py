"""EDGE-1 inv2 part B: the largest winners and losers of the simple books with the new clues at entry (as standard scores against all entries of the book)."""
from exam import *
import exam
O = {}
def trades_of(m):
    if m == "gold 30-day":
        c = yh("GLD").adj; t = pd.DataFrame([]); import winners as Wn
        g = Wn.cal(c); v = pd.Series(K.vol(c.pct_change().fillna(0).values[None])[0], c.index).reindex(g.index).ffill() * (252 / 365) ** .5; on = (g > g.shift(30)).values.astype(float); p = g; kind = "other"; nm = "gold"; cost = .001
    else: B = Bench("btc" if m == "btc" else "gold"); p, on, v = B.c, B.on, pd.Series(B.v, B.c.index) * (1 if m == "btc" else (252 / 365) ** .5); kind, nm, cost = ("coin", "BTCUSDT.0", .002) if m == "btc" else ("other", "gold", .001)
    e = np.flatnonzero(np.diff(np.r_[0, on]) == 1); x = np.flatnonzero(np.diff(np.r_[on, 0]) == -1); j = np.minimum(x + 1, len(p) - 1); l = np.log(p.values); X = pd.DataFrame(dict(m=nm, kind=kind, t0=p.index[e], t1=p.index[j], vol=np.log(v.values[e] + 1e-9))); X["pct"] = 100 * (np.exp(l[j] - l[e]) - 1); X["net"] = l[j] - l[e] - cost; X["best_pct"] = [100 * (np.exp(l[a:b + 1].max() - l[a]) - 1) for a, b in zip(e, j)]; X["y"] = X.net / (np.exp(X.vol) * 30 ** .5); X["back30"] = [100 * (np.exp(l[a] - l[a - 90]) - 1) if a > 90 else np.nan for a in e]; X = attach(X[X.t0 >= ("2018-01-01" if m == "btc" else "2005-01-01")].reset_index(drop=True)); return X
for m in ("btc", "gold 30-day", "gold 50/200"):
    X = trades_of(m); cols = [c for c in (CC if m == "btc" else FC) if X[c].notna().any()]; Z = ((X[cols] - X[cols].mean()) / X[cols].std()).round(1); X["class"] = np.where(X.net > 0, np.where(X.back30 < 0, "recovery", "continued trend"), np.where(X.best_pct < 1.5 * 100 * np.exp(X.vol), "failed at once", np.where(X.back30 < 0, "bounce, then further fall", "failed breakout"))); n = min(10, len(X) // 3); L = {}
    for nm_, i in (("best", X.y.nlargest(n).index), ("worst", X.y.nsmallest(n).index)): L[nm_] = [dict(entry=str(X.t0[k])[:10], exit=str(X.t1[k])[:10], pct=round(X.pct[k], 1), units=round(X.y[k], 2), kind=X["class"][k], **{c: (None if not np.isfinite(Z[c][k]) else float(Z[c][k])) for c in cols}) for k in i]; L[nm_ + " average clues"] = Z.loc[i].mean().round(2).to_dict()
    top = X.y >= X.y.quantile(.9); O[m] = dict(trades=len(X), losers=float((X.net <= 0).mean()), best_tenth_share_of_profit=float(X.net[top].sum() / X.net.sum()), clue_link_with_result={c: [float(st.spearmanr(X[c], X.y, nan_policy="omit")[0]), int(X[c].notna().sum())] for c in cols}, **L); print(m, len(X)); d = pd.concat([X[["t0", "t1", "pct", "y", "class"]].round(2), Z], axis=1); print(d.loc[list(X.y.nlargest(n).index) + list(X.y.nsmallest(n).index)].to_string()); print("averages best/worst", L["best average clues"], L["worst average clues"], O[m]["clue_link_with_result"])
json.dump(O, open(f"{HERE}/out/partB_lists.json", "w"), indent=1, default=lambda v: round(float(v), 5))
