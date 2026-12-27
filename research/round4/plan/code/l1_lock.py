"""Task 2: the lock-out. Bitcoin (four books, whole account), unused coins (U1), old coins before Binance (U2), old Binance coins as a power check."""
from sim import *; from f1_fetch import U1,U2
MODE=dict(R0=0,FIRST=1,SCALE=2,STORM=3,EVENT=4); FR=.03/365
VAR={k:dict(mode=m) for k,m in MODE.items()}|{'QUARTER BAND':dict(mode=5),'STORM 75%':dict(mode=3,storm=.75),'STORM 150%':dict(mode=3,storm=1.5),'NO BRAKE + FIRST':dict(mode=1,bk=9.)}
def clean_(s): s=s.dropna(); s=s[s>0].asfreq('D').ffill(limit=5).dropna(); r=s.pct_change().clip(-.95,2).fillna(0); return s.index,np.r_[1.,np.cumprod(1+r.values[1:])]
def one(p,ma,mult=1.,mode=0,band=.2,cap=.85,bk=.15,cutf=.5,bandrel=.25,storm=1.,band_scale=1.):
    v=evol(p); s=np.zeros(len(p)); s[30:]=p[30:]>p[:-30]; m=pd.Series(p).rolling(200).mean().values; lo=np.where(m==m,p<m,False); H,W,B=book(p,s,v,lo,.4,365.,ma,mode,band,cap,bk,cutf,bandrel,storm,0.)
    r=np.r_[p[1:]/p[:-1]-1,0]; x=H*r-H*FR-np.abs(np.diff(H,prepend=0))*.0015*mult; sp=np.cumsum(np.diff(s,prepend=0)>0)*s; k=sp>0; g=pd.Series(H)[k].groupby(sp[k]); ln=g.size(); miss=(g.max()==0)&(ln>=5); on=s>0
    return dict(x=x,H=H,lock=((H==0)&(W>0)).sum()/max(on.sum(),1),miss=miss.sum()/max((ln>=5).sum(),1),trades=(np.abs(np.diff(H,prepend=0))>0).sum()/len(p)*365,B=B,v=v,s=s,r=r)
