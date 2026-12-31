"""R-I2. usage: pairs.py seen|F1|F2"""
import sys,numpy as np,pandas as pd; M=sys.argv[1]; U='/tmp/bk/um/'; rng=np.random.default_rng(0); D=pd.Timedelta(days=1)
d,d1,dv,tb=[pd.read_pickle(U+f'{n}.pkl').astype(float) for n in('d','d1','dv','tb')]; d1.index=d1.index-pd.Timedelta(hours=1); d1=d1.reindex(d.index)
dv=dv.reindex(d.index); tb=tb.reindex(d.index)
F=pd.read_parquet('/tmp/refraw/e8/raw/mind/funding.parquet'); F['t']=pd.to_datetime(F.t,unit='s'); F=F[(F.t<'2025-07-01')&F.s.isin(d.columns)]; F['day']=F.t.dt.ceil('D'); fd=F.groupby(['day','s']).f.sum().unstack().reindex(index=d.index,columns=d.columns)
sd=np.log(d).diff().rolling(30,min_periods=20).std(); liq=dv.rolling(60,min_periods=60).median()>10e6
taker=2*tb.rolling(5).sum()/dv.rolling(5).sum()-1; fex=-(fd.rolling(3,min_periods=1).mean()-fd.rolling(60,min_periods=15).mean())
# funding paid in the 23 hours after 01:00 of day t up to 00:00 next day = fd at t+1 (the 00:00 payment included)
R=(d1.shift(-1)/d1-1); lastok=d1.notna()[::-1].cummax()[::-1]; R=R.where(lastok.shift(-1).fillna(False).astype(bool)).clip(-.95,5); FN=fd.shift(-1).fillna(0)
def events(side,a,b):
    if side>0: e=d>d.shift(1).rolling(20,min_periods=20).max()
    else: e=d<d.shift(1).rolling(20,min_periods=20).min()
    e=e&~(e.shift(1).rolling(10,min_periods=1).max().fillna(0)>0)&liq; e=e.drop(columns=['BTCUSDT','ETHUSDT']); E=e.stack(); E=E[E].reset_index().iloc[:,:2]; E.columns=['t','s']; g=lambda x:[x.at[t,s] for t,s in zip(E.t,E.s)]
    E['taker']=g(taker); E['fund']=g(fex); E['v']=g(sd); E=E.dropna().sort_values(['t','s']).reset_index(drop=True); 
    for c in('taker','fund'):
        o=[]; T=E.t.values; v=E[c].values
        for i in range(len(E)): j=np.searchsorted(T,T[i]); k=max(0,j-60); o.append((v[k:j]<v[i]).mean() if j-k>=20 else np.nan)
        E['r_'+c]=o
    f=[]
    for t,s,v in zip(E.t,E.s,E.v):
        q=d1[s].loc[t:t+20*D].dropna(); f.append(np.log(q.iloc[-1]/q.iloc[0])/v/20**.5 if len(q)>1 and q.index[0]==t else np.nan)
    E['f']=np.clip(f,-5,5); E.loc[E.t+20*D>pd.Timestamp('2025-06-30'),'f']=np.nan; E['score']=E.r_taker+E.r_fund; return E[(E.t>=a)&(E.t<b)].reset_index(drop=True)
def link(E,a):
    x=E[[a,'f','t']].dropna(); m=x.t.dt.to_period('M'); x=x[m.groupby(m).transform('size')>=5]; m=x.t.dt.to_period('M'); p=(x[a].groupby(m).rank(pct=True)-.5).values; q=(x.f.groupby(m).rank(pct=True)-.5).values; g=list(m.reset_index(drop=True).groupby(m.values).indices.values()); c=lambda i:np.corrcoef(p[i],q[i])[0,1]; B=[c(np.concatenate([g[k] for k in rng.integers(0,len(g),len(g))])) for _ in range(1000)]; return f'{c(np.arange(len(p))):+.3f} ({np.std(B):.3f})'
def port(E,a,b,score='score',cut=1.,cost=.001,hold=20,delay=0,flip=None):
    S=E[score].values if flip is None else flip; W=pd.DataFrame(0.,index=d.index,columns=d.columns)
    A=np.zeros(W.shape); ix=d.index.get_indexer(E.t); cx=W.columns.get_indexer(E.s)
    for i,c,s,v in zip(ix,cx,S,E.v):
        if s==s: A[i+delay:i+delay+hold,c]=(1 if s>cut else -1)/v
    A=np.where(R.notna().values,A,0.); L=np.where(A>0,A,0.); Q=np.where(A<0,-A,0.); ok=((L>0).sum(1)>=3)&((Q>0).sum(1)>=3); w=np.where(ok[:,None],.5*L/np.maximum(L.sum(1),1e-12)[:,None]-.5*Q/np.maximum(Q.sum(1),1e-12)[:,None],0.)
    t=np.abs(np.diff(w,axis=0,prepend=0*w[:1])).sum(1); g=(w*R.fillna(0).values).sum(1); f=-(w*FN.values).sum(1); o=pd.DataFrame(dict(net=g+f-cost*t,price=g,fund=f,cost=-cost*t,on=ok),index=d.index); return o[(o.index>=a)&(o.index<b)]
def show(n,o):
    x=o.net; m=x.groupby(x.index.to_period('M')).sum(); e=np.cumsum(x); yr=365*x.mean()*100; se=100*12*m.std()/len(m)**.5
    print(f'{n:26s} net {yr:+6.1f} ({se:.1f}) a year, price {36500*o.price.mean():+.1f} funding {36500*o.fund.mean():+.1f} cost {36500*o.cost.mean():+.1f}, swing {100*x.std()*365**.5:.0f}, worst fall {100*(e.cummax()-e).max():.0f}, worst month {100*m.min():.0f}, months won {100*(m>0).mean():.0f}%, days on {100*o.on.mean():.0f}%',{str(k):round(100*v) for k,v in x.groupby(x.index.year).sum().items()})
if __name__=='__main__':
    side,a,b=dict(seen=(1,'2021-12-12','2025-07-01'),F1=(1,'2020-06-01','2021-12-12'),F2=(-1,'2021-12-12','2025-07-01'))[M]; E=events(side,a,b); print(M,len(E),'events',E.s.nunique(),'coins'); print('link inside month: score',link(E,'score'),'taker',link(E,'r_taker'),'low funding',link(E,'r_fund'))
    show('PAIRS',port(E,a,b)); show('taker only',port(E,a,b,'r_taker',.5)); show('funding only',port(E,a,b,'r_fund',.5)); show('double cost',port(E,a,b,cost=.002)); show('one day later',port(E,a,b,delay=1)); show('hold 10',port(E,a,b,hold=10)); show('hold 40',port(E,a,b,hold=40))
    if M=='seen': z=[36500*port(E,a,b,flip=rng.permutation(E.score.values)).net.mean() for _ in range(30)]; print('shuffled scores: mean %.1f swing %.1f best %.1f'%(np.mean(z),np.std(z),max(z)))
    port(E,a,b).to_csv(f'pairs_{M}.csv')
