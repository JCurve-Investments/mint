"""Reviewer's own coin-breakout ranking from hourly bars. t = bar close, UTC."""
import numpy as np,pandas as pd,hashlib,sys; rng=np.random.default_rng(11); D=pd.Timedelta(days=1); END=pd.Timestamp('2025-07-01')
X=pd.read_parquet('/tmp/bk/um/h.parquet'); X['s']=X.s.astype(str); print('last bar in file',X.t.max(),'coins',X.s.nunique()); X=X[X.t<END]
h=X.t.dt.hour; X['day']=X.t.dt.ceil('D'); g=X.groupby(['day','s']); A=pd.DataFrame(dict(v=g.v.sum(),tb=g.tb.sum(),n=g.v.size())); V=A.v.where(A.n>=20).unstack(); T=A.tb.where(A.n>=20).unstack()
C0=X[h==0].pivot(index='t',columns='s',values='c'); C1=X[h==1].pivot(index='t',columns='s',values='c'); C1.index=C1.index-pd.Timedelta('1h'); ix=pd.date_range('2020-01-02','2025-06-30'); co=C0.columns; V,T,C0,C1=[z.reindex(index=ix,columns=co) for z in(V,T,C0,C1)]
F=pd.read_parquet('/tmp/refraw/e8/raw/mind/funding.parquet'); F['t']=pd.to_datetime(F.t,unit='s'); F=F[F.t<END]; ms=F.t.dt.strftime('%M:%S').value_counts(normalize=True).head(2); print('funding stamps',ms.to_dict()); F['day']=(F.t-pd.Timedelta('5min')).dt.ceil('D')  # a payment at 00:00:xx belongs to the day just ended
F['n']=1; q=F.groupby(['day','s']).f.sum().unstack().reindex(index=ix,columns=co)
lr=np.log(C0).diff(); sd=lr.rolling(30,min_periods=20).std(); size=V.rolling(60,min_periods=60).median(); tk=T.rolling(5).sum()/V.rolling(5).sum(); fu=-(q.rolling(3,min_periods=1).mean()-q.rolling(60,min_periods=15).mean()); past=np.log(C0/C0.shift(60)); r5=np.log(C0/C0.shift(5)); r20=np.log(C0/C0.shift(20))
last=C1.apply(lambda c:c.last_valid_index()); mk=lr.where(size>1e7).median(axis=1).cumsum()
def ev(side,entry=0,hold=20):
    e=(C0>C0.shift(1).rolling(20,min_periods=20).max()) if side>0 else (C0<C0.shift(1).rolling(20,min_periods=20).min()); e=e&~(e.shift(1,fill_value=False).rolling(10,min_periods=1).max()>0)&(size>1e7); R=[]
    ff=C1.ffill(); fun=(-q).fillna(0).cumsum()
    for t,s in zip(*[np.array(z) for z in(lambda i:(ix[i[0]],co[i[1]]))(np.where(e.values))]):
        if s in('BTCUSDT','ETHUSDT') : continue
        a=t+entry*D; b=a+hold*D
        if b>pd.Timestamp('2025-06-29') or a not in C1.index or not C1.at[a,s]>0: continue
        r=np.log(ff.at[b,s]/C1.at[a,s]); R.append(dict(t=t,s=s,raw=r,rel=r-(mk[b]-mk[a]),f=np.clip(r/sd.at[t,s]/hold**.5,-5,5),simple=np.exp(r)-1,simpfund=np.exp(r)-1+fun.at[b,s]-fun.at[a,s],taker=tk.at[t,s],low=fu.at[t,s],sd=sd.at[t,s],size=size.at[t,s],past=past.at[t,s],r5=r5.at[t,s],r20=r20.at[t,s],dead=last[s]<b))
    E=pd.DataFrame(R).dropna(subset=['taker','low','f']).sort_values(['t','s']).reset_index(drop=True); tt=E.t.values
    for c in('taker','low'):
        v=E[c].values; o=np.full(len(E),np.nan)
        for i in range(len(E)): j=np.searchsorted(tt,tt[i]); k=max(0,j-60); o[i]=(v[k:j]<v[i]).mean() if j-k>=20 else np.nan
        E['p_'+c]=o
    E['score']=E.p_taker+E.p_low; E['srel']=E.rel/E.sd; E['half']=[int(hashlib.md5(s.encode()).hexdigest(),16)%2 for s in E.s]; E['mo']=E.t.dt.to_period('M'); return E
def link(E,a,y='f',ctl=(),B=600,mn=5,by='mo',boot='mo'):
    x=E.dropna(subset=[a,y,*ctl]); x=x[x.groupby(by)[a].transform('size')>=mn]
    rk=lambda c:(x.groupby(by)[c].rank(pct=True)-x.groupby(by)[c].rank(pct=True).groupby(x[by]).transform('mean')).values
    p,q=rk(a),rk(y)
    if ctl: K=np.c_[tuple(rk(c) for c in ctl)]; p=p-K@np.linalg.lstsq(K,p,rcond=None)[0]; q=q-K@np.linalg.lstsq(K,q,rcond=None)[0]
    G=pd.DataFrame(dict(xy=p*q,xx=p*p,yy=q*q,g=x[boot].values)).groupby('g').sum().values; c=lambda M:M[...,0]/np.sqrt(M[...,1]*M[...,2]); b=c(G[rng.integers(0,len(G),(B,len(G)))].sum(1)); return f'{c(G.sum(0)):+.3f} ({b.std():.3f}, n {len(p)})'
