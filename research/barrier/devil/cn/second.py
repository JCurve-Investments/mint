"""second design S and mechanism check K. Plans in PLAN.md"""
import sys; sys.dont_write_bytecode=True
import pandas as pd,numpy as np,glob,os
rng=np.random.default_rng(6); A=[]
for f in sorted(glob.glob('/tmp/devil/cnday/*.parquet')): d=pd.read_parquet(f); d['t']=int(os.path.basename(f)[:8]); A.append(d)
A=pd.concat(A,ignore_index=True); A['p']=A.c.str.replace(r'\d+F?$','',regex=True); T=np.array(sorted(A.t.unique())); A['i']=np.searchsorted(T,A.t)
E=pd.concat([pd.read_parquet('/tmp/devil/ev_dev.parquet'),pd.read_parquet('/tmp/devil/ev_exam.parquet')]); Z=[]; SP={}; BM={}; MV={}
def srt(x,w):                      # two months with most open contracts, near first
    k=np.argsort(-x)[:2]; return tuple(sorted(k)) if x[k[1]]>0 else None
for p,g in A.groupby('p'):
    I=np.arange(g.i.min(),g.i.max()+1)
    if len(I)<300: continue
    P={k:g.pivot_table(index='i',columns='c',values=k,aggfunc='last').reindex(I) for k in('cl','oi')}; cols=sorted(P['cl'].columns,key=lambda c:int(''.join(z for z in c.split('.')[1] if z.isdigit())[-4:])); C=np.log(P['cl'].where(P['cl']>0))[cols].values; O=P['oi'].reindex(columns=cols).fillna(0).values; n=len(I); v=g.groupby('i').v.sum().reindex(I); S=np.full(n,np.nan); r=np.full(n,np.nan); q=np.full((n,2),np.nan)
    for j in range(1,n):
        k=srt(O[j],0)
        if k and j>=20: S[j]=(C[j,k[0]]-C[j,k[1]])-(C[j-20,k[0]]-C[j-20,k[1]])
        k=srt(O[j-1],0)
        if k: q[j]=C[j,k[0]]-C[j-1,k[0]],C[j,k[1]]-C[j-1,k[1]]
    q[np.abs(q).max(1)>.15]=np.nan; pos={T[i]:j for j,i in enumerate(I)}
    top=O.argmax(1); r1=np.array([np.nan]+[C[j,O[j-1].argmax()]-C[j-1,O[j-1].argmax()] for j in range(1,n)]); X=np.nancumsum(r1)
    for a,e in E[E.p==p].iterrows():
        j=pos[e.t]; w=S[j-100:j]; w=w[np.isfinite(w)]
        if np.isfinite(S[j]) and len(w)>=60: u=(w<S[j]).mean(); Z.append(dict(e,S=u if e.s>0 else 1-u,own=e.s*r1[j]/e.sw,mv=e.s*(X[j]-X[j-20])/e.sw/20**.5))
    s=pd.Series(q[:,0]-q[:,1],T[I]); SP[p]=s; BM[p]=s.rolling(250,min_periods=200).sum(); MV[p]=pd.Series(v.values,T[I]).rolling(60,min_periods=40).median()
Z=pd.DataFrame(Z)
def slope(e,c,ctl,nb=2000):
    X=[c]+ctl; D=e[X+['y']]-e.groupby(['p','s'])[X+['y']].transform('mean'); x,y=D[X].values,D.y.values; u,i=np.unique(e.m,return_inverse=True); k=len(X); xx=np.zeros((len(u),k,k)); xy=np.zeros((len(u),k)); np.add.at(xx,i,x[:,:,None]*x[:,None,:]); np.add.at(xy,i,x*y[:,None]); j=rng.integers(0,len(u),(nb,len(u))); b=np.linalg.solve(xx[j].sum(1),xy[j].sum(1)[...,None])[:,0,0]; return '%+.3f (%.3f)'%(np.linalg.solve(xx.sum(0),xy.sum(0))[0],b.std())
print('cause: link of clue with the break day\'s own move',Z[['M','F','V','S','own']].corr(method='spearman').own.round(2).to_dict())
print('   F with that move held equal:',*[slope(z,'F',['R','own']) for z in(Z[Z.t<20130101],Z[Z.t>20130101])])
for l,z in(('to 2012',Z[Z.t<20130101]),('2013 on',Z[Z.t>20130101]),('all',Z)):
    print('S',l,len(z),slope(z,'S',['R']),'20-day move held equal',slope(z,'S',['R','mv']))
    g=((z.raw-4e-4)/z.sw/5**.5).clip(-4,4).values; mi=np.unique(z.m,return_inverse=True)[1]; s0=np.bincount(mi,g).std(); N=np.minimum(g,0); q=lambda w:100*(1-s0/np.bincount(mi,w*g).std()*(w*N).sum()/N.sum()); c=[q(np.where(rng.random(len(g))<.5,1.5,.5)) for _ in range(500)]; zz=z.assign(g=g).reset_index(drop=True); tp=zz.sort_values('g',ascending=False).groupby('p').head(10).index.values; ww=np.where(z.S>z.S.median(),1.5,.5); kk=s0/np.bincount(mi,ww*g).std(); print('   best ten kept %.0f%%, change a break %+.4f'%(100*kk*(ww*g)[tp].sum()/g[tp].sum(),kk*(ww*g).mean()-g.mean())); print('   loss saved %.1f%%, random sizes %.1f (%.1f)'%(q(np.where(z.S>z.S.median(),1.5,.5)),np.mean(c),np.std(c)))
print('V all seen',slope(Z,'V',['R']),'V without range control, parts',slope(Z[Z.t<20130101],'V',[]),slope(Z[Z.t>20130101],'V',[]))
SP,BM,MV=map(pd.DataFrame,(SP,BM,MV)); sw=SP.rolling(60,min_periods=40).std(); W=pd.DataFrame(0.,SP.index,SP.columns); last=None; to=pd.Series(0.,SP.index)
for j in range(len(SP)):
    if j%5==0:
        b=BM.iloc[j].where((MV.iloc[j]>=10000)&(sw.iloc[j]>1e-4)).dropna(); w=pd.Series(0.,SP.columns)
        if len(b)>=8: k=np.sign(b.rank(pct=True)-.5-.5/len(b)); w[b.index]=k/sw.iloc[j][b.index].clip(lower=.001); w/=w.abs().sum()
        to.iloc[j]=(w-(last if last is not None else 0)).abs().sum()/2; last=w
    W.iloc[j]=last
pnl=(W.shift(2)*SP.fillna(0)).sum(axis=1); to=to.shift(2).fillna(0)
for l,a,b in(('to 2012',20110201,20121231),('2013 to July 2017',20130101,20250630)):
    for c in(0,4e-4,8e-4):
        x=(pnl-to*c).loc[a:b]; n=len(x); B=20; s=rng.integers(0,n-B,(2000,n//B+1)); y=x.values[(s[:,:,None]+np.arange(B)).reshape(2000,-1)[:,:n]]; sr=lambda z:z.mean(-1)/z.std(-1)*243**.5; print('K',l,'cost %.0f bp'%(c*1e4),'reward %.2f (%.2f), %.1f%% a year on one side, swing %.1f%%, turnover %.0f a year'%(sr(x.values),sr(y).std(),x.mean()*24300,x.std()*243**.5*100,to.loc[a:b].mean()*243))
