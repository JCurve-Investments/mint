import numpy as np,pandas as pd
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','o','h','l','c','adj','v','m','kind']); y=y[y.date<'2025-07-01']
out=[]
for (kd,m),q in y.groupby(['kind','m'],observed=True):
    if (q.v>0).mean()<.9 or kd=='bench' or '=X' in m: continue
    if kd=='share': continue
    q=q[(q.v>0)&(q.c>0)&(q.adj>0)].sort_values('date').reset_index(drop=True); k=q.adj/q.c; fut='=F' in m
    c=q.c; hi=c.rolling(20).max().shift(1);lo=c.rolling(20).min().shift(1); d=np.where(c>hi,1,np.where(c<lo,-1,0))
    lr=np.log(q.adj).diff().clip(-.5,.5); sw=lr.rolling(20).std()
    pc=c.shift(1); tr=(np.maximum(q.h,pc)-np.minimum(q.l,pc))/pc; tr=tr.clip(lower=1e-5)
    A=np.log(q.v/q.v.rolling(20).median().shift(1)); V=np.log(tr/tr.rolling(20).median().shift(1))
    la=np.log(q.adj); e=pd.DataFrame(dict(date=q.date,m=m,kind=kd,fut=fut,d=d,A=A,V=V,sw=sw,ret=(la.shift(-6)-la.shift(-1)),y0=(la.shift(-5)-la),y1=la.shift(-2)-la.shift(-1),y20=la.shift(-21)-la.shift(-1),yd=la.shift(-1)-la))
    e=e[(e.d!=0)&np.isfinite(e.A)&np.isfinite(e.V)&(e.sw>0)]
    for z in 'AV': e['r'+z]=e[z].rolling(100,min_periods=30).rank(pct=True)-.5
    for z,h in(('ret',5),('y0',5),('y1',1),('y20',20),('yd',1)): e[z]=(e[z]*e.d/e.sw/h**.5).clip(-4,4)
    out.append(e.dropna(subset=['rA','rV']))
E=pd.concat(out); E.to_pickle('/tmp/rev_ac.pkl'); print(E.groupby('kind').m.nunique())
def fit(e,col='ret',rep=500,ctl=True):
    e=e.dropna(subset=[col]); g=[e.m,e.d]; cols=['rA','rV'] if ctl else ['rA']
    dm=lambda s:(s-s.groupby(g).transform('mean')).values
    X=np.column_stack([dm(e[c]) for c in cols]);Y=dm(e[col]); b=np.linalg.solve(X.T@X,X.T@Y); u=(Y-X@b)[:,None]*X
    G=pd.factorize(e.date.dt.to_period('M'))[0]; S=np.zeros((G.max()+1,X.shape[1])); np.add.at(S,G,u); B=np.linalg.inv(X.T@X); C=B@S.T@S@B
    return f'{b[0]:+.3f} ({C[0,0]**.5:.3f}) n{len(e)}'
o=E[E.kind=='other']; dv=o[o.date<'2016'];ex=o[o.date>='2016']
print('dev',fit(dv),'exam',fit(ex),'GLD',fit(E[E.m=='GLD']),'GC',fit(E[E.m=='GC=F']))
for n,s in(('dev',dv),('exam',ex)):
    print(n,'funds',fit(s[~s.fut]),'futures',fit(s[s.fut]),'ups',fit(s[s.d>0]),'downs',fit(s[s.d<0]),'A alone',fit(s,ctl=False))
    for c in('y0','y1','y20','yd'): print('   ',c,fit(s,c))
    print('    fund sub: by group of clustered market-month eff; mean y',round(s.ret.mean(),3))
    for lo,hi in((-.5,-.4),(.4,.5)): 
        q=s[(s.rA>lo)&(s.rA<=hi)]; print('    tail',lo,hi,round(q.ret.mean(),3),len(q))
