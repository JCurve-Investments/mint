"""Exchange-like owners (hubs) recognised only from past behaviour; coins taken from them and delivered to them by everybody else, by size of lot. Reads the chain files day by day; no price.
Hub: an owner (addresses spent together, past only) with a running 30-day mean of >=10 incoming and >=10 outgoing payments of 1+ BTC a day; judged at the END of a day, used from the next.
Out: hist.npz  W,D,X counts and values by size step (half powers of two), WF = W to never seen addresses, M = coins spent by addresses that were paid new coins."""
import numpy as np,pandas as pd,time,gc,numba as nb,sys
X='/tmp/chain/x/'; D=pd.date_range('2009-01-03','2025-06-30'); N=len(D); t0=time.time(); THR=float(sys.argv[1]) if len(sys.argv)>1 else 10.; OUT=sys.argv[2] if len(sys.argv)>2 else '/tmp/who/hist.npz'
NUL=pd.util.hash_array(np.array([''],dtype=object))[0]
def uq(a): a=np.sort(a); return a[np.r_[True,a[1:]!=a[:-1]]] if len(a) else a
import os
if not os.path.exists('/tmp/who/U.npy'):
    parts=[]
    for i in range(N):
        z=np.load(X+f'{D[i].date()}.npz')
        if 'empty' in z.files: continue
        parts.append(uq(z['oa']))
        if len(parts)==400: parts=[uq(np.concatenate(parts))]
    U=uq(np.concatenate(parts)); np.save('/tmp/who/U.npy',U); del parts; gc.collect()
