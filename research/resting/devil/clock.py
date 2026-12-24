"""How late is a Kraken book row? Compare its moves with Binance's mid at t+s. Also the 13 May 2021 case and stop-of-stress money."""
import glob, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
OFF=[-20,-10,-5,-3,-2,-1,0,1,2,3,4,5,7,10,15,20,30,45,60]
def day(f):
    b=pd.read_csv(f,usecols=["best_bid_price","best_ask_price","transaction_time"]).sort_values("transaction_time",kind="stable"); bt=b.transaction_time.values/1e3; m=np.log((b.best_bid_price.values+b.best_ask_price.values)/2); k=pd.read_parquet("/tmp/w/d/book_PF_XBTUSD.parquet"); d0=bt[len(bt)//2]//86400*86400; k=k[(k.t>=d0+300)&(k.t<d0+86000)]
    if len(k)<1000: return None
    y=np.diff(np.log((k.bid+k.ask)/2).values); t=k.t.values; return [np.corrcoef(y,np.diff(m[np.maximum(np.searchsorted(bt,t+s)-1,0)]))[0,1] for s in OFF]
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex: R=[r for r in ex.map(day,sorted(glob.glob("/tmp/w/bk/*bookTicker*.zip"))) if r]
    print(len(R),dict(zip(OFF,np.round(np.mean(R,0),4)))); print("best per day",[OFF[int(np.argmax(r))] for r in R])
    C=pd.read_parquet("/tmp/w/d/cb_BTC-USD.parquet").set_index("t").sort_index(); P=pd.read_parquet("/tmp/w/d/trade_PI_XBTUSD.parquet").set_index("t").sort_index(); t=1620864000
    print(C.loc[t-120:t+360].join(P.loc[t-120:t+360],rsuffix="_perp").to_string())
    import sys; sys.argv=["x"]; import pair as p; b=p.b; A=p.A; T=p.sleeve().abs(); g=lambda x,y:round(b.gain(x,y)["gain"],3); ac=lambda c:A+.5*(.01/365-T*c/100)
    for nm,bad,fl in (("own, perp a minute late",.1226,.991),("own, 5bp beyond",.0987,.931),("own, 10bp",.1566,.879),("own 5bp+late",.1826,.931),("all, 5bp",.0601,.911),("all 10bp",.0967,.833)):
        rs=fl*.25+(1-fl)*.45+.09+bad; print(nm,round(rs,3),"vs market",g(ac(.54),ac(rs)),"vs recorded",g(A,ac(rs)))
    print("break-even bad fill vs market (bp)",100*(.54-(.991*.25+.009*.45+.09)),"vs recorded",100*(1/(T.sum()/5)-(.991*.25+.009*.45+.09)))
    E=p.sleeve().abs(); tu=E.groupby(E.index.year).sum(); print("turnover by year",tu.round(2).to_dict())
    h=b.mint().h_btc["2020-07-01":].diff().abs(); print("trend turnover",h.sum()/5); f=lambda s:g(A,A+.5*h.fillna(0)*s/1e4); print("trend money per saving",{s:f(s) for s in (.56,.44,1.64,1.5,2.0)}, "both corrected vs recorded",g(A,ac(.3722)+.5*h.fillna(0)*1.64/1e4),"vs market",g(ac(.54),ac(.3722)+.5*h.fillna(0)*1.64/1e4))
