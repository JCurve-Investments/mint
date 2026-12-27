"""Part 1: what the Bitcoin half's money should earn."""
import sys; sys.path[:0]=["/home/user/mint/research/refine/bench","/home/user/mint/research/refine/cost"]
from dd import *; import costlib as k
OUT="/home/user/mint/research/refine/cost/out"; W={"2020":("2020-01-01","2025-06-26"),"2022":("2022-01-01","2025-06-26"),"2015":("2015-10-01","2025-06-30")}
def se(d,B=2000): d=np.asarray(d); return 36500*float(d[boot(len(d),B)].mean(1).std())
def f_exact(M):
    """funding booked on the six hours that end at its stamp (08, 16, 24), so a position opened at 00:00 does not collect the payment of 00:00"""
    f=pd.read_parquet(f"{RAW}/mind/funding.parquet"); f=f[f.s=="BTCUSDT"]; t=pd.to_datetime(f.t,unit="s").dt.round("h"); s=pd.Series(f.f.astype(float).values,t.values); s=s[s.index<=END]
    g=pd.Series(0.,M.t6[:-1]); j=s.index-pd.Timedelta("1ns"); j=j.floor("6h"); x=s.groupby(j).sum(); x=x[x.index.isin(g.index)]; g[x.index]=x.values; g[g.index<s.index.min()]=.03/1460; return g.values
def row(L,b): return dict(cagr=100*cagr(L.total),fall=100*mdd(L.total),gain=36500*(L.total-b).mean(),se=se(L.total-b),funding=36500*L.funding.mean(),interest=36500*L.interest.mean(),btc_cost=-36500*L.btc_cost.mean(),upkeep=36500*L.fees.mean(),on_exchange=100*L.exchange.mean(),on_exchange_max=100*L.exchange.max(),years={int(y):36500*z.mean() for y,z in (L.total-b).groupby(L.index.year)})
if __name__=="__main__":
    O={}
    for F in (.03,"actual"):
        M=real(F); c=mint(M); wb,wg=c["wb"],c["wg"]; R=k.ledger(M,wb,wg,"recorded"); f6=f_exact(M) if F=="actual" else None; o=O[str(F)]={}
        for v in ("binance","deribit","kraken40","kraken80","broker"):
            for D in ("A","B","C","DB","DC","E"):
                L=k.ledger(M,wb,wg,dict(design=D,venue=v)); o[f"{D}_{v}"]={w:row(L[s:e],R.total[s:e]) for w,(s,e) in W.items()}
        if f6 is not None:
            RX=k.ledger(M,wb,wg,"recorded",f6=f6)
            for D in ("A","DB","DC"): L=k.ledger(M,wb,wg,dict(design=D,venue="binance"),f6=f6); o[f"{D}_binance_exact"]={w:row(L[s:e],RX.total[s:e]) for w,(s,e) in W.items()}
            sw=pd.Series(k.switch(M),M.days); w=pd.Series(wb[::4],M.days); f=pd.Series(M.fund,M.days)
            o["facts"]={n:dict(fund_mean=100*f[s:e].mean(),fund_paid_by_trend=100*(f*w)[s:e].sum()/w[s:e].sum(),fund_trend_off=100*f[s:e][w[s:e]==0].mean(),switch_on=100*sw[s:e].mean(),switches=int((sw[s:e].diff()==1).sum()),fund_when_on=100*f[s:e][sw[s:e]>0].mean(),bills=100*(M.ir*365+.0025)[(M.days>=s)&(M.days<=e)].mean()) for n,(s,e) in W.items()}; print(clean(o["facts"]))
        print("==",F)
        for n,z in o.items():
            if n!="facts": print(f"{n:18s}",*[f"{w}: {z[w]['gain']:+.2f}({z[w]['se']:.2f}) cagr {z[w]['cagr']:.2f} fall {z[w]['fall']:.1f} |" for w in W],f"exch {z['2020']['on_exchange']:.0f}/{z['2020']['on_exchange_max']:.0f}%",{y:round(q,1) for y,q in z["2020"]["years"].items()})
    json.dump(clean(O),open(f"{OUT}/p1.json","w"))
    # margin: worst move between two daily top-ups
    h=pd.read_csv("/tmp/ext/binance_btcusdt_1h.csv",parse_dates=["open_time"]).set_index("open_time"); h=h[h.index<END]; M=real(); c=mint(M); w=pd.Series(c["wb"][::4],M.days)
    d0=h.open.resample("D").first(); up=(h.high.resample("D").max()/d0-1); dn=(h.low.resample("D").min()/d0-1); wd=w.reindex(d0.index); w4=pd.Series(c["wb"],M.t6[:-1]).resample("D").max().reindex(d0.index)
    mm={}
    for n in (1,2,7): hi=h.high.resample("D").max().rolling(n).max().shift(-(n-1))/d0-1; lo=h.low.resample("D").min().rolling(n).min().shift(-(n-1))/d0-1; mm[n]=dict(worst_rise=100*hi.max(),worst_fall_while_long=100*lo[w4>0].min(),worst_fall_scaled=100*(lo*w4).min(),days_rise_over_28=int((hi>.28).sum()),days_fall_over_28_long=int((lo[w4>0]<-.28).sum()))
    print(clean(mm)); json.dump(clean(mm),open(f"{OUT}/margin.json","w"))
