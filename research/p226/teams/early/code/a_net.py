"""Network clues: HASH, ADDRESSES, MINER-INCOME, NETWORK-SUM on Bitcoin (money) and on other mined coins (does it exist?)."""
from lib import *
C = pd.read_parquet(f"{E_}/cm.parquet"); assert C.time.max() < END
def g(a, k): s = C[C.asset == a].set_index("time")[k].dropna(); return s[~s.index.duplicated()].asfreq("D").ffill(limit=3)
def hash_(h, a=30, bb=60):
    f, s = h.rolling(a).mean(), h.rolling(bb).mean(); lo = (f < s).values; o = np.zeros(len(h)); d, run = 1e9, 0
    for i in range(len(h)): d = 0 if (not lo[i] and run >= 5) else d + 1; run = run + 1 if lo[i] else 0; o[i] = np.exp(-d / 30) if not lo[i] else 0.
    return pd.Series(o, h.index)
def clue(coin, k, **w):
    if k == "HASH": s = hash_(g(coin, "HashRate"), **w)
    if k == "ADDRESSES": q = g(coin, "AdrActCnt"); s = np.log(q.rolling(w.get("a", 28)).mean() / q.rolling(w.get("bb", 182)).mean())
    if k == "MINER-INCOME": q = g(coin, "IssTotUSD"); n = w.get("n", 365); s = -np.log(q / q.rolling(n, min_periods=n // 2).mean())
    if k == "NETWORK-SUM":
        P = [std(clue(coin, j)) for j in ("HASH", "ADDRESSES", "MINER-INCOME") if not (coin == "xmr" and j == "ADDRESSES")]; X = pd.concat(P, axis=1); return X.mean(axis=1).where(X.notna().sum(axis=1) >= 2)
    s = s.replace([np.inf, -np.inf], np.nan); s.index = s.index + D; return s     # day d is known at the end of day d+1
NB = {"HASH": [dict(a=20, bb=40), dict(a=45, bb=90)], "ADDRESSES": [dict(a=14, bb=91), dict(a=28, bb=365)], "MINER-INCOME": [dict(n=180), dict(n=730)], "NETWORK-SUM": []}
COINS = "ltc bch doge etc dash zec eth xmr".split(); p = btc(); pb = g("btc", "PriceUSD"); pb = pd.concat([pb[pb.index < p.index[0]] / pb[p.index[0]] * p.iloc[0], p])
for k in NB:
    z = std(clue("btc", k)); z = z[z.index < END]; r = b.apply_clue(z["2015-07-19":], "btc", "size"); o = dict(real=r, uses=uses(z["2015-07-19":], "btc", "size"))
    y = ahead(pb, 5); o["link_raw"] = lk(z["2012":], y, "2021-01-01"); o["link_clean"] = lk(*resid(z["2012":], pb, y), "2021-01-01"); o["link_21d"] = lk(z["2012":], ahead(pb, 21), "2021-01-01"); o["neighbours"] = {str(w): b.apply_clue(std(clue("btc", k, **w))["2015-07-19":], "btc", "size")["eq_pp"] for w in NB[k]}
    A, B_ = {}, {}
    for a in COINS:
        if k == "ADDRESSES" and a == "xmr": continue
        q = g(a, "PriceUSD"); x = std(clue(a, k)); x = x[x.index < ("2022-09-15" if a == "eth" else "2025-07-01")]; x = x[x.index > q.index[0] + 400 * D]; A[a] = (x, ahead(q, 5)); B_[a] = resid(x, q, ahead(q, 5))
        # own coin minus Bitcoin: removes the part that is only "coins move with Bitcoin"
    o["panel"] = panel(A); o["panel_clean"] = panel(B_); o["panel_21d"] = panel({a: (A[a][0], ahead(g(a, "PriceUSD"), 21)) for a in A}); res(k, o); z["2015-07-19":].to_frame("z").to_parquet(f"/tmp/work/early/res/{k}_z.parquet"); series_of(z["2015-07-19":], "btc", "size").to_frame("r").to_parquet(f"/tmp/work/early/res/{k}.parquet")
