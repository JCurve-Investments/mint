"""python3 test.py dev|exam   - form in PLAN.md"""
import sys; sys.dont_write_bytecode=True
import pandas as pd,numpy as np,glob,os,re
M=sys.argv[1]; rng=np.random.default_rng(5); F=sorted(glob.glob('/tmp/devil/cnday/*.parquet')); F=[f for f in F if int(os.path.basename(f)[:8])<(20130115 if M=='dev' else 20250701)]
A=[]
for f in F: d=pd.read_parquet(f); d['t']=int(os.path.basename(f)[:8]); A.append(d)
A=pd.concat(A,ignore_index=True); A['p']=A.c.str.replace(r'\d+F?$','',regex=True); T=np.array(sorted(A.t.unique())); A['i']=np.searchsorted(T,A.t); print(M,len(T),'days',T[0],T[-1],A.p.nunique(),'products')
E=[]; adj=0
for p,g in A.groupby('p'):
    a=g.groupby('i').agg(v=('v','sum'),sv=('sv','sum'),dv=('dv','sum'),oi=('oi','sum'))
    if len(a)<300: continue
    I=np.arange(a.index[0],a.index[-1]+1); a=a.reindex(I); P={k:g.pivot_table(index='i',columns='c',values=k,aggfunc='last').reindex(I) for k in('cl','o','oi','hi','lo','sp')}
    cl=P['cl'].where(P['cl']>0); oi=P['oi'].fillna(0).values; top=np.full(len(I),-1); top[1:]=np.where(oi[:-1].max(1)>0,oi[:-1].argmax(1),-1); C=cl.values; n=len(I); r=np.full(n,np.nan); rng_=np.full(n,np.nan)
    for j in range(1,n):
        k=top[j]
        if k>=0: r[j]=np.log(C[j,k]/C[j-1,k]); h=max(P['hi'].values[j,k],C[j-1,k]); l=min(P['lo'].values[j,k],C[j-1,k]); rng_[j]=h/l-1 if np.isfinite(h) and np.isfinite(l) and l>0 else np.nan
    r[np.abs(r)>.15]=np.nan; X=pd.Series(np.nancumsum(r)); hi=X.rolling(20).max().shift().values; lo=X.rolling(20).min().shift().values; s=np.where(X>hi,1,np.where(X<lo,-1,0)); sw=pd.Series(r).rolling(20,min_periods=15).std().values; med=a.v.rolling(60,min_periods=40).median().values
    imb=(a.sv/a.dv).values; doi=np.log(a.oi/a.oi.shift()).values; lv=np.log(a.v/a.v.rolling(20).median().shift()).values
    rk=lambda z,j: np.nan if not np.isfinite(z[j]) or np.isfinite(z[j-100:j]).sum()<60 else (z[j-100:j][np.isfinite(z[j-100:j])]<z[j]).mean()
    for j in range(250,n-6):
        if s[j]==0 or not med[j]>=10000 or not sw[j]>0: continue
        # contract chosen with this day's open contracts (known at the close), entered at the first mid of the next session
        k=oi[j].argmax(); e=P['o'].values[j+1,k]; x=C[j+5,k]
        if not(e>0 and x>0): continue
        y=s[j]*np.log(x/e); fi=rk(imb,j); f=fi if s[j]>0 else 1-fi; 
        E.append(dict(p=p,t=T[I[j]],s=s[j],raw=y,y=np.clip(y/sw[j]/5**.5,-4,4),sw=sw[j],F=f,O=rk(doi,j),V=rk(lv,j),R=rk(rng_,j)))
E=pd.DataFrame(E).dropna(); E['M']=(E.F+E.O)/2; E=E[(E.t<20130101) if M=='dev' else (E.t>=20130101)]; E['m']=E.t//100; E.to_parquet(f'/tmp/devil/ev_{M}.parquet')
E['M']=E.M.rank(pct=True) if False else E.M
def slope(e,c,nb=2000):
    Z=e[[c,'R','y']]-e.groupby(['p','s'])[[c,'R','y']].transform('mean'); X,Y=Z[[c,'R']].values,Z.y.values; u,i=np.unique(e.m,return_inverse=True); xx=np.zeros((len(u),2,2)); xy=np.zeros((len(u),2)); np.add.at(xx,i,X[:,:,None]*X[:,None,:]); np.add.at(xy,i,X*Y[:,None]); j=rng.integers(0,len(u),(nb,len(u))); b=np.linalg.solve(xx[j].sum(1),xy[j].sum(1)[...,None])[:,0,0]; return np.linalg.solve(xx.sum(0),xy.sum(0))[0],b.std()
print('breaks',len(E),'products',E.p.nunique(),'months',E.m.nunique(),'| no filter mean %.3f'%E.y.mean(),'| means of clues',E[['F','O','V','R']].mean().round(2).to_dict())
from math import erfc,sqrt
pv={}
for c,l in(('M','M main'),('V','V volume all months'),('F','F signed share'),('O','O open contracts (shown)')): b,e=slope(E,c); pv[c]=erfc(abs(b/e)/sqrt(2)); print(f'  {l:28s} {b:+.3f} ({e:.3f})  t {b/e:+.2f} two-sided p {pv[c]:.3f}; smallest link seen {2.8*e:.2f}')
k=0
for i,c in enumerate(sorted('MVF',key=pv.get)): k=max(k,min(1,(3-i)*pv[c])); print('   Holm',c,round(k,3))
E['yr']=E.t//10000; print('  by year F:',{int(y):round(slope(g,'F',50)[0],2) for y,g in E.groupby('yr') if len(g)>200}); print('  breaks by year',E.groupby('yr').size().to_dict())
for cost in(4e-4,8e-4):
    g=((E.raw-cost)/E.sw/5**.5).clip(-4,4).values; mi=np.unique(E.m,return_inverse=True)[1]; S0=np.bincount(mi,g).std(); N=np.minimum(g,0); tp=E.assign(g=g).reset_index(drop=True).sort_values('g',ascending=False).groupby('p').head(10).index.values
    def q(w): k=S0/np.bincount(mi,w*g).std(); return 100*(1-k*(w*N).sum()/N.sum()),100*k*(w*g)[tp].sum()/g[tp].sum(),k*(w*g).mean()-g.mean()
    C=np.array([q(np.where(rng.random(len(g))<.5,1.5,.5)) for _ in range(500)]); 
    for cl in 'MFV': o=q(np.where(E[cl].values>E[cl].median(),1.5,.5)); print(f'  money by {cl}, cost'+' %.0f bp: base %.3f a break; loss saved %.1f%% (coin toss %.1f, spread %.1f), best ten kept %.0f%% (coin %.0f), change a break %+.4f (coin spread %.4f)'%(cost*1e4,g.mean(),o[0],C[:,0].mean(),C[:,0].std(),o[1],C[:,1].mean(),o[2],C[:,2].std()))
