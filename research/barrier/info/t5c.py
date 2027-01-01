"""T5 checks and worth in E1 (fixed in PLAN before running)."""
import sys; sys.argv=['x','dev']; exec(open('t5.py').read().split("if __name__=='__main__'")[0]); import itertools
h=pd.concat([pd.read_csv('/tmp/ext/'+f,parse_dates=['open_time']).set_index('open_time') for f in('coinbase_btcusd_1h.csv','binance_btcusdt_1h.csv')]); h=h[~h.index.duplicated()].sort_index(); q=h.open[h.index.hour==0]; q.index=q.index.normalize()-pd.Timedelta(days=1); q=q[~q.index.duplicated()]; cb=q.reindex(p.index).ffill(limit=3)
G={k:f0 for k,f0 in {}.items()}
def raw(s,win=7,yr=365): w=np.log(s.rolling(win).sum()/sp); return ((w-w.rolling(yr).mean())/w.rolling(yr).std()).clip(-3,3)
S=rd('spent_value_ge365d_btc').value; per={'2013-18':slice('2013','2018'),'2019-25':slice('2019',None),'2013-25':slice('2013',None)}
def L(w,lag=1,k=5,ctl=(),per_=slice('2013',None),Yx=None): 
    g=lambda s:pd.Series(np.asarray(s).ravel(),p.index)[per_].values[:,None]; return plink(g(w.reindex(p.index).shift(lag)),g(Y[k] if Yx is None else Yx),[g(x) for x in ctl],lo=60)
def sh(n,v): print(f'{n:52s} {v[0]:+.3f} ({v[1]:.3f})')
pm=lambda k:(c-c.shift(k)); B0=[pm(30),young]
print('## checks, link with next 5 days net of 30-day move and young coins')
for n,z in per.items():
    sh(n+' as planned',L(raw(S),1,5,B0,z)); sh(n+' same, known at once (no day of waiting)',L(raw(S),0,5,B0,z)); sh(n+' two more days late',L(raw(S),3,5,B0,z)); sh(n+' a week late',L(raw(S),8,5,B0,z))
rc=np.log(cb).diff().to_frame('B'); Yc,_=fwd(rc,(5,)); 
for n in('2019-25',): sh(n+' Coinbase/Binance hourly price',L(raw(S),1,5,B0,per[n],Yc[5]))
vol=np.log(r.B.rolling(20).std()); v7=np.log(r.B.rolling(7).std())
for n in('2013-18','2019-25'):
    for w in(1,3,14,30): sh(f'{n} window {w} days',L(raw(S,w),1,5,B0,per[n]))
    for yr in(180,730): sh(f'{n} yardstick {yr} days',L(raw(S,7,yr),1,5,B0,per[n]))
    sh(n+' plus 7 and 20 day swing as controls',L(raw(S),1,5,B0+[vol,v7],per[n]))
    gain=(p/p.shift(365)-1); up=(p>p.shift(200)); 
    for nm,mk in(('in rising markets (200 days)',up),('in falling markets',~up)): sh(f'{n} {nm}',L(raw(S).where(mk.shift(-1).fillna(False).astype(bool)),1,5,B0,per[n]))
print('## by year'); w=raw(S).shift(1)
print({y:round(float(pd.Series(w[str(y)]).corr(Y[5].B[str(y)],method='spearman')),2) for y in range(2013,2026)})
# block bootstrap 90 days of the partial rank link
def boot(z,nb=2000,bl=90):
    d=pd.DataFrame(dict(a=raw(S).shift(1),y=Y[5].B,m=pm(30),g=young))[z].dropna(); R=d.rank(); X=R[['m','g']].values; a,y=res(R.a.values,X),res(R.y.values,X); n=len(a); rng=np.random.default_rng(2); o=[]
    for _ in range(nb): j=((rng.integers(0,n,n//bl+1)[:,None]+np.arange(bl)).ravel()[:n])%n; o.append(np.corrcoef(a[j],y[j])[0,1])
    return np.corrcoef(a,y)[0,1],np.std(o)
for n,z in per.items(): print(n,'90-day blocks: %+.3f (%.3f)'%boot(z))
print('weekly, no overlap: ',end=''); 
for n in('2013-18','2019-25'):
    d=pd.DataFrame(dict(a=raw(S).shift(1),y=Y[5].B,m=pm(30),g=young))[per[n]].dropna(); v=[]
    for s in range(5): R=d.iloc[s::5].rank(); X=R[['m','g']].values; v.append(np.corrcoef(res(R.a.values,X),res(R.y.values,X))[0,1])
    print(n,np.round(v,3),'1/sqrt n',round(1/len(R)**.5,3),end='; ')
print('\n## worth in E1')
b=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True); W1=raw(S).shift(1); W1.index=W1.index+pd.Timedelta(days=1)
def worth(z,cost,cap,w=W1,pr=True,strength=.5):
    d=b[z]; m=(1+strength*w.reindex(b.index)).clip(0,2).fillna(1)[z]; x=(d.e1-d.tb); pos=d.held*m; 
    if cap: pos=pos.clip(upper=1); m=(pos/d.held.replace(0,np.nan)).fillna(1)
    dt=(pos.diff().abs()-d.held.diff().abs()).fillna(0); y=m*x-cost*1e-4*dt.clip(lower=0)
    f=x.std()/y.std(); y2=y*f; D=(y2-x)*36500; rng=np.random.default_rng(4); n=len(D); bl=60; o=[D.values[((rng.integers(0,n,n//bl+1)[:,None]+np.arange(bl)).ravel()[:n])%n].mean() for _ in range(2000)]
    sh_=lambda v:v.mean()/v.std()*365**.5; dd=lambda v:((1+v).cumprod()/(1+v).cumprod().cummax()-1).min()*100; cg=lambda v:100*((1+v).prod()**(365/len(v))-1)
    t=d.tb; r1,r2=x+t,y2+t; lo,hi=.2,1.5
    for _ in range(30): md=(lo+hi)/2; (lo,hi)=(md,hi) if dd(md*x+t)>dd(r2) else (lo,md)
    if pr: print(f'{z.start}-{z.stop or "2025-06"} cost {cost:2d} cap {cap}: E1 Sharpe {sh_(x):.2f} -> {sh_(y):.2f}; points a year at equal swing {D.mean():+.2f} ({np.std(o):.2f}); growth {cg(r1):.1f} -> {cg(r2):.1f}; fall {dd(r1):.1f} -> {dd(r2):.1f}; E1 scaled to the same fall {cg(md*x+t):.1f}; swing factor {f:.2f}, added trading x{(pos.diff().abs().sum()/d.held.diff().abs().sum()):.2f}')
    return D.mean()
for z in(slice('2015-10','2018'),slice('2019',None)):
    for cost,cap in((5,0),(10,0),(5,1),(10,1)): worth(z,cost,cap)
rng=np.random.default_rng(9); z=slice('2019',None); R=[worth(z,5,0,pd.Series(np.roll(W1.values,k),W1.index),False) for k in rng.choice(np.arange(200,len(W1)-200),400,replace=False)]; print('same clue shifted in time: mean %+.2f, spread %.2f'%(np.nanmean(R),np.nanstd(R)))
