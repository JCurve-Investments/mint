"""Follow every old coin after it moves. No prices here. Output: flows.csv, per day and age group."""
import numpy as np,pandas as pd,time,gc
X='/tmp/chain/x/'; D=pd.date_range('2009-01-03','2025-06-30'); N=len(D); t0=time.time()
def load(i): z=np.load(X+f'{D[i].date()}.npz'); return None if 'empty' in z.files else {k:z[k] for k in z.files}
NUL=pd.util.hash_array(np.array([''],dtype=object))[0]
# 1 all outputs: key -> creation day
n=np.zeros(N+1,np.int64)
for i in range(N):
    z=np.load(X+f'{D[i].date()}.npz'); n[i+1]=0 if 'empty' in z.files else len(z['ov'])
off=n.cumsum(); T=off[-1]; K=np.empty(T,np.uint64)
for i in range(N):
    if n[i+1]: K[off[i]:off[i+1]]=np.load(X+f'{D[i].date()}.npz')['ok']
o=np.argsort(K,kind='stable').astype(np.int32); K=K[o]; gc.collect(); print('sorted',T,(K[1:]==K[:-1]).sum(),time.time()-t0,flush=True)
sday=np.full(T,32000,np.int16); smk=np.zeros(T,np.float16); orig=np.zeros(T,np.float16)
def find(k):
    j=np.searchsorted(K,k,side='right')-1; j=np.clip(j,0,T-1); r=o[j].astype(np.int64); r[K[j]!=k]=-1; return r
# 2 busy addresses, causal; spending record
from collections import deque
win=deque(); cnt={}; HUB=[]; miss=tot=0.
def tshare(z,hub):
    """per transaction: part of its value that goes to busy addresses, and service flag"""
    tk=z['tk']; q=np.argsort(tk); j=q[np.searchsorted(tk,z['ot'],sorter=q)]; h=np.isin(z['oa'],hub); a=np.bincount(j,z['ov']*h,len(tk)); b=np.bincount(j,z['ov'],len(tk)); sh=np.where(b>0,a/np.maximum(b,1e-9),0); sv=(z['tni']>=20)|(z['tno']>=20); return q,j,h,sh,sv
for i in range(N):
    hub=np.array([k for k,v in cnt.items() if v>=3],np.uint64); HUB.append(hub); z=load(i)
    b=z['boa'] if z is not None else np.zeros(0,np.uint64); win.append(b)
    for k in b.tolist(): cnt[k]=cnt.get(k,0)+1
    if len(win)>30:
        for k in win.popleft().tolist():
            cnt[k]-=1
            if not cnt[k]: del cnt[k]
    if z is None or not len(z['ik']): continue
    q,j,h,sh,sv=tshare(z,hub); m=q[np.searchsorted(z['tk'],z['it'],sorter=q)]; r=find(z['ik']); ok=r>=0; tot+=z['iv'].sum(); miss+=z['iv'][~ok].sum()
    nt=len(z['tk']); tv=np.maximum(np.bincount(m,z['iv'],nt),1e-9); cday=np.searchsorted(off,np.maximum(r,0),side='right')-1; ag=i-cday
    f=np.bincount(m,z['iv']*(ok&(ag>=365)),nt)/tv; orig[off[i]:off[i+1]]=f[j]
    f2=np.bincount(m,z['iv']*np.where(ok&(ag<=2),orig[np.maximum(r,0)],0),nt)/tv
    sday[r[ok]]=i; smk[r[ok]]=np.where(sv&(f2<.5),1.,sh)[m][ok]
    if i%1000==0: print(D[i].date(),len(hub),round(miss/max(tot,1),5),round(time.time()-t0),flush=True)
# 3 follow old coins
AG=[365,730,1095,1825,99999]; L=['1-2','2-3','3-5','5+']; S=np.zeros((N+3,4)); H=np.zeros((N+8,4)); SELF=np.zeros((N,4)); REST=np.zeros((N,4)); TOT=np.zeros((N,4)); YNG=np.zeros(N); DIR=np.zeros((N,4))
cd=lambda r:np.searchsorted(off,r,side='right')-1
for i in range(N):
    z=load(i)
    if z is None or not len(z['ik']): continue
    r=find(z['ik']); age=np.where(r>=0,i-cd(np.maximum(r,0)),0); YNG[i]=z['iv'][age<155].sum(); a=np.digitize(age,AG[:4])-1; old=a>=0
    if not old.any(): continue
    q,j,h,sh,sv=tshare(z,HUB[i]); nt=len(z['tk']); m=q[np.searchsorted(z['tk'],z['it'],sorter=q)]; tv=np.bincount(m,z['iv'],nt); P=np.stack([np.bincount(m[old],z['iv'][old]*(a[old]==g),nt) for g in range(4)],1); TOT[i]=P.sum(0); hot=P.sum(1)>0
    e=np.flatnonzero(hot[j]); je=j[e]; w=(z['ov'][e]/np.maximum(tv[je],1e-9))[:,None]*P[je]; row=off[i]+e
    pair=lambda A,B:pd.util.hash_array(A)^(pd.util.hash_array(B)*np.uint64(3)); self=np.isin(pair(z['tk'][je],z['oa'][e]),pair(z['it'],z['ia']))&(z['oa'][e]!=NUL)
    hb=h[e]&~self; nx=sday[row].astype(int); mk=smk[row].astype(float); 
    SELF[i]+=w[self].sum(0); S[i]+=w[hb].sum(0); DIR[i]+=w[hb].sum(0); rst=~self&~hb; pay=z['tno'][je]>=20
    two=rst&~pay&(nx<=i+2); 
    for k in range(3): q2=two&(nx==i+k); S[i+k]+=(w[q2]*mk[q2,None]).sum(0)
    sl=rst&~pay&(nx>i+7); H[i+7]+=w[sl].sum(0); REST[i]+=w[rst&~sl].sum(0)-(w[two]*mk[two,None]).sum(0)
    if i%1000==0: print(D[i].date(),TOT[i].sum().round(),S[i].sum().round(),round(time.time()-t0),flush=True)
F=pd.DataFrame({f'{n}_{l}':A[:N,g] for n,A in(('tot',TOT),('S',S),('Sdir',DIR),('H',H),('self',SELF),('rest',REST)) for g,l in enumerate(L)},index=D); F['young']=YNG; F['nhub']=[len(h) for h in HUB]; F.to_csv('flows.csv',float_format='%.1f',index_label='d'); print('done',time.time()-t0)
