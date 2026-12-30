import numpy as np,pandas as pd,sys,warnings; warnings.filterwarnings('ignore')
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c']); y['date']=pd.to_datetime(y.date); y=y[(y.date<'2025-07-01')&(y.c>0)].dropna().sort_values(['m','date'])
sys.path.insert(0,'..'); import real
B=real.btc(); G=real.gold(); print('btc',B['days'][0],B['days'][-1],'gold',G['days'][0],G['days'][-1]); M={m:(g.c.values,g.date.values) for m,g in y.groupby('m') if len(g)>1000}; own={'BTC':(B['p'][::4],np.r_[B['days'].values,B['days'].values[-1:]]),'GOLD':(G['p'],np.r_[G['days'].values,G['days'].values[-1:]])}
kind=lambda m:'fut/fx' if ('=F' in m or '=X' in m) else 'shares/funds'
def windows(P,n,th,off=0):
    O=[]
    for m,(p,d) in P.items():
        r=np.diff(np.log(p)); k=(len(r)-off)//n
        if k<6: continue
        x=r[off:off+k*n].reshape(k,n); s=x.std(1); full=np.median(s[s>0]) if (s>0).any() else np.nan
        for i in range(4,k):
            if not s[i]>0 or (x[i]==0).mean()>.2: continue
            past=r[max(0,off+i*n-16*n):off+i*n].std(); O.append((m,i,d[off+i*n],x[i].sum()/(s[i]*n**.5),s[i]/past,s[i]/full,x[i].sum()))
    t=pd.DataFrame(O,columns='m i when z v vf ret'.split()); t['D']=np.where(t.z<-th,0,np.where(t.z>th,2,1)); t['V']=np.where(t.v<.7,0,np.where(t.v>1.4,2,1)); t['VF']=np.where(t.vf<.7,0,np.where(t.vf>1.4,2,1)); t['kind']=t.m.map(kind); t['q']=t.when.values.astype('datetime64[M]').astype(int)//3; return t
def pairs(t): a=t[['m','i','D','V','VF','z','q','kind']]; b=a.copy(); b['i']-=1; return a.merge(b,on=['m','i'],suffixes=('','1'))
def tab(j,c): return (100*pd.crosstab(j[c],j[c+'1'],normalize='index')).round(1).values.tolist()
rng=np.random.default_rng(0)
def boot(j,B=300):
    """up-share after up minus after down; calendar quarters drawn whole (blocks of 4)"""
    q=j.q.values-j.q.min(); Q=q.max()+1; A=np.zeros((Q,6))
    for c,(d,) in enumerate([(0,),(2,)]):
        A[:,3*c]=np.bincount(q,(j.D==d),Q); A[:,3*c+1]=np.bincount(q,(j.D==d)&(j.D1==2),Q); A[:,3*c+2]=np.bincount(q,(j.D==d)&(j.D1==0),Q)
    f=lambda s:(100*(s[4]/s[3]-s[1]/s[0]),100*(s[5]/s[3]-s[2]/s[0])); b=[f(A[((rng.integers(0,Q,Q//4+1)[:,None]+np.arange(4))%Q).ravel()[:Q]].sum(0)) for _ in range(B)]; m=f(A.sum(0)); e=np.std(b,0); return 'up-share after up less after down %.1f (%.1f); down-share %.1f (%.1f)'%(m[0],e[0],m[1],e[1])
for n,th,off in((63,.7,0),(63,.7,31),(63,.4,0),(63,1.,0),(21,.7,0),(126,.7,0),(252,.7,0)):
    t=windows(M,n,th,off); j=pairs(t); print(f'\nn={n} th={th} off={off}: {len(t)} windows {t.m.nunique()} markets',tab(j,'D'),boot(j),'| corr z,z1 %.3f'%np.corrcoef(j.z,j.z1)[0,1]); print('   swing vs past',tab(j,'V'),'base',(100*t.V.value_counts(normalize=True).sort_index()).round(0).tolist(),' swing vs own median',tab(j,'VF'),'base',(100*t.VF.value_counts(normalize=True).sort_index()).round(0).tolist())
    if th==.7:
        for k,g in j.groupby('kind'): print('  ',k,len(g),tab(g,'D'),boot(g))
        # demeaned by calendar quarter: own part
for a,ns in(('BTC',(30,91,182)),('GOLD',(21,63,126))):
    for n in ns:
        r=[]
        for off in range(0,n,max(1,n//12)): t=windows({a:own[a]},n,.7,off); j=pairs(t); r.append((np.corrcoef(j.z,j.z1)[0,1],np.corrcoef(np.log(j.V+1),np.log(j.V1+1))[0,1],len(j)))
        t=windows({a:own[a]},n,.7); j=pairs(t); print(a,n,len(j),'D',tab(j,'D'),'counts',j.D.value_counts().sort_index().tolist(),'V',tab(j,'V'),'link of direction over 12 starts %.2f (min %.2f max %.2f), 1/sqrt n %.2f'%(np.mean([x[0] for x in r]),min(x[0] for x in r),max(x[0] for x in r),len(j)**-.5))
# Good-Turing under coarser boxes
sys.path.insert(0,'..'); import cond; T=pd.read_parquet('/tmp/in/panel_cond.parquet'); tb=pd.read_csv('../out_cond_btc.csv'); tg=pd.read_csv('../out_cond_gold.csv'); L=list(cond.DIM)
print('\nboxes'); 
for D in(L,L[:4],['direction','volatility','path'],['direction','volatility']):
    N=int(np.prod([len(cond.DIM[d]) for d in D])); o=[]
    for nm,t in(('BTC',tb),('gold',tg),('pool',T)):
        c=t[D].astype(str).agg(''.join,axis=1); v=c.value_counts(); n=len(c); n1,n2=(v==1).sum(),(v==2).sum(); o.append(f'{nm} n={n} boxes {len(v)} unseen {100*n1/n:.1f} ({100*np.sqrt(n1*(1-n1/n)+2*n2)/n:.1f})')
    print(N,D,o)
c=T[L].astype(str).agg(''.join,axis=1).values; w=pd.to_datetime(T.when).dt.year.values
print('forward: share of a year in boxes no market had shown before:',{yy:round(100*(~pd.Series(c[w==yy]).isin(set(c[w<yy]))).mean(),2) for y0 in[0] for yy in range(1998,2026,3)}, 'boxes seen',len(set(c)),'of 972')
cb=tb[L].astype(str).agg(''.join,axis=1); v=pd.Series(c).value_counts(); print('Bitcoin quarters in a pool box',cb.isin(set(c)).mean(),'pool count of each: median',cb.map(v).median(),'min',cb.map(v).min())
# same number of quarters from any one ordinary market: what does the method say?
o=[]; o140=[]
for m,g in T.groupby('m'):
    k=g[L].astype(str).agg(''.join,axis=1)
    if len(k)>=35: x=k.iloc[-35:].value_counts(); o.append((x==1).sum()/35)
print('any single market, its last 35 quarters: unseen chance median %.0f%%, 10-90%% %s'%(100*np.median(o),(100*np.quantile(o,[.1,.9])).round()))
