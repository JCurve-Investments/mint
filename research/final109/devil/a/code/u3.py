"""U3-LEARN: does learning matter where the book earns (Bitcoin and coins)? What is the bet, and does MINT hold it already? Uses the team's panels and frozen models, own comparisons."""
import sys;sys.path.insert(0,"/home/user/mint/research/final109/teams/learn/code");sys.dont_write_bytecode=True
src=open("/home/user/mint/research/final109/teams/learn/code/early.py").read();exec(src[:src.index("# exploratory: old window")])
cp=dict(panel("coin"));L=np.log(daily("coin")["P"]).ffill(limit=5);cp["on"]=(L>L.shift(30)).astype(float).reindex(WED,method="ffill",tolerance=5*D).values
MKT=dict(bitcoin=(bt,"2012-01-04","2025-06-25",1),coins=(cp,"2018-01-03","2025-06-25",3),early_coins=(ec,"2013-01-02","2017-08-02",1),gold=(go,"2003-01-01","2025-06-25",1))
def series(Zf,cm=1.):
    o={}
    for n,(p,a,z,k) in MKT.items():
        Z=Zf(p);x=wbook(p,Z,cm);x=np.where(np.isfinite(Z).sum(1)>=k,x,np.nan);x[:T0(a)]=np.nan;x[T0(z):]=np.nan;o[n]=x
    j=np.nanmean(np.stack([o[n]/np.nanstd(o[n]) for n in("bitcoin","coins","early_coins")],1),1);o["Bitcoin-like, one book"]=j;return o
ix=lambda c:CL.index(c)
def simple(cl):
    def f(p):
        X=XQ(p);q=np.where(p["live"]&(p["on"]>0),sum(s*np.nan_to_num(X[...,ix(c)]) for c,s in cl),np.nan);z=gapz(q);st_=np.maximum.accumulate(np.isfinite(z),0);return np.where(p["live"]&st_,np.nan_to_num(z),np.nan)
    return f
S=dict(learned=series(u3),frozen=series(lambda p:u3(p,True)),year_trend=series(simple([("m12",1.)])),rate=series(simple([("rate3m",-1.)])),year_trend_rate_dollar=series(simple([("m12",1.),("rate3m",-1.),("dollar",-1.)])))
sr_=lambda x:(lambda q:f"{q['sr']:+.2f} ({q['se']:.2f})")(alone(x))
for k,o in S.items():print(f"{k:24s}",{n:sr_(x) for n,x in o.items()})
def pair(a,b_,L=13,B=3000):
    k=np.isfinite(a)&np.isfinite(b_);a,b_=a[k]/a[k].std(),b_[k]/b_[k].std();n=len(a);g=np.random.default_rng(4);s=lambda i:(a[i].mean()/a[i].std()-b_[i].mean()/b_[i].std())*52**.5;bs=[s((g.integers(0,n-L,n//L)[:,None]+np.arange(L)).ravel()) for _ in range(B)];return dict(diff=round(float(s(np.arange(n))),2),se=round(float(np.std(bs)),2),link=round(float(np.corrcoef(a,b_)[0,1]),2),weeks=n)
for n in S["learned"]:print("learned minus frozen",n,pair(S["learned"][n],S["frozen"][n]),"| minus year trend+rate+dollar",pair(S["learned"][n],S["year_trend_rate_dollar"][n]))
M_=b.mint();wm=lambda s:(1+s).cumprod().reindex(WED,method="ffill").pct_change().shift(-1).values  # week from Wednesday on
mb=wm(M_.best);h=(M_.h_btc*1.).reindex(WED,method="ffill").values;x=S["learned"]["bitcoin"];Z=u3(bt)[:,0]
k=np.isfinite(x)&np.isfinite(mb);print("book's link with MINT, same week",round(np.corrcoef(x[k],mb[k])[0,1],3),"weeks",k.sum());k=np.isfinite(Z)&np.isfinite(h);print("link of the book's position with MINT's Bitcoin holding",round(np.corrcoef(np.nan_to_num(Z[k]),h[k])[0,1],3))
q=np.isfinite(Z)&np.isfinite(h);print("MINT holding when book short, flat, long",[round(float(h[q&m].mean()),2) for m in(Z<0,Z==0,Z>0)],"share of weeks",[round(float((q&m).sum()/q.sum()),2) for m in(Z<0,Z==0,Z>0)])
u=pd.read_parquet("/tmp/e8/raw/r153/U3-LEARN.parquet").r;m=M_.best.reindex(u.index);d=u-m;be=np.cov(d,m)[0,1]/m.var();B_=b.rets().btc.reindex(u.index).fillna(0);G_=b.rets().gold.reindex(u.index).fillna(0);y12=(np.log(b.rets().btc.add(1).cumprod()).diff(365).shift(1)>0).reindex(u.index)*B_
A=np.c_[np.ones(len(u)),m,B_,G_,y12*(B_*0+1)];c=np.linalg.lstsq(A,d.values,rcond=None)[0];e=d-A[:,1:]@c[1:];n=len(e)//91;w=e.values[:n*91].reshape(n,91).mean(1);print("added part a year %",round(36500*d.mean(),2),"link with MINT",round(np.corrcoef(d,m)[0,1],2),"left after MINT, Bitcoin, gold, one-year trend",round(36500*c[0],2),"error",round(36500*w.std(ddof=1)/n**.5,2))
def beside(z,late=0):
    """The rule on Bitcoin as a daily book beside MINT."""
    s=pd.Series(np.nan_to_num(z),WED).reindex(pd.date_range(WED[0],"2025-06-29"),method="ffill",limit=8).fillna(0).clip(-2.5,2.5);r=b.rets().btc;v=(r**2).ewm(halflife=20,min_periods=20).mean()**.5;hh=(s.reindex(r.index)*.10/365**.5/v.shift(0)).clip(-1.5,1.5).shift(1+late).fillna(0);t=hh.diff().abs().fillna(0);j=res_.judge(hh*r,hh*r-t*.001,hh*r-t*.002);return {q:round(j[q],2) for q in("eq_pp","se","x2cost_pp")}
import res as res_
for nm,f in dict(learned=u3,frozen=lambda p:u3(p,True),year_trend=simple([("m12",1.)]),rate=simple([("rate3m",-1.)]),three=simple([("m12",1.),("rate3m",-1.),("dollar",-1.)])).items():print("beside MINT, Bitcoin only",nm,beside(f(bt)[:,0]))
