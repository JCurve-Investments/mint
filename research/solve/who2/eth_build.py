"""Ethereum: busy receivers of plain transfers, past samples only; deliveries to them by lot. No prices. usage: eth_build.py floor rate out [last]"""
import numpy as np,sys,glob,os
fl,rate,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3];last=sys.argv[4] if len(sys.argv)>4 else '2025-06-30'
D=sorted(os.path.basename(f)[:-4] for f in glob.glob('/tmp/who2/eth/2*.npz') if not f.endswith('.tmp.npz'));D=[d for d in D if d<=last]
E=fl*np.array([1,2,4,8,16,32,90,1000,1e9]);R=np.zeros((len(D),30));P=[]
for n,d in enumerate(D):
    z=np.load(f'/tmp/who2/eth/{d}.npz');m=z['v']>=fl;t,v=z['t'][m],z['v'][m]
    if P: # mean count over the last 4 samples, all before today
        K=np.concatenate([a for a,b in P[-4:]]);C=np.concatenate([b for a,b in P[-4:]]);u,i=np.unique(K,return_inverse=True);h=u[np.bincount(i,C)/min(4,len(P))>=rate]
        a=np.isin(t,h);c=np.digitize(v[a],E)-1;R[n,0:8]=np.bincount(c,v[a],8)[:8];R[n,8:16]=np.bincount(c,minlength=8)[:8];R[n,16]=len(h)
        if a.any(): R[n,17]=np.bincount(np.unique(t[a],return_inverse=True)[1],v[a]).max()/v[a].sum()
    R[n,20]=len(z['v']);R[n,21]=len(v);R[n,22]=v.sum();P.append(np.unique(t,return_counts=True))
np.savez(out,D=np.array(D),R=R)
