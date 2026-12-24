from mine import *
for nm,x in(("dd dating",pd.read_parquet("mint_GCF_1.parquet").r),("gold true day",pd.read_parquet("mint_GCF_0.parquet").r)):
    c=cash(x.index).values; v=x.values
    for L in(91,365):
        j=bidx(len(v),2000,L,seed=3); print(nm,"block",L)
        for k in(.3,.5,.6,.8,.858,1.):
            Y=resize(v,c,k)[j]; f=mdd(Y); g=cagr(Y); print("  size",k,"cagr %.1f past %.1f typical %.1f 1in20 %.1f"%(100*cagr(resize(v,c,k)),100*mdd(resize(v,c,k)),100*np.median(f),100*np.quantile(f,.95)),"25% and <10/7.5/5",[round(float(((f<a)&(g>=.25)).mean()),3) for a in(.1,.075,.05)],"under",[round(float((f<a).mean()),3) for a in(.1,.075,.05)])
# doubt about skill: Sharpe cut by a third (selection), sized to 25% as if believed
x=pd.read_parquet("mint_GCF_1.parquet").r; c=cash(x.index).values; v=x.values; j=bidx(len(v),2000,91,3); ex=(v-c)
for sh in(1.737,1.5,1.2,1.0):
    y=ex-ex.mean()+sh*ex.std()/365**.5; k=.858; Y=(c+k*y)[j]; f=mdd(Y); print("true Sharpe over cash",sh,"at size .858: return %.1f typical fall %.1f 1in20 %.1f"%(100*cagr(c+k*y),100*np.median(f),100*np.quantile(f,.95)),"P(25 & <10)",((f<.1)&(cagr(Y)>=.25)).mean())
# theory: normal days
g=np.random.default_rng(1); Z=g.standard_normal((1500,3650)); rf=c.mean()*365; print("rf",rf)
def need(target,draw):
    def fallat(S):
        def growth(vol): return np.exp(rf+S*vol-vol*vol/2)-1
        if growth(S)<.25: return 1.
        vv=np.linspace(.005,S,4000); vol=vv[np.argmax(growth(vv)>=.25)]; return np.median(mdd(draw(S,vol)))
    lo,hi=1.,4.
    for _ in range(12): m=(lo+hi)/2; lo,hi=(m,hi) if fallat(m)>target else (lo,m)
    return hi
nd=lambda S,vol: rf/365+S*vol/365+Z*vol/365**.5
z=(ex-ex.mean())/ex.std(); jb=bidx(len(z),1000,91,9); bd=lambda S,vol: rf/365+S*vol/365+z[jb]*vol/365**.5
for t in(.1,.075,.05): a,b_=need(t,nd),need(t,bd); print("fall",t,"Sharpe normal %.2f blocks %.2f"%(a,b_),"streams of .3/.5 needed: from 1.74",[round((b_**2-1.737**2)/q**2,1) for q in(.3,.5)],"from 1.51",[round((b_**2-1.51**2)/q**2,1) for q in(.3,.5)],"normal days from 1.74",[round((a**2-1.737**2)/q**2,1) for q in(.3,.5)])
# trend funds
T=tb().reindex(pd.date_range("2005-01-01",END)).ffill().shift(1)/365; F={}
for n in "RYMFX AQMIX ASFYX ABYIX WTMF DBMF PQTAX".split(): d=pd.read_csv(f"{R}dd_portfolio/{n}.csv"); s=pd.Series(d.adj.values.astype(float),pd.to_datetime(d.t,unit="s").dt.normalize()); s=s[~s.index.duplicated()]; s=s[s.index<END]; r=s.pct_change(); gap=pd.Series(s.index,s.index).diff().dt.days; F[n]=r-T.reindex(r.index)*gap
F=pd.DataFrame(F); av=F.mean(axis=1); a=lambda s:(round(s.mean()/s.std()*252**.5,2),round(100*s.std()*252**.5,1))
print("real funds, over T-bills, 2015-10 on",{k:a(F[k]["2015-10":].dropna()) for k in F},"average",a(av["2015-10":].dropna()))
import sys; sys.path.insert(0,"/home/user/mint/research/dd/teams/portfolio"); import cands as pc
base=pd.read_parquet(R+"dd/versions.parquet").MINT; cc=cash(base.index).values
bk={"their book":pc.book()[0],"their book, no cost":pc.book(cm=0.)[0],"1 speed 12m":pc.book(speeds=(252,))[0]}
for n,s in bk.items(): s=s["2015-10":"2025-06-30"]; e=s[s!=0]; w=av.reindex(s.index).fillna(0); print(n,"Sharpe",round(s.mean()/s.std()*365**.5,2),"weekly link with real funds",round(s.resample("W").sum().corr(w.resample("W").sum()),2))
def add(s,t):
    s=s.reindex(base.index).fillna(0); v=np.maximum(s.rolling(180,min_periods=60).std(),s.expanding(60).std()).shift(2); return base+(s*(t/365**.5/v).fillna(0).clip(upper=3))
for t in(.03,.06,.1): print("real funds average added at vol",t,st(add(av.fillna(0),t)),gain(add(av.fillna(0),t),base,B=500)); print("   their book",gain(add(bk["their book"],t),base,B=500))
# what a better trend book would do: same days, mean lifted to a Sharpe
s0=av.reindex(base.index).fillna(0)
for sh in(.3,.5,.7):
    y=s0-s0.mean()+sh*s0.std()/365**.5
    print("trend funds IF Sharpe were",sh,{t:(gain(add(y,t),base,B=400)["gain"],gain(add(y,t),base,B=400)["p"]) for t in(.03,.06,.1)})
# puts: own zero-cost check with flat smile at the traded at-the-money volatility
iv=pd.read_csv(R+"btc_atm_iv_1d.csv"); print(iv.columns.tolist(),iv.iloc[[0,-1]].values.tolist())
