"""Second design: owners (common-input rule), built only from the past."""
import numpy as np,pandas as pd,time,gc,numba as nb
X='/tmp/chain/x/'; D=pd.date_range('2009-01-03','2025-06-30'); N=len(D); t0=time.time(); BIG=1000
def load(i): z=np.load(X+f'{D[i].date()}.npz'); return None if 'empty' in z.files else {k:z[k] for k in z.files}
NUL=pd.util.hash_array(np.array([''],dtype=object))[0]
def uq(a): a=np.sort(a); return a[np.r_[True,a[1:]!=a[:-1]]] if len(a) else a
n=np.zeros(N+1,np.int64); parts=[]; KK=[]
for i in range(N):
    z=np.load(X+f'{D[i].date()}.npz')
    if 'empty' in z.files: continue
    n[i+1]=len(z['ov']); KK.append(z['ok']); parts.append(uq(z['oa']))
    if len(parts)==400: parts=[uq(np.concatenate(parts))]
U=uq(np.concatenate(parts)); del parts; gc.collect(); off=n.cumsum(); T=off[-1]; K=np.concatenate(KK); del KK; gc.collect()
o=np.argsort(K,kind='stable').astype(np.int32); K=K[o]; gc.collect(); nu=np.searchsorted(U,NUL); nulid=nu if nu<len(U) and U[nu]==NUL else -1
print('owners from',len(U),'addresses',T,round(time.time()-t0),flush=True)
def find(k): j=np.clip(np.searchsorted(K,k,side='right')-1,0,T-1); r=o[j].astype(np.int64); r[K[j]!=k]=-1; return r
def aid(a): j=np.clip(np.searchsorted(U,a),0,len(U)-1); return np.where(U[j]==a,j,-1)
par=np.arange(len(U),dtype=np.int32); siz=np.ones(len(U),np.int32)
@nb.njit
def root(par,x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
@nb.njit
def union(par,siz,m,a,nul):  # m sorted tx number, a address id
    for i in range(1,len(m)):
        if m[i]==m[i-1] and a[i]>=0 and a[i-1]>=0 and a[i]!=nul and a[i-1]!=nul:
            x=root(par,a[i]); y=root(par,a[i-1])
            if x!=y:
                if siz[x]<siz[y]: x,y=y,x
                par[y]=x; siz[x]+=siz[y]
@nb.njit
def roots(par,siz,a,nul):
    r=np.full(len(a),-1,np.int64); s=np.zeros(len(a),np.int64)
    for i in range(len(a)):
        if a[i]>=0 and a[i]!=nul: r[i]=root(par,a[i]); s[i]=siz[r[i]]
    return r,s
from collections import deque
win=deque(); cnt={}; AG=[365,730,1095,1825]; L=['1-2','2-3','3-5','5+']
Z={k:np.zeros((N+5,4)) for k in('tot','P','Q','I','self')}; cov=np.zeros((N,2)); ca=np.zeros(N,np.int64)
pend=[]  # old outputs of small owners waiting: [day0,row,addrid,w(4),credited]
for i in range(N):
    hub=np.array([k for k,v in cnt.items() if v>=3],np.uint64); z=load(i); b=z['boa'] if z is not None else []; win.append(b)
    for k in (b.tolist() if len(b) else []): cnt[k]=cnt.get(k,0)+1
    if len(win)>30:
        q=win.popleft()
        for k in (q.tolist() if len(q) else []):
            cnt[k]-=1
            if not cnt[k]: del cnt[k]
    if z is None or not len(z['ik']):
        if z is not None: ca[i]=0
        continue
    tk=z['tk']; nt=len(tk); q=np.argsort(tk); m=q[np.searchsorted(tk,z['it'],sorter=q)]; j=q[np.searchsorted(tk,z['ot'],sorter=q)]; ii=aid(z['ia']); oi=aid(z['oa'])
    s=np.argsort(m,kind='stable'); union(par,siz,m[s],ii[s],nulid)
    ri,si=roots(par,siz,ii,nulid); ro,so=roots(par,siz,oi,nulid); hbo=np.isin(z['oa'],hub); hbi=np.isin(z['ia'],hub); tv=np.maximum(np.bincount(m,z['iv'],nt),1e-9)
    bo=(so>=BIG)|hbo; ovs=np.maximum(np.bincount(j,z['ov'],nt),1e-9); toS=np.bincount(j,z['ov']*bo,nt)/ovs   # share of each tx going to services
    src=np.bincount(m,((si>=BIG)|hbi)*z['iv'],nt)/tv>.5; r=find(z['ik']); cd=np.searchsorted(off,np.maximum(r,0),side='right')-1; age=np.where(r>=0,i-cd,0); a=np.digitize(age,AG)-1; old=a>=0
    Pm=np.stack([np.bincount(m[old],z['iv'][old]*(a[old]==g),nt) for g in range(4)],1)
    # root of each tx's inputs (they are one owner unless address unknown)
    rt=np.full(nt,-2,np.int64); rt[m]=ri; Z['tot'][i]=Pm.sum(0); hot=Pm.sum(1)>0
    e=np.flatnonzero(hot[j]); je=j[e]; w=(z['ov'][e]/tv[je])[:,None]*Pm[je]; self=(ro[e]>=0)&(ro[e]==rt[je]); iS=src[je]&~self; Z['self'][i]+=w[self].sum(0); Z['I'][i]+=w[iS].sum(0)
    g=~self&~iS; pend.append([i,off[i]+e[g],oi[e[g]],w[g],np.zeros(g.sum())])
    # arrivals today: address belongs to a service, or spent today towards services
    sp=np.sort(r[r>=0]); order=np.argsort(r); rs=r[order]
    for x in pend:
        _,row,ad,ww,cr=x
        if not len(row): continue
        _,s2=roots(par,siz,ad,nulid); big=(s2>=BIG)|np.isin(U[np.maximum(ad,0)],hub); k=np.clip(np.searchsorted(rs,row),0,len(rs)-1); hit=rs[k]==row; sh=np.where(hit,toS[m[order[k]]],0.); new=np.maximum(np.where(big,1.,sh),cr); Z['P'][i]+=((new-cr)[:,None]*ww).sum(0); x[4]=new
    while pend and pend[0][0]<=i-2: x=pend.pop(0); Z['Q'][x[0]+2]+=((1-x[4])[:,None]*x[3]).sum(0)
    if i%500==0: print(D[i].date(),'service owners',int((siz[par==np.arange(len(par))]>=BIG).sum()),{k:round(float(v[i].sum())) for k,v in Z.items()},round(time.time()-t0),flush=True)
F=pd.DataFrame({f'{k}_{l}':A[:N,g] for k,A in Z.items() for g,l in enumerate(L)},index=D); F['young']=pd.read_csv('flows.csv').young.values; F.to_csv('flows2.csv',float_format='%.1f',index_label='d'); print('done',round(time.time()-t0))