def block(c,L=91,B=2000,seed=3):
    """c: calendar array of daily contributions whose sum is the statistic; error from blocks"""
    n=len(c); rng=np.random.default_rng(seed); d=c-c.mean(); cs=np.r_[0,np.cumsum(np.r_[d,d[:L]])]; a=rng.integers(0,n,(B,-(-n//L))); return (cs[a+L]-cs[a]).sum(1).std()
def panel(M,ma,warm=210,mult=1.):
    cal=pd.date_range(min(i[0] for i,_ in M.values()),max(i[-1] for i,_ in M.values())); R={}; base={}
    for v,kw in VAR.items():
        cn=np.zeros(len(cal)); G=[]; F=[]; Lk=[]; Ms=[]; Tr=[]; Sh=[]; dF=[]
        for k,(ix,p) in M.items():
            o=one(p,ma,mult,**kw); x=o['x'][warm:]; sd=x.std()
            if v=='R0': base[k]=x
            y=base[k]
            if min(sd,y.std())<1e-6: continue
            z=x/sd-y/y.std(); i0=(ix[warm]-cal[0]).days; cn[i0:i0+len(z)]+=z/len(z); G.append(z.mean()*365**.5); f=lambda q:fall(q/q.std()*.10/365**.5); F.append(f(x)); dF.append(f(x)-f(y)); Lk.append(o['lock']); Ms.append(o['miss']); Tr.append(o['trades']); Sh.append(x.mean()/sd*365**.5)
        K=len(G); e=block(cn)/K*365**.5; g=np.mean(G); R[v]=dict(gain=g,se=e,p_worse_or_equal=float(.5*(1+__import__('math').erf(-g/e/2**.5))) if e>0 else 1.,better=100*np.mean(np.array(G)>0),sharpe=np.mean(Sh),fall_equal_swing=np.mean(F),fall_change=np.mean(dF),fall_change_se=np.std(dF)/K**.5,locked=100*np.mean(Lk),trends_missed=100*np.mean(Ms),trades=np.mean(Tr),n=K)
    return pd.DataFrame(R).T
def clue(M,ma=False):
    """reward per unit of risk while the trend is up: brake on and volatility 100% or more, brake on and calmer, brake off"""
    cal=pd.date_range(min(i[0] for i,_ in M.values()),max(i[-1] for i,_ in M.values())); n=len(cal); N={s:np.zeros(n) for s in('storm','brake','free','free, vol 100%+')}; D_={s:np.zeros(n) for s in N}
    for k,(ix,p) in M.items():
        o=one(p,ma,mode=1); i0=(ix[0]-cal[0]).days; z=(o['r']-FR)/np.maximum(o['v'],1e-6); z=np.clip(np.nan_to_num(z),-6,6); on=(o['s']>0)&(np.arange(len(p))>=60); b=o['B']>0; h=o['v']*365**.5>=1
        for s,q in(('storm',on&b&h),('brake',on&b&~h),('free',on&~b&~h),('free, vol 100%+',on&~b&h)): N[s][i0:i0+len(p)]+=z*q; D_[s][i0:i0+len(p)]+=q
    rng=np.random.default_rng(1); a=(rng.integers(0,n,(2000,n//91+1))[...,None]+np.arange(91))%n; a=a.reshape(2000,-1); O={}
    for s in N: m=N[s].sum()/D_[s].sum(); e=(N[s][a].sum(1)/np.maximum(D_[s][a].sum(1),1)).std(); O[s]=(m*365**.5,e*365**.5,D_[s].sum())
    d=N['storm'][a].sum(1)/np.maximum(D_['storm'][a].sum(1),1)-(N['free'][a].sum(1)+N['brake'][a].sum(1))/(D_['free'][a].sum(1)+D_['brake'][a].sum(1)); O['storm minus calm']=((N['storm'].sum()/D_['storm'].sum()-(N['free'].sum()+N['brake'].sum())/(D_['free'].sum()+D_['brake'].sum()))*365**.5,d.std()*365**.5,0); return pd.DataFrame(O,index=['Sharpe a year','error','days']).T
def markets():
    C=pd.read_parquet('/tmp/e8/raw/r4_plan/cm.parquet'); assert C.d.max()<END; W=C.pivot(index='d',columns='s',values='p'); r=W.pct_change(fill_method=None); u1={}; drop=[]
    for a in U1:
        if a not in W: continue
        s=W[a].dropna(); q=r[a].dropna(); 
        if q.std()*365**.5<.2 or max(q.corr(r.btc),q.corr(r.eth),q.corr(r[a]*0+pd.read_parquet(RAW+'trend/coins_daily.parquet').SOL.pct_change(fill_method=None).reindex(r.index)))>.97: drop.append(a); continue
        if len(s)>=1000: u1[a]=clean_(s)
    u2={a:clean_(W[a][:'2017-07-31']) for a in U2 if a in W and a!='maid' and W[a][:'2017-07-31'].notna().sum()>=700}
    B=pd.read_parquet(RAW+'income/coins.parquet',columns=['s','date','c','qv']); B.date=pd.to_datetime(B.date); B=B[B.date<END]; old={}
    for s,g in B.groupby('s'):
        if len(g)>=600 and s!='BTCUSDT' and g.qv.iloc[:90].median()>=1e6: 
            q=pd.Series(g.c.values,g.date.values).pct_change()
            if q.std()*365**.5>.2: old[s]=clean_(pd.Series(g.c.values.astype(float),pd.DatetimeIndex(g.date.values)))
    return u1,u2,old,drop,W
if __name__=='__main__':
    pd.set_option('display.width',250); u1,u2,old,drop,W=markets(); print(len(u1),'unused coins;',len(u2),'old coins before August 2017:',list(u2),';',len(old),'used Binance coins; dropped',drop); A_={}
    for nm,M in(('unused coins',u1),('coins 2013-17',u2),('used Binance coins',old)):
        for ma in(False,True): t=panel(M,ma); A_[nm,'200-day' if ma else 'MINT']=t; print('\n',nm,'MINT + 200-day' if ma else 'MINT','\n',t.round(3).to_string())
        c=clue(M); print(c.round(2).to_string()); c.to_csv(OUT+f'lock_clue_{nm.replace(" ","_")}.csv')
    for ma in(False,True): t=panel(u1,ma,mult=2.); A_['unused coins, double cost','200-day' if ma else 'MINT']=t; print('double cost',ma,'\n',t[['gain','se']].round(3).T.to_string())
    pd.concat(A_).round(4).to_csv(OUT+'lock_coins.csv')
