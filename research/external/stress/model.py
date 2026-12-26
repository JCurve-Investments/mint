"""What each account holds, where, on every day from 2020 to June 2025 (shares of the account), and its tested daily return.
Paper research only. Nothing dated 1 July 2025 or later is used (cut and asserted). Positions come from the two independent rebuilds."""
import sys, numpy as np, pandas as pd
R="/home/user/mw/research/external/"; sys.dont_write_bytecode=True
sys.path[:0]=[R+"audit/rebuild_mint",R+"audit/rebuild_reserves"]
import engine as e, reserves as rv
DAYS=pd.date_range("2020-01-01","2025-06-30"); LONG=pd.date_range("2015-10-01","2025-06-30"); N=len(DAYS)
MC="/tmp/ext/rebuild_mint/cache"; RC="/tmp/ext/rebuild_reserves"; DAILY="/tmp/r2/research/grand2/reserves/out/daily.csv"
HALF_B=.5; PAIR=.75; MICRO=.1*107135.          # one CME micro contract at the 30 June 2025 price used by the earlier report
# cash at the exchange, coins there, contracts (signed), then what sits with the broker, the fund custodian and the futures broker
COLS=["cash_m","coin_m","perp_m","cash_rb","coin_rb","perp_rb","cash_re","coin_re","perp_re","fund_b","fund_short","gold","bills","fut","fut_margin"]
EQ=[c for c in COLS if not c.startswith("perp") and c!="fut"]; EXCH=["cash_m","coin_m","cash_rb","coin_rb","cash_re","coin_re"]
SEC=["fund_b","fund_short","gold","bills"]
def cutassert(x):
    i=x.index; i=i.tz_localize(None) if i.tz is not None else i; assert i.max()<pd.Timestamp("2025-07-01"); return x
def at16(cb):
    cal=pd.date_range("2017-12-12","2025-06-30"); f=lambda h:pd.Series(cb.reindex(pd.DatetimeIndex(cal+pd.Timedelta(hours=h)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None),method="ffill").values,cal).ffill()
    return cal,f(15),f(16)
def fund_book(D,ma=True):
    """Size of the Bitcoin fund in account 5: decided on the 15:00 New York price, traded at 16:00 on share-market days, 200-day rule on."""
    cb=D["coinbase"].close.copy(); cb.index+=pd.Timedelta(hours=1); cal,s,f=at16(cb); s,f=s.values,f.values; n=len(s); v=e.ewvol(s,20)*365**.5; av=e.rolling_mean(s,200); ok=cal.isin(D["gold"].index)
    h=0.; i=k=1.; H=np.zeros(n); b0=False
    for t in range(n):
        if t: i*=1+h*(f[t]/f[t-1]-1); k=max(k,i)
        if ok[t]:
            b=bool(ma and s[t]<av[t]); w=0.
            if t>=30 and s[t]>s[t-30]: w=min(min(.4/v[t],1.)*(.5 if b else 1.)*(.5 if i<.85*k else 1.),.85)
            if (w==0 and h>0) or abs(w-h)>.2 or (b!=b0 and w!=h): h=w
            b0=b
        H[t]=h
    return pd.Series(H,cal).shift(1)
