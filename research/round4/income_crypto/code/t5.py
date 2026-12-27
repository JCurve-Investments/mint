from t2 import *
g=P.groupby('s').date.min();B=P[P.s=='BTCUSDT'].set_index('date');fb=F['BTCUSDT'];sp=C.groupby('s').date.min()
def ev(a=2,b=30,cost=.0015,cb=.0005,seed=None,plant=0.):
    R=[];rg=np.random.default_rng(seed) if seed is not None else None
    for s,d0 in g.items():
        if d0<=pd.Timestamp('2020-01-31') or s in('BTCUSDT','USDCUSDT','BTCDOMUSDT','DEFIUSDT','FOOTBALLUSDT','BLUEBIRDUSDT','PAXGUSDT','XAUTUSDT','ETHBTC') : continue
        x=P[(P.s==s)].set_index('date')
        if rg is not None: d0=x.index[rg.integers(200,max(201,len(x)-32))] if len(x)>240 else None
        if d0 is None or d0+pd.Timedelta(days=b)>E: continue
        x=x[d0+pd.Timedelta(days=a):d0+pd.Timedelta(days=b)];x=x[x.qv>0]
        if len(x)<3: continue
        p0=x.c.iloc[0];y=x.iloc[1:];f=F.get(s,pd.Series(dtype=float)).reindex(y.index).fillna(0);fund=(f*(x.c.shift(1).iloc[1:]/p0)).sum();bt=B.c.reindex(x.index).ffill();btr=bt.iloc[-1]/bt.iloc[0]-1-(fb.reindex(y.index).fillna(0)).sum();px=x.c.iloc[-1]/p0-1
        R.append(dict(s=s,d0=d0,m=str(d0)[:7],coin=px,fund=fund,btc=btr,net=-px+fund+btr-2*cost-2*cb+plant,peak=y.h.max()/p0-1,qv=x.qv.median(),spot_age=(d0-sp.get(s,d0)).days))
    return pd.DataFrame(R)
def cl(e):
    k=e.groupby('m').net.agg(['sum','size']);mu=e.net.mean();u=k['sum']-mu*k['size'];G=len(k);se=(G/(G-1)*(u**2).sum())**.5/len(e);return dict(n=len(e),months=G,net=100*mu,se=100*se,p=float(T.sf(mu/se,G-1)),median=100*e.net.median(),won=float((e.net>0).mean()),worst=100*e.net.min(),coin=100*e.coin.mean(),fund=100*e.fund.mean(),btc=100*e.btc.mean())
sh=lambda n,d:print(n,{k:(round(v,3) if isinstance(v,float) else v) for k,v in d.items()})
if __name__=='__main__':
    R={};e=ev();D=e[e.d0<'2023'];L=e[e.d0>='2023'];R['design']=cl(D);sh('design 2020-22',R['design']);R['look']=cl(L);sh('LOOK 2023 on',R['look'])
    for y in('2023','2024','2025'): R[y]=cl(L[L.m.str[:4]==y]);sh(y,R[y])
    R['double']=cl(ev(cost=.003,cb=.001).query("d0>='2023'"));sh('double cost',R['double'])
    for n,q in(('old on spot',L[L.spot_age>30]),('really new',L[L.spot_age<=30]),('over $20m a day',L[L.qv>2e7])): R[n]=cl(q);sh(n,R[n])
    for a,b in((1,30),(2,15),(5,30),(2,60)): q=ev(a,b);R[f'{a}-{b}']=cl(q[q.d0>='2023']);sh(f'days {a} to {b}',R[f'{a}-{b}'])
    q=ev(seed=5);R['random month of older coins']=cl(q[q.d0>='2023']);sh('random month, same coins later',R['random month of older coins'])
    q=L.copy();q['net']+=.10-q.net.mean();z=[];rg=np.random.default_rng(0);ms=q.m.unique()
    for pl in(0,.05,.10):
        q['net']+=pl-q.net.mean();gr={m:h for m,h in q.groupby('m')};z.append(np.mean([cl(pd.concat([gr[m].assign(m=i) for i,m in enumerate(rg.choice(ms,len(ms)))]))['p']<.05 for _ in range(300)]))
    print('planted 0,5,10% found',z);print(L.nsmallest(6,'net')[['s','d0','coin','fund','net','peak']].to_string());L.to_csv(O+'t5.csv');json.dump(clean(R),open(OUT+'t5.json','w'),indent=1,default=float)
