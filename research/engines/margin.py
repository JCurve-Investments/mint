"""what a quarter of the money in each specialist adds to E1 at equal swing: made-up (equal, realistic), 49 other real markets, the asset's own past"""
from spec import *; import real,runw,matrix
pd.set_option('display.width',220)
y=real.panel(); ms=[m for m in y.m.unique() if ('=F' in m or '=X' in m) and m not in('CL=F','ZT=F','GC=F')]
def gain(r,c,e,yr,ax=None):
    x=r-c; z=e-c; k=np.sqrt((x**2).mean()/(z**2).mean()); return (x-k*z)*100*yr/k
for a in('btc','gold'):
    N=runw.SP(a); yr=YR[a]; iE=N.index('E1'); D=matrix.load(a,2,('Y','M')); T=[]
    J=[np.clip(D['Y'],-.95,None)]; W={'equal':np.full(len(J[0]),1/len(J[0])),'realistic':np.load(f'/tmp/in/rw_{a}_2.npy')}; oth={}
    for m,g in y[y.m.isin(ms)].groupby('m'):
        c=g.sort_values('date').set_index('date').c.dropna(); c=c[c>0]; r=c.pct_change().abs(); c=c[(r<.5)|r.isna()]; oth[m]=allspecs(real.daily(c,asset=a if a=='gold' else 'gold'))[0]
    P=real.btc() if a=='btc' else real.gold(); own=allspecs(P)[0]
    for i,n in enumerate(N):
        if n=='E1': continue
        o=dict(add=n)
        Y=J[0]; r=.75*Y[:,:,iE]+.25*Y[:,:,i]; c=Y[:,:,0]; e=Y[:,:,iE]
        for k,w in W.items(): x=(w[:,None]*(r-c)**2).sum()**.5; z=(w[:,None]*(e-c)**2).sum()**.5; s=x/z; lg=lambda q:np.log1p(np.clip(q,-.95,None)).mean(1)*yr*100; d=(lg(r)-lg(c+s*(e-c))); mm=(w*d).sum(); g=pd.DataFrame(dict(r=D['M'][:,0],x=w*(d-mm))).groupby('r').x.sum(); o[k]=mm; o[k+'_e']=(g**2).sum()**.5
        if n in next(iter(oth.values())): v=[gain(.75*R['E1']+.25*R[n],R['cash'],R['E1'],252).mean() for R in oth.values()]; o['others']=np.mean(v); o['others_e']=np.std(v)/len(v)**.5*1.5; 
        if n in own: q=gain(.75*own['E1']+.25*own[n],own['cash'],own['E1'],yr); b=q[:len(q)//63*63].reshape(-1,63).mean(1); o['own']=q.mean(); o['own_e']=b.std()/len(b)**.5
        T.append(o)
    T=pd.DataFrame(T).set_index('add'); T.to_csv(f'out_margin_{a}.csv'); print(a); print(T.round(2).to_string())