if __name__=='__main__':
    S={n:ev(k) for n,k in(('highs',1),('lows',-1))}
    for n,E0 in S.items():
        E=E0[E0.t>='2021-12-12']; print('\n==',n,len(E),'events',E.s.nunique(),'coins, died during hold',E.dead.sum())
        for a in('score','taker','low'): print(a,'main',link(E,a),'| own-price control: 60-day past',link(E,a,ctl=('past',)),'| all controls',link(E,a,ctl=('past','sd','size','r5','r20')),'| over the market',link(E,a,'srel'),'| simple with funding',link(E,a,'simpfund'))
        E=E.assign(wk=E.t.dt.to_period('W')); print('ranked inside the week',link(E,'score',by='wk'),'relative+all controls',link(E,'score','srel',ctl=('past','sd','size','r5','r20')),'| errors by coin',link(E,'score',boot='s'),'| by quarter',link(E.assign(qu=E.t.dt.to_period('Q')),'score',boot='qu'))
        for k in(0,1): print(' coins half',k,link(E[E.half==k],'score'),'controls',link(E[E.half==k],'score',ctl=('past','sd','size','r5','r20')),end=' ')
        print(); print(' years',{y:link(E[E.t.dt.year==y],'score') for y in range(2022,2026)}); w=E.groupby('t').s.transform('size'); print(' big coins',link(E[E['size']>5e7],'score'),'small',link(E[E['size']<=5e7],'score'),'survivors to June 2025 only',link(E[[last[s]>=pd.Timestamp('2025-06-29') for s in E.s]],'score'),'without dying in hold',link(E[~E.dead],'score'))
        z=E.dropna(subset=['score']); hi=z.score>1; dm=lambda c:z[hi].groupby('mo')[c].mean()-z[~hi].groupby('mo')[c].mean(); d=dm('simpfund').dropna(); d2=dm('rel').dropna(); print(' better less worse half, simple 20 days with funding %.2f%% (%.2f); median-free log over market %.2f%% (%.2f)'%(100*d.mean(),100*d.std()/len(d)**.5,100*d2.mean(),100*d2.std()/len(d2)**.5),'share of pairs in right order %.3f'%(.5+np.arcsin(float(link(E,'score').split()[0]))/np.pi))
        o=E0[E0.t<'2021-12-12']; print(' before 12 Dec 2021',link(o,'score'))
        l=ev(1 if n=='highs' else -1,entry=1); print(' entry a day later',link(l[l.t>='2021-12-12'],'score')); l=ev(1 if n=='highs' else -1,hold=5); print(' 5 days',link(l[l.t>='2021-12-12'],'score'))
    # information about the market or Bitcoin: average score in the month's events against Bitcoin's next 20 days
    E=pd.concat(S.values()); E=E[E.t>='2021-12-12']; d=E.groupby('t').score.mean().reindex(ix).rolling(10,min_periods=1).mean(); b=np.log(C1.BTCUSDT); f=(b.shift(-20)-b); o=(d.notna()&f.notna())[ix>='2021-12-12']; o=o[o].index; print('\nmean score, 10 days, with Bitcoin next 20 days %.3f; blocks of 20 days %d, so error about %.2f'%(d[o].corr(f[o],method='spearman'),len(o)//20,(len(o)/20)**-.5))
    # does ranking exist without a breakout: all liquid coins, weekly
    out=[]
    for t in ix[(ix>='2021-12-12')&(ix<='2025-06-08')&(ix.dayofweek==0)]:
        z=pd.DataFrame(dict(a=tk.loc[t].rank(pct=True)+fu.loc[t].rank(pct=True),y=np.log(C1.ffill().loc[t+20*D]/C1.loc[t]),p=past.loc[t],r=r20.loc[t],v=sd.loc[t]))[size.loc[t]>1e7].dropna(); K=np.c_[np.ones(len(z)),z[['p','r','v']].rank().values]; u=z.a.rank().values; w=z.y.rank().values; out.append((t,np.corrcoef(u,w)[0,1],np.corrcoef(u-K@np.linalg.lstsq(K,u,rcond=None)[0],w-K@np.linalg.lstsq(K,w,rcond=None)[0])[0,1]))
    o=pd.DataFrame(out,columns='t a b'.split()).set_index('t'); m=o.groupby(o.index.to_period('M')).mean(); print('ALL liquid coins, any week: link %.3f (%.3f), with controls %.3f (%.3f)'%(m.a.mean(),m.a.std()/len(m)**.5,m.b.mean(),m.b.std()/len(m)**.5))
