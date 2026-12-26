"""Margin of the short leg when coins sit outside: price rise from the last resize of the pair to each day's high (daily top-up only through the resize)."""
from p1 import *
M=real(.03); c=mint(M); L=k.ledger(M,c["wb"],c["wg"],"best_outside"); h=pd.read_csv("/tmp/ext/binance_btcusdt_1h.csv",parse_dates=["open_time"]).set_index("open_time"); h=h[h.index<END]; hi=h.high.resample("D").max(); op=h.open.resample("D").first()
O={}
for band in (.0375,.02,.01):
    L=k.ledger(M,c["wb"],c["wg"],k.VARIANTS["best_outside"]|dict(pair_band=band)); t=L.pair_traded.reindex(hi.index)>1e-6; ref=op.where(t).ffill(); u=(hi/ref-1).dropna(); R=k.ledger(M,c["wb"],c["wg"],"recorded"); s,e=W["2020"]
    O[band]=dict(worst_rise=100*u.max(),date=str(u.idxmax().date()),days_over_30=int((u>.30).sum()),resizes=float(t.sum()/len(t)*365),gain=36500*(L.total-R.total)[s:e].mean()); print(band,O[band])
json.dump(clean(O),open(f"{OUT}/p1c.json","w"))