U=np.load('/tmp/who/U.npy'); nu=np.searchsorted(U,NUL); nul=nu if nu<len(U) and U[nu]==NUL else -1; n=len(U); print('addresses',n,round(time.time()-t0),flush=True)
def aid(a): j=np.clip(np.searchsorted(U,a),0,n-1); j=np.where(U[j]==a,j,-1); return np.where(j==nul,-1,j).astype(np.int64)
par=np.arange(n,dtype=np.int32); siz=np.ones(n,np.int32); ein=np.zeros(n,np.float32); eout=np.zeros(n,np.float32); last=np.zeros(n,np.int16); hub=np.zeros(n,np.uint8); chg=np.zeros(n,np.int16)-30000; seen=np.zeros(n,np.uint8); mined=np.zeros(n,np.uint8)
@nb.njit
def root(par,x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
@nb.njit
def dec(x,i,ein,eout,last):
    k=i-last[x]
    if k>0: f=np.exp(-k/30.); ein[x]*=f; eout[x]*=f; last[x]=i
@nb.njit
def step(v): return min(35,int(2*np.log2(max(v,1.))))
@nb.njit
def day(i,nt,im,ii,iv,oj,oi,ov,tni,tno,tcb,W,Dp,Xo,WF,M,par,siz,ein,eout,last,hub,chg,seen,mined,thr):
    # im,oj: tx numbers, both sorted
    ni=len(im); no=len(oj); a=0; b=0
    pre=np.zeros(ni,np.uint8)
    for k in range(ni):
        if ii[k]>=0: pre[k]=hub[root(par,ii[k])]
    while a<ni or b<no:
        t=min(im[a] if a<ni else nt, oj[b] if b<no else nt)
        a1=a
        while a1<ni and im[a1]==t: a1+=1
        b1=b
        while b1<no and oj[b1]==t: b1+=1
        # mixing: five or more equal outputs and five or more inputs: owners are not joined
        mix=False
        if tni[t]>=5 and b1-b>=5:
            s=np.sort(ov[b:b1]); c=1
            for k in range(1,len(s)):
                c=c+1 if s[k]==s[k-1] else 1
                if c>=5: mix=True; break
        r=-1
        if not mix:
            for k in range(a,a1):
                if ii[k]<0: continue
                x=root(par,ii[k])
                if r<0: r=x; continue
                if x!=r:
                    y=r
                    if siz[x]<siz[y]: x,y=y,x
                    dec(x,i,ein,eout,last); dec(y,i,ein,eout,last)
                    par[y]=x; siz[x]+=siz[y]; ein[x]+=ein[y]; eout[x]+=eout[y]; hub[x]|=hub[y]; r=x
        elif a1>a and ii[a]>=0: r=root(par,ii[a])
        src=False; pc=False
        for k in range(a,a1):
            if ii[k]<0: continue
            if hub[root(par,ii[k])]: src=True
            if i-chg[ii[k]]<=3: pc=True
            if mined[ii[k]]: M[0]+=iv[k]; M[1]+=1
        if src:   # exchange-like owner spends: customers' coins swept in are deliveries
            for k in range(a,a1):
                if pre[k]==0 and ii[k]>=0 and chg[ii[k]]<-1000: q=step(iv[k]); Dp[q,0]+=1; Dp[q,1]+=iv[k]
        if (src or pc) and not mix:
            own=False; tot=0.; mx=-1; mv=0.
            for k in range(b,b1):
                tot+=ov[k]
                if oi[k]>=0 and hub[root(par,oi[k])]: own=True
                if ov[k]>mv: mv=ov[k]; mx=k
            ti=0.
            for k in range(a,a1): ti+=iv[k]
            skip=-1
            if not own and mx>=0 and (tno[t]==1 or (mv>.5*max(ti,tot) and oi[mx]>=0 and seen[oi[mx]]==0)): skip=mx
            for k in range(b,b1):
                if oi[k]>=0 and hub[root(par,oi[k])]: q=step(ov[k]); Xo[q,0]+=1; Xo[q,1]+=ov[k]; continue
                if k==skip:
                    if oi[k]>=0: chg[oi[k]]=i
                    continue
                q=step(ov[k]); W[q,0]+=1; W[q,1]+=ov[k]
                if oi[k]>=0 and seen[oi[k]]==0: WF[q,0]+=1; WF[q,1]+=ov[k]
        elif not src and not pc and not tcb[t]:
            for k in range(b,b1):
                if oi[k]>=0 and hub[root(par,oi[k])]: q=step(ov[k]); Dp[q,0]+=1; Dp[q,1]+=ov[k]
        if r>=0: dec(r,i,ein,eout,last); eout[r]+=b1-b
        for k in range(b,b1):
            if oi[k]<0: continue
            if tcb[t]: mined[oi[k]]=1
            x=root(par,oi[k])
            if x!=r: dec(x,i,ein,eout,last); ein[x]+=1
        a=a1; b=b1
    f=1-np.exp(-1/30.)
    for z in (ii,oi):
        for k in range(len(z)):
            if z[k]<0: continue
            seen[z[k]]=1; x=root(par,z[k]); dec(x,i,ein,eout,last)
            if ein[x]*f>=thr and eout[x]*f>=thr: hub[x]=1
HS=len(sys.argv)>3 and sys.argv[3].startswith('use')   # diagnosis only: owners as known at the END of the file (hindsight)
if HS: q=np.load(sys.argv[3][4:]); par[:]=q['par']; hub[:]=q['hub']; del q
S={k:np.zeros((N,36,2)) for k in('W','D','X','WF')}; M=np.zeros((N,2)); H=np.zeros(N)
for i in range(N):
    z=np.load(X+f'{D[i].date()}.npz')
    if 'empty' in z.files: continue
    z={k:z[k] for k in z.files}; tk=z['tk']; nt=len(tk); q=np.argsort(tk); s=tk[q]
    im=q[np.searchsorted(s,z['it'])] if len(z['it']) else np.zeros(0,np.int64); oj=q[np.searchsorted(s,z['ot'])]
    a=np.argsort(im,kind='stable'); b=np.argsort(oj,kind='stable')
    day(i,nt,im[a],aid(z['ia'])[a] if len(im) else np.zeros(0,np.int64),z['iv'][a],oj[b],aid(z['oa'])[b],z['ov'][b],z['tni'],z['tno'],z['tcb'],S['W'][i],S['D'][i],S['X'][i],S['WF'][i],M[i],par,siz,ein,eout,last,hub,chg,seen,mined,THR)
    if i%300==0 or i==N-1:
        rt=np.flatnonzero(hub); rt=rt[par[rt]==rt]; H[i]=len(rt); big=np.sort(siz[rt])[::-1][:4]
        print(D[i].date(),'hubs',len(rt),'largest',big,{k:(int(v[max(0,i-30):i+1,:,0].sum()/31),int(v[max(0,i-30):i+1,:,1].sum()/31)) for k,v in S.items()},round(time.time()-t0),flush=True)
np.savez(OUT,M=M,**S)
if len(sys.argv)>3 and sys.argv[3].startswith('save'): np.savez(sys.argv[3][5:],par=par,hub=hub); print('done',round(time.time()-t0))
