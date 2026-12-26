"""What takers really paid: (trade price - exchange mark), signed by side, outright trades only, 21 Nov 2024 to 30 June 2025, Bitcoin and Ethereum. Written as % of the coin and as volatility points."""
import glob, sys
from vl import *
from scipy.stats import norm
def tape(A):
    f = sorted(glob.glob("/tmp/work/volopt/tar/trades/*.parquet" if A == "BTC" else f"{VR}/tape_ETH/*.parquet")); L = []
    for g in f:
        x = pd.read_parquet(g); x = x.reindex(columns=["timestamp", "instrument_name", "direction", "amount", "price", "mark_price", "iv", "index_price", "block_trade_id", "combo_id", "liquidation"]); no = lambda c: x[c].isna() | x[c].astype(str).isin(["nan", "None", "none"]); L.append(x[no("block_trade_id") & no("combo_id") & no("liquidation")])
    x = pd.concat(L); assert x.timestamp.max() < 1751328000000; n = x.instrument_name.str.split("-", expand=True); x["K"] = pd.to_numeric(n[2].str.replace("d", "."), errors="coerce"); x["cp"] = n[3]; e = {q: (pd.to_datetime(q, format="%d%b%y") + pd.Timedelta(hours=8)).timestamp() * 1000 for q in n[1].unique()}; x["h"] = (n[1].map(e) - x.timestamp) / 3.6e6; return x
def table(A):
    x = tape(A); x = x[(x.h > 1) & (x.iv > 0)]; m = x.K / x.index_price - 1; T = x.h / 8760; s = x.iv / 100 * np.sqrt(T); d1 = np.log(x.index_price / x.K) / s + s / 2; vega = norm.pdf(d1) * np.sqrt(T) / 100; sg = np.where(x.direction == "buy", 1, -1); c = sg * (x.price - x.mark_price); O = {"trades": len(x), "days": int((x.timestamp // 86400000).nunique())}
    otm = np.where(x.cp == "C", m, -m)
    for nm, k in {"one day, at the money": (x.h.between(20, 33)) & (m.abs() < .015), "one day, 7-13% out": (x.h.between(20, 33)) & (otm > .07) & (otm < .13), "one month, at the money": x.h.between(480, 960) & (m.abs() < .04), "one month, 15-35% out": x.h.between(480, 960) & (otm > .15) & (otm < .35)}.items():
        q = c[k]; day = x.timestamp[k] // 86400000; dm = q.groupby(day).mean(); v = (q / vega[k])[vega[k] > 1e-4]; O[nm] = dict(n=int(k.sum()), price_pct_of_coin=100 * float(x.mark_price[k].median()), cost_pct_mean=100 * float(q.mean()), se=100 * float(dm.std() / len(dm) ** .5), cost_pct_median=100 * float(q.median()), cost_pct_weighted=100 * float(np.average(q, weights=x.amount[k])), vol_points_median=float(v.median()), vol_points_mean=float(v.clip(-20, 20).mean()), sells_only_mean=100 * float(q[sg[k] < 0].mean()), buys_only_mean=100 * float(q[sg[k] > 0].mean()))
    return O
if __name__ == "__main__": R = {A: table(A) for A in ("BTC", "ETH")}; save("spread", R); print(json.dumps(b.clean(R), indent=0))
