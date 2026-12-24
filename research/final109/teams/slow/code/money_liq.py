"""LIQUIDITY-BTC, US and foreign clue in equal parts, beside MINT on its own days; saves the three accounts of this team."""
from common import *
import io, contextlib, shutil
with contextlib.redirect_stdout(io.StringIO()): import t_liq as L
os.makedirs(f"{RAW}/f109", exist_ok=True); r = b.rets().btc.dropna()
for nm, zz in (("US and foreign", [L.us, L.fo]), ("foreign only", [L.fo]), ("US only (as before)", [L.us])):
    q = [sum(x) / len(zz) for x in zip(*[[k["2015-01-01":] for k in res.book(z.reindex(r.index).ffill(limit=5), r, .001, 63, 0)] for z in zz])]; j = res.judge(*q); a = j.pop("account"); print(nm, {k: round(j[k], 2) for k in ("eq_pp", "se", "lo", "hi", "x2cost_pp", "link_with_mint")}); dump("money_" + nm.split()[0], j)
    if nm == "US and foreign": a.to_frame("r").to_parquet(f"{RAW}/f109/LIQUIDITY-BTC.parquet")
shutil.copy(f"{O}/BTC-STOCKS_new_shares.parquet", f"{RAW}/f109/BTC-STOCKS.parquet"); shutil.copy(f"{O}/TRENDFUND.parquet", f"{RAW}/f109/TRENDFUND-GOLD.parquet")
for f in sorted(glob.glob(f"{RAW}/f109/*.parquet")): print(f, pd.read_parquet(f).index.max())
