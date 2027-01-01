from act import *; import sys
Yh=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet'); Yh=Yh[(Yh.date<'2025-07-01')&(Yh.kind!='bench')]
def ev(g,m,kind):
    g=g.sort_values('date'); g=g[(g.v>0)&(g.c>0)&(g.h>=g.l)].drop_duplicates('date'); a=(g.adj/g.c).where(g.adj>0,1.); c=(g.c*a).values; h=(g.h*a).values; l=(g.l*a).values; lc=np.log(c); C=pd.Series(c,g.date.values); n=len(c)
    if n<500: return None
    hi=C.rolling(20).max().shift().values; lo=C.rolling(20).min().shift().values; s=np.where(c>hi,1,np.where(c<lo,-1,0)); r=pd.Series(np.diff(lc,prepend=np.nan)); sw=r.rolling(20).std().values; p=np.r_[np.nan,c[:-1]]; tr=np.maximum(h,p)/np.minimum(l,p)-1; md=lambda x: np.log(pd.Series(x)/pd.Series(x).rolling(20).median().shift()).values
    f=lambda a,b: np.r_[lc[b:]-lc[a:n-b+a],np.full(b,np.nan)]
    e=pd.DataFrame(dict(D=pd.DatetimeIndex(C.index),m=m,kind=kind,s=s,A=md(g.v.values),V=md(tr),sw=sw)); gap=(pd.Series(C.index).shift(-6)-pd.Series(C.index)).dt.days.values>16
    for q,(x,y) in dict(r5=(1,6),r1=(1,2),r20=(1,21),n5=(0,5)).items(): e[q]=s*f(x,y); k=y-x; e['y'+q]=np.clip(e[q]/sw/np.sqrt(k),-4,4); e.loc[gap,'y'+q]=np.nan
    e=e[(s!=0)&(sw>0)].replace([np.inf,-np.inf],np.nan).dropna(subset=['A','V'])
    for q in 'AV':
        z=e[q].values; o=np.full(len(z),np.nan)
        for i in range(30,len(z)): w=z[max(0,i-100):i]; o[i]=(w<z[i]).mean()+(w==z[i]).mean()/2-.5
        e['q'+q]=o
    return e.dropna(subset=['qA','qV'])
def b(e,X,y,nb=2000):
    e=e.dropna(subset=[y]); G=[e.m,e.s]; Z=e[X+[y]]-e.groupby(G)[X+[y]].transform('mean'); M=Z[X].values; Yv=Z[y].values; U,i=np.unique(e.D.dt.to_period('M').astype(str),return_inverse=True); k=len(X); XX=np.zeros((len(U),k,k)); XY=np.zeros((len(U),k)); np.add.at(XX,i,M[:,:,None]*M[:,None,:]); np.add.at(XY,i,M*Yv[:,None]); j=rng.integers(0,len(U),(nb,len(U)))
    B=np.linalg.solve(XX[j].sum(1),XY[j].sum(1)[...,None])[:,0,0]; return np.linalg.solve(XX.sum(0),XY.sum(0))[0],B.std(),len(e)
def show(st,name,e):
    for f,X,y in(('VOLUME bA net of V 5d',['qA','qV'],'yr5'),('A alone',['qA'],'yr5'),('V alone',['qV'],'yr5'),('bA 1d',['qA','qV'],'yr1'),('bA 20d',['qA','qV'],'yr20'),('bA 5d from own close',['qA','qV'],'yn5')): led(st,f,name,b(e,X,y),'' if f[:3]=='VOL' else 'shown')
    for k in(1,-1): led(st,'bA ups' if k>0 else 'bA downs',name,b(e[e.s==k],['qA','qV'],'yr5'),'shown')
    led(st,'no filter mean',name,mean(e,'yr5'),'shown')
def money(st,name,e,cost):
    e=e.dropna(subset=['yr5']).copy(); g=((e.r5-cost*1e-4)/e.sw).clip(-12,12).values; U,i=np.unique(e.D.dt.to_period('M').astype(str),return_inverse=True); T=len(U)
    for a,k in(('volume',(e.qA-e.qV).values),('range alone',e.qV.values)):
        w=np.where(k>0,1.5,.5); m0,m1=np.bincount(i,g),np.bincount(i,w*g); l0,l1=np.bincount(i,np.minimum(g,0)),np.bincount(i,np.minimum(w*g,0))
        def st_(j): f0,f1=m0[j].std(),m1[j].std(); return 10*12**.5*(m1[j].mean()/f1-m0[j].mean()/f0),100*(1-l1[j].sum()/f1/(l0[j].sum()/f0)),f0/f1
        o=st_(np.arange(T)); B=np.array([st_(rng.integers(0,T,T))[:2] for _ in range(2000)]); t=pd.DataFrame(dict(m=e.m.values,g=g,w=w)).sort_values('g',ascending=False).groupby('m').head(10)
        led(st,f'MONEY {a} less all pts/yr',name,(o[0],B[:,0].std(),len(e)),f'cost {cost}; all {10*12**.5*m0.mean()/m0.std():.2f}'); led(st,f'loss saved % {a}',name,(o[1],B[:,1].std(),len(e)),f'best ten kept {100*(t.g*t.w).sum()/t.g.sum()*o[2]:.0f}%')
if __name__=='__main__':
    E=[]
    for (k,m),g in Yh.groupby(['kind','m']):
        if (g.v>0).mean()<.9 : continue
        x=ev(g,m,k); E+= [x] if x is not None else []
    E=pd.concat(E); d=E[E.D<'2015-12-20']; oth=E.kind=='other'; print(E.groupby('kind').m.nunique().to_dict())
    if sys.argv[1]=='dev': show('vdev','not shares to 2015',d[d.kind=='other']); show('vdev','shares to 2015',d[d.kind=='share'])
    else:
        x=E[E.D>='2016']; show('vexam','not shares 2016-25',x[x.kind=='other']); money('vexam','not shares 2016-25',x[x.kind=='other'],4); show('vexam','shares 2016-25',x[x.kind=='share']); 
        for m,c in(('GLD',2),('GC=F',2)): show('vexam',m+' all years',E[E.m==m]); money('vexam',m+' all years',E[E.m==m],c)
