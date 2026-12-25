from common import *
d=pd.read_csv('/home/user/mint/research/refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True); d=cut(d); tb=d['T-bills']
sp=px('SPY').adj.pct_change().reindex(d.index).fillna(0); sp=sp-tb*np.where(sp!=0,1.45,0)
N,Tn,B=600,3650,91; rg=np.random.default_rng(7); T=len(d); I=(rg.integers(0,T-B+1,(N,Tn//B+1))[:,:,None]+np.arange(B)).reshape(N,-1)[:,:Tn]
eps=rg.standard_normal((N,Tn))/np.sqrt(365); rfv=tb.values[I]
def stat(x):
    c=np.cumsum(np.log1p(x),axis=1); pk=np.maximum.accumulate(np.maximum(c,0),axis=1); return float(np.median(np.expm1(c[:,-1]/10))*100), float(np.median(-np.expm1((c-pk).min(axis=1)))*100)
def shift(b,plan):
    e=(b-tb).values; X=e[I]; lo,hi=-.002,.002
    for _ in range(13):
        m=(lo+hi)/2; r=stat(rfv+X+m)[0]; lo,hi=(m,hi) if r<plan else (lo,m)
    return X+m, float(e.std()*np.sqrt(365))
def fit(X,fall):
    lo,hi=.02,6.
    for _ in range(10):
        m=(lo+hi)/2; f=stat(rfv+m*X)[1]; lo,hi=(m,hi) if f<fall else (lo,m)
    return stat(rfv+m*X)[0],m
res={}
mon=lambda x:(1+x).resample('ME').prod()-1
S=pd.read_csv(OUT+'monthly_streams.csv',index_col=0,parse_dates=True); t5=pd.read_csv(OUT+'t5_monthly.csv',index_col=0,parse_dates=True); t1=pd.read_csv(OUT+'t1_spx.csv',index_col=0,parse_dates=True).iloc[:,0].resample('ME').sum()
Q=pd.DataFrame({'T1 puts':t1,'T2':S.T2,'T3 trend':S.T3,'T4 pros':S.T4,'T5a funds':t5['T5a all'],'shares':pd.read_csv(OUT+'spx_m.csv',index_col=0).iloc[:,0].set_axis(pd.to_datetime(pd.read_csv(OUT+'spx_m.csv',index_col=0).index))})
for c in ('Refined Best MINT','Refined CORE','Full trend + crash orders'):
    b=mon(d[c]-tb).iloc[:-1]; z=Q.reindex(b.index); wst=b<=b.quantile(.2); res['link '+c]={k:[round(float(z[k].corr(b)),2),round(float(z[k][wst].mean()/z[k].std()),2)] for k in z}
sw=.10
real={'shares Sharpe .35':(sp.values/ (sp.std()*np.sqrt(365))*sw,.35)}
for c,plans in {'Refined Best MINT':(12,14),'Refined CORE':(9,10.5),'Full trend + crash orders':(12.7,14.7)}.items():
    for pl in plans:
        X,sg=shift(d[c],pl); r0,f0=stat(rfv+X); o={'return':r0,'typical fall 10y':f0,'swing':sg*100}
        def best(Y,lab):
            g=[(round(k,2),)+fit(X+k*Y,f0) for k in (sg/sw*np.array([.25,.5,1.]))]; k=max(g,key=lambda q:q[1]); hh=g[1]
            o[lab]={'best gain':k[1]-r0,'income swing as % of account':k[0]*sw*100*k[2],'income swing half of base: gain':hh[1]-r0}
        x,s=real['shares Sharpe .35']; y=x-x.mean(); best(y[I]+s*sw/365,'shares Sharpe .35 (skill-free)')
        zb=(X-X.mean())/X.std()/np.sqrt(365)
        for s,r,lab in ((.15,0,'trend funds .15, link .1' ),(.3,0,'pros behind a fund door .3'),(.43,0,'pros at half their record .43')) if pl!=plans[1] or True else (): best((sw*(( .1*zb+np.sqrt(.99)*eps))+s*sw/365),lab)
        if c!='Refined Best MINT' or True:
            for s in ((.5,.75,1.,1.5) if pl==plans[0] else ()):
                for r in (0.,.3): best(sw*(r*zb+np.sqrt(1-r*r)*eps)+s*sw/365,f'need S{s} link{r}')
        res[f'{c} plan {pl}']=o; print(c,pl,{k:({a:round(b,2) for a,b in v.items()} if isinstance(v,dict) else round(v,2)) for k,v in o.items()},flush=True)
for k,v in res.items():
    if k.startswith('link'): print(k,v)
# 30% with a fall of 1%, 5%, 10%: Sharpe of a smooth stream alone (4% T-bills)
o={}
Z=eps
for f in (1.,5.,10.):
    lo,hi=.2,12.
    for _ in range(11):
        s=(lo+hi)/2; r=None
        a,bb=.002,1.5
        for _ in range(12):
            k=(a+bb)/2; q=stat(.04/365+k*(Z+s/365)); a,bb=(k,bb) if q[1]<f else (a,k)
        lo,hi=(s,hi) if q[0]<30 else (lo,s)
    o[f'30% a year with typical 10y fall {f}']=s
res['smooth Sharpe needed']=o; print(o)
json.dump(res,open(OUT+'value.json','w'),indent=1,default=float)
