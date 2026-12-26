import sys,glob,json,numpy as np,pandas as pd
from core import RUN,OUT
Hs=[1,3,6,12,24,48,96]
def load(a,b,tag=''):
    fs=[f for f in sorted(glob.glob(RUN+f'map{tag}_20*.npz')) if a<=f[-11:-4]<=b];X=[np.load(f) for f in fs]
    alln=list(X[-1]['names']);E=[];G=[];ym=[]
    for f,x in zip(fs,X):
        n=list(x['names']);e=np.full((len(alln),)+x['E'].shape[1:],np.nan,'f4');g=np.full((len(alln),)+x['G'].shape[1:],np.nan,'f4')
        for i,k in enumerate(alln):
            if k in n: e[i]=x['E'][n.index(k)];g[i]=x['G'][n.index(k)]
        E.append(e);G.append(g);ym+= [f[-11:-4]]*e.shape[-1]
    return alln,np.concatenate(E,-1),np.concatenate(G,-1),np.array(ym)
def ms(x):
    k=np.isfinite(x).sum(-1);mu=np.nanmean(x,-1);
    # 5-day block errors
    n=x.shape[-1]//5*5;b=np.nanmean(x[...,:n].reshape(x.shape[:-1]+(-1,5)),-1);se=np.nanstd(b,-1)/np.sqrt(np.maximum(np.isfinite(b).sum(-1),1));return mu,mu/se
if __name__=='__main__':
    n,E,G,ym=load(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else '');mu,t=ms(E)
    print('months',ym[0],ym[-1],'days',len(ym));print('gross bp per unit held, one bar delay, rank weights (t) | columns H bars',Hs)
    for i,k in enumerate(n): print(f'{k:20s}'+' '.join(f'{mu[i,0,1,j]:6.1f}({t[i,0,1,j]:5.1f})' for j in range(7))+' | top10%: '+' '.join(f'{mu[i,1,1,j]:6.1f}({t[i,1,1,j]:5.1f})' for j in range(7)))