def build():
    D=e.load(MC,"gcf"); C=rv.load(RC); [cutassert(x) for x in (D["gold"],D["coinbase"],C["bill"],C["btcf"])]
    A=e.mint(D,"coinbase","real",True,full=True); L=e.mint(D,"coinbase","real",True,full=True,ma200=True)
    w={k:x[3].w[x[3].index.hour==0].rename(k) for k,x in (("A",A),("L",L))}; w={k:v.set_axis(v.index.normalize()) for k,v in w.items()}
    wg=A[2].w; _,P=rv.crypto(C); cr,_=rv.crypto(C); rg,rd=rv.regulated(C); w5=fund_book(D)
    nz=lambda s:s.set_axis(s.index.tz_localize(None)) if s.index.tz is not None else s
    hold=pd.Series(rd["hold"].astype(float).values,rd.index).shift(1,freq="D").reindex(DAYS,method="ffill")
    rw=pd.Series(rd["w"].values,rd.index).shift(1,freq="D").reindex(DAYS,method="ffill").fillna(0)
    d0=pd.read_csv(DAILY,index_col=0,parse_dates=True); ses=pd.Series(DAYS.isin(D["gold"].index),DAYS)
    hold4=((d0.reserve_funds_50k-d0.tbill).abs()>1e-6).reindex(DAYS).astype(float).where(ses).bfill().fillna(0)   # state read off the stored series itself, because its returns are used
    pc={k:nz(v[["w","mshare","on"]]).reindex(DAYS) for k,v in P.items()}
    b=pd.read_csv("/tmp/ext/series_daily.csv",index_col=0,parse_dates=True); d=cutassert(pd.read_csv(DAILY,index_col=0,parse_dates=True)); cutassert(b)
    z=lambda:pd.DataFrame(0.,DAYS,COLS)
    def mint(m,wk):
        s=z(); x=w[wk].reindex(DAYS); g=wg.reindex(DAYS); s.coin_m=m*HALF_B*PAIR; s.cash_m=m*HALF_B*(1-PAIR); s.perp_m=m*HALF_B*(x-PAIR); s.gold=m*.5*g; s.bills=m*.5*(1-g); return s
    def crypto(s,m):
        for t,k in (("b","BTCUSDT"),("e","ETHUSDT")):
            p=pc[k]; on=p.on.astype(float); s["coin_r"+t]=m/2*p.w*on; s["cash_r"+t]=m/2*(1-p.w)*on; s["perp_r"+t]=-(m/2*(1-p.w)/p.mshare.clip(lower=1e-3)).fillna(0)*on; s.bills+=m/2*(1-on)
        return s
    def fundres(s,m): s.fund_b+=m*.5*hold4; s.fund_short+=m*.5*hold4; s.bills+=m*(1-hold4); return s
    def contracts(s,m,size):
        k=np.floor(size*m/2/MICRO)*MICRO/(size*m/2); a=rw*k; s.fund_b+=m*a; s.fut-=m*a; s.fut_margin+=m*hold*(k>0)*(1-a); s.bills+=m*(1-a-hold*(k>0)*(1-a)); return s,k
    S={}; r={}; bill=b.tbill.reindex(DAYS); best,rule=b.best_mint.reindex(DAYS),b.rule200.reindex(DAYS)
    cre=nz(cr.ret).reindex(DAYS); extra=(rg.ret-rg.bill).reindex(DAYS).fillna(0)
    S["1 Best MINT"]=mint(1.,"A"); r["1 Best MINT"]=best
    S["2 60% + crypto reserve"]=crypto(mint(.6,"L"),.4); r["2 60% + crypto reserve"]=.6*rule+.4*cre
    for size in (10e3,50e3,250e3):
        n=f"3 60% + futures reserve ${size/1e3:.0f}k"; S[n],k=contracts(mint(.6,"L"),.4,size); r[n]=.6*rule+.4*(bill+k*extra-(k>0)*.0039/365*hold/hold.mean()*.5)   # .39 points a year of contract fees, from the earlier report
    S["4 60% + fund reserve"]=fundres(mint(.6,"L"),.4); r["4 60% + fund reserve"]=.6*rule+.4*d.reserve_funds_50k.reindex(DAYS)
    s=z(); x=w5.reindex(DAYS); g=wg.reindex(DAYS); s.fund_b=.3*x; s.gold=.3*g; s.bills=.3*(1-g); s=fundres(s,.4); q=.3*(1-x); s.fund_b+=q*.5*hold4; s.fund_short+=q*.5*hold4; s.bills+=q*(1-hold4)
    S["5 funds only"]=s; r["5 funds only"]=.6*d.mint_regulated_200.reindex(DAYS)+.4*d.reserve_funds_50k.reindex(DAYS)
    s=mint(.6,"A"); s.bills+=.4; S["6 60% + T-bills"]=s; r["6 60% + T-bills"]=.6*best+.4*bill
    for k,s in S.items(): assert np.allclose(s[EQ].sum(axis=1),1,atol=1e-9),k; assert not s.isna().any().any(),k
    r=pd.DataFrame(r); assert not r.isna().any().any()
    return dict(S=S,r=r,bill=bill,D=D,C=C,w=w,wg=wg,w5=w5,hold=hold,hold4=hold4,b=b,L=L,A=A,pc=pc)
def growth(x): return 100*((1+x).prod()**(365/len(x))-1)
def fall(x): v=np.append(1,np.cumprod(1+np.asarray(x))); return 100*float((1-v/np.maximum.accumulate(v)).max())
if __name__=="__main__":
    M=build(); O=[]
    for k,s in M["S"].items():
        x=dict(account=k,growth=growth(M["r"][k]),fall=fall(M["r"][k]))
        for n,v in dict(exchange=s[EXCH].sum(axis=1),broker=s[SEC].sum(axis=1),fund_bitcoin=s.fund_b,short_fund=s.fund_short,futures_broker=s.fut_margin,stable_cash=s[["cash_m","cash_rb","cash_re"]].sum(axis=1),coins=s[["coin_m","coin_rb","coin_re"]].sum(axis=1),bills=s.bills,gold=s.gold,net_contract=s[["perp_m","perp_rb","perp_re","fut"]].sum(axis=1),net_bitcoin=s[["coin_m","coin_rb","coin_re","perp_m","perp_rb","perp_re","fund_b","fut"]].sum(axis=1)-s.fund_short).items(): x[n+"_avg"],x[n+"_p95"],x[n+"_max"]=100*v.mean(),100*v.quantile(.95),100*v.max()
        O.append(x)
    O=pd.DataFrame(O).round(1); O.to_csv(R+"stress/exposure.csv",index=False); print(O.T.to_string(header=False))
