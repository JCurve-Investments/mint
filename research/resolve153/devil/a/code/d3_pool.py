"""Devil A: pooled evidence by the PREREG rule for TM-CARRY and REV1-STATE; the 30-day rule on coins, own code."""
import json,numpy as np,pandas as pd; from scipy import stats as st
R="/tmp/e8/raw"; V=json.load(open("/home/user/mint/research/resolve153/out/verdicts.json")); mu,tau=V["prior_sr"]; g=np.linspace(-8,8,16001)
def chance(x,s,mu=mu,tau=tau): w=st.t.pdf((g-mu)/tau,5)*st.norm.pdf((x-g)/s); w/=w.sum(); return float(w[g>0].sum()),float((w*g).sum())
def pool(I): v=np.array([i[0] for i in I]);s=np.array([np.hypot(i[1],0 if i[2] else .15) for i in I]);w=s**-2.;return float((v*w).sum()/w.sum()),float(w.sum()**-.5)
def boot(x,ppy=365,L=91,B=3000):
    x=np.asarray(x.dropna(),float);n=len(x);k=n//L;a=np.random.default_rng(2).integers(0,n-L+1,(B,k));c,c2=np.r_[0,x.cumsum()],np.r_[0,(x*x).cumsum()];m=(c[a+L]-c[a]).sum(1)/k/L;s=(c2[a+L]-c2[a]).sum(1)/k/L;return float(x.mean()/x.std()*ppy**.5),float((m/np.sqrt(s-m*m)).std()*ppy**.5),float(36500*x.mean()),float(36500*m.std())
def show(nm,I): p=pool(I); c=chance(*p); print(f"{nm}: pooled {p[0]:.2f} ({p[1]:.2f}), chance unshrunk {st.norm.cdf(p[0]/p[1]):.2f}, shrunk {c[0]:.2f}, shrunk value {c[1]:+.2f}")
def tm():
    from d2_cash import tb
    f=pd.read_parquet(f"{R}/r153_micro/cm_funding.parquet"); f=f[f.t<pd.Timestamp("2025-07-01").timestamp()]; f["d"]=pd.to_datetime(f.t-60,unit="s").dt.normalize(); C=f[f.s!="BTCUSD_PERP"].groupby(["d","s"]).f.sum().unstack()["2022-07-01":]
    d=pd.read_parquet(f"{R}/r153_micro/deribit.parquet"); d=d[d.t<pd.Timestamp("2025-07-01").timestamp()]; d["d"]=pd.to_datetime(d.t-60,unit="s").dt.normalize(); e=d[d.s=="ETH"].groupby("d").f.sum()["2019-06-01":].to_frame("ETH")
    def run(Q,cost,cm):
        Q=Q.reindex(pd.date_range(Q.index[0],"2025-06-29")); k=(Q.rolling(7,min_periods=5).mean()*365); s=pd.DataFrame(np.nan,Q.index,Q.columns); s[k>.05]=1.;s[k<=0]=0.;w=s.ffill().fillna(0).shift(1).fillna(0)*Q.notna(); n=Q.notna().sum(axis=1).replace(0,np.nan); t=tb.reindex(Q.index).ffill(); return ((w*Q.fillna(0)).sum(axis=1)-w.diff().abs().sum(axis=1)*cost*cm)/n-t*w.sum(axis=1)/n
    o={}
    for cm in (1.,2.): x=pd.concat([run(C,.003,cm),run(e,.003,cm)],axis=1).mean(axis=1).dropna(); o[cm]=boot(x); print(f"funding rule on new places above bills, costs x{cm:.0f}: reward for risk %.2f (%.2f), %% a year %.2f (%.2f)"%o[cm],"since 2022 %.2f (%.2f), %.2f (%.2f)"%boot(x["2022":]))
    ow=json.load(open("/home/user/mint/research/resolve153/teams/micro/entries/TM-CARRY.json"))["own"]["own"]; show("TM-CARRY extra book, own 3.96(2.01) + new places",[(ow["sr"],ow["se"],True),(o[1.][0],o[1.][1],False)])
    show("TM-CARRY as money: gain/2.8 own 1.42(.97) alone",[(3.98922/2.8,2.71755/2.8,True)]); show("TM-CARRY as an exchange of MINT's own part (+.13 (.21), x2 -.63)",[(.127/2.8,.212/2.8,True)])
def rev():
    show("REV1-STATE own .32(.21) + all new markets .12(.07)",[(.324,.212,True),(.121,.074,False)]); show("REV1-STATE own + coins only, before costs",[(.324,.212,True),(1.258,.385,False)]); show("TM-BTC1M own + coins",[(.324,.212,True),(.195,.146,False)]); show("TM-BTC1M own + coins, mean of lengths 10-90 (.02)",[(.324,.212,True),(.03,.15,False)]); show("TM-BTC1M own + coins + all other classes (about -.05(.05))",[(.324,.212,True),(-.05,.05,False)])
def coins():
    A=pd.read_parquet(f"{R}/income/coins.parquet"); bad="USDC BUSD TUSD FDUSD USDP DAI EUR GBP PAX USDS SUSD AUD USTC PAXG WBTC AEUR USD1 XUSD EURI USDSB BFUSD UST WBETH BNSOL XAUT USDE BTC ETH SOL XRP DOGE ADA LTC LINK BCH AVAX DOT".split(); A=A[~A.s.isin([k+"USDT" for k in bad])&(A.date<"2025-07-01")]; P=A.drop_duplicates(["s","date"]).pivot(index="date",columns="s",values="c"); P=P.reindex(pd.date_range(P.index[0],P.index[-1])); P=P.loc[:,P.notna().sum()>=400]; r=P.pct_change(fill_method=None).clip(-.9,2); v=(r**2).ewm(alpha=.034,min_periods=30).mean()**.5; size=(.4/365**.5/v).clip(upper=1); print("coins",P.shape[1])
    def sh(H,cost=.0015): H=H.shift(1).fillna(0); x=(H*r.fillna(0)-H.diff().abs()*cost).where(r.notna()); return x
    warm=P.shift(90).notna(); hold=sh((size*warm).fillna(0)); 
    out={}
    for k in (10,20,25,30,35,40,45,60,90):
        x=sh((size*warm*(P>P.shift(k))).fillna(0)); w=np.sqrt(x.where(x!=0).notna().sum()); q=lambda a,i=slice(None):((a[i].mean()/a[i].std()*365**.5)); w=np.sqrt((warm&r.notna()).sum()); diff=lambda i:float(np.average((q(x,i)-q(hold,i)).fillna(0),weights=w)); idx=np.arange(len(P)); v0=diff(slice(None)); gr=np.random.default_rng(4); bs=[]
        for _ in range(40): a=gr.integers(0,len(P)-91,len(P)//91); j=(a[:,None]+np.arange(91)).ravel(); X,H=x.values[j],hold.values[j]; s=lambda z:np.nanmean(z,0)/np.nanstd(z,0)*365**.5; d=s(X)-s(H); m=np.isfinite(d); bs.append(np.average(d[m],weights=w.values[m]))
        # one equal-weight basket too
        xb,hb=x.mean(axis=1),hold.mean(axis=1); out[k]=(round(v0,2),round(float(np.std(bs)),2),"basket",round(boot(xb)[0]-boot(hb)[0],2)); print(k,out[k],flush=True)
if __name__=="__main__": tm(); rev(); coins()
