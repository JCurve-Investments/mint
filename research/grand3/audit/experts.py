"""Own expert returns from the hourly signal table, written from the words of grand2/learning/PLAN.md.
Position held in hour k = mean over the last 8 hourly targets (target = rank less mean over tradable contracts, NaN = 0), scaled to $1 gross.
gross_t = sum pos_k * ret_k ; cost = c * sum |pos_k - pos_{k-1}|. `lag` = extra hours between signal and position."""
import numpy as np,pandas as pd,glob,os,sys
F='/home/user/w/data/r2/intraday/feat/'
lag=int(sys.argv[1]) if len(sys.argv)>1 else 0
ms=[os.path.basename(f)[:7] for f in sorted(glob.glob(F+'20??-??.npz'))]; ms=[m for m in ms if '2020-07'<=m<='2025-06']
H=8; G={};TO={}; prev=None
def targets(z):
    X=z['X'].astype(float); can=z['can'][:,:,None]&np.isfinite(X)
    X=np.where(can,X,np.nan); mu=np.nansum(X,1,keepdims=True)/np.maximum(can.sum(1,keepdims=True),1)
    return np.where(can,X-mu,0)
hist=None   # last 8+lag targets by symbol, last position by symbol
for m in ms:
    z=np.load(F+m+'.npz',allow_pickle=True); s=list(z['syms']); T=targets(z); r=np.nan_to_num(z['ret'].astype(float)); K,N,J=T.shape
    n0=H-1+lag; pad=np.zeros((n0,N,J)); last=np.zeros((N,J)); gone=0
    if hist:
        hs,ht,hp=hist; ix={a:i for i,a in enumerate(hs)}
        for i,a in enumerate(s):
            if a in ix: pad[:,i]=ht[:,ix[a]]; last[i]=hp[ix[a]]
        out=[ix[a] for a in hs if a not in s]; gone=np.abs(hp[out]).sum(0)
    A=np.concatenate([pad,T]); c=np.cumsum(np.concatenate([np.zeros((1,N,J)),A]),0)
    P=(c[H:H+K+0]-c[:K]) if lag==0 else (c[H:H+K]-c[:K])        # window ends lag hours before k
    P=np.where(z['can'][:,:,None],P,0)
    P=P-np.where(z['can'][:,:,None],P.sum(1,keepdims=True)/np.maximum(z['can'].sum(1),1)[:,None,None],0)
    g=np.abs(P).sum(1,keepdims=True); P=P/np.where(g>0,g,1)
    gr=np.einsum('knj,kn->kj',P,r); d=np.abs(np.diff(np.concatenate([last[None],P]),axis=0)).sum(1); d[0]+=gone
    day=pd.to_datetime(z['ts']+300,unit='s').floor('D')
    G[m]=pd.DataFrame(gr,index=day).groupby(level=0).sum(); TO[m]=pd.DataFrame(d,index=day).groupby(level=0).sum()
    hist=(s,A[-n0:] if n0 else A[:0],P[-1]); print(m,N,round(G[m].mean().max()*1e4,1),round(TO[m].mean().mean(),2),flush=True)
g=pd.concat(G.values()).groupby(level=0).sum(); t=pd.concat(TO.values()).groupby(level=0).sum()
np.savez(f'/home/user/w/run/r3/audit/experts_lag{lag}.npz',gross=g.values,turn=t.values,day=g.index.values.astype('datetime64[D]').astype(str))
