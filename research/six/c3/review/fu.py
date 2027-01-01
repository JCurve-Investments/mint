import numpy as np,pandas as pd
E=pd.read_pickle('/tmp/rev_ac.pkl'); E=E[E.kind=='other'].copy()
def fit(e,col='ret',fe=('m','d'),w=None):
    e=e.dropna(subset=[col]); g=[e[f] for f in fe]; dm=lambda s:(s-s.groupby(g).transform('mean')).values
    X=np.column_stack([dm(e.rA),dm(e.rV)]);Y=dm(e[col]); b=np.linalg.solve(X.T@X,X.T@Y);u=(Y-X@b)[:,None]*X
    G=pd.factorize(e.date.dt.to_period('M'))[0];S=np.zeros((G.max()+1,2));np.add.at(S,G,u);B=np.linalg.inv(X.T@X);C=B@S.T@S@B
    return f'{b[0]:+.3f} ({C[0,0]**.5:.3f}) n{len(e)}'
F=E[E.fut].copy(); F['cell']=F.date.dt.month*10+np.minimum(F.date.dt.day//8,3)
gr={'rate':['ZB=F','ZN=F','ZF=F','ZT=F'],'energy':['CL=F','HO=F','NG=F','RB=F'],'grain':['ZC=F','ZS=F','ZW=F','ZL=F','ZM=F','ZO=F'],'soft':['KC=F','CT=F','SB=F','OJ=F'],'copper':['HG=F']}
per={'dev':F.date<'2016','exam':F.date>='2016','all':F.date>'1900'}
for p,k in per.items():
    f=F[k]; print(p,fit(f),'| season/roll cells',fit(f,fe=('m','d','cell')),'| ups',fit(f[f.d>0]),'downs',fit(f[f.d<0]),'| 1d',fit(f,'y1'),'20d',fit(f,'y20'),'day0-5',fit(f,'y0'))
    for g,l in gr.items(): print('   ',g,fit(f[f.m.isin(l)]))
    cs=[float(fit(f[f.m==m]).split()[0]) for m in f.m.unique()]; print('   markets above zero',sum(c>0 for c in cs),'of',len(cs),'leave-one-group',[fit(f[~f.m.isin(l)]) for l in gr.values()])
    f=f.dropna(subset=['ret']); q=f.rA-f.rV; lo=f.ret[q<=0];hi=f.ret[q>0]; print('   busy half',round(hi.mean(),3),'quiet',round(lo.mean(),3),'| top fifth rA',round(f.ret[f.rA>.3].mean(),3),'bottom',round(f.ret[f.rA<-.3].mean(),3))
# money: size 1.5/.5 against 1, bp per event after 4bp, monthly, equal swing
    rb=f.ret*f.sw*5**.5; net=(f.ret-4e-4/(f.sw*5**.5)); w=np.where(q>0,1.5,.5); M=f.date.dt.to_period('M'); a=net.groupby(M).sum(); b=(net*w).groupby(M).sum(); b2=b*a.std()/b.std(); d=b2-a
    print('   monthly Sharpe plain',round(a.mean()/a.std()*12**.5,2),'sized',round(b.mean()/b.std()*12**.5,2),'diff t',round(d.mean()/d.std()*len(d)**.5,2)); L=f.ret<0
    print('   loss saved % at equal swing',round(100*(1-(net*w)[L].sum()/net[L].sum()*a.std()/b.std()),1))
U=E.copy(); 
for p,k in {'dev':U.date<'2016','exam':U.date>='2016','all':U.date>'1900'}.items():
    e=U[k].dropna(subset=['ret']).copy(); g=[e.m,e.d]; dm=lambda s:(s-s.groupby(g).transform('mean')).values; f=e.fut.values*1.
    X=np.column_stack([dm(e.rA),dm(e.rV),dm(e.rA*f),dm(e.rV*f)]);Y=dm(e.ret);b=np.linalg.solve(X.T@X,X.T@Y);u=(Y-X@b)[:,None]*X;G=pd.factorize(e.date.dt.to_period('M'))[0];S=np.zeros((G.max()+1,4));np.add.at(S,G,u);B=np.linalg.inv(X.T@X);C=B@S.T@S@B;print(p,'futures less funds',round(b[2],3),round(C[2,2]**.5,3))
