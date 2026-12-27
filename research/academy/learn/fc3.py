"""Checks after the looks: (1) is the continuation skill on coins information or arithmetic? same model on the coins' own days in shuffled order (no trend left); (2) paired error of the fall link; (3) confidence when silent forecasts fall back to the past share."""
from fc2 import *
import aw,fc2
def run(mk,frm='2021'):
    D=lambda s:(np.datetime64(s)-np.datetime64('2015-07-21')).astype(int); A=[]
    for i,(k,(d0,z)) in enumerate(mk.items()): r,_,v=cases(z,k); A.append(np.c_[r,np.full(len(r),i),np.full(len(r),int((d0-np.datetime64('2015-07-21')).astype(int))),v[r[:,0].astype(int)]])
    A=np.concatenate(A); day=A[:,0]+A[:,9]; end=A[:,1]+A[:,9]; y=(A[:,2]>0)*1.; X=np.c_[np.ones(len(A)),(A[:,3]-2.5)/1.2,A[:,4]-1,A[:,5]/.35]; pr=np.full(len(A),np.nan); ba=pr.copy()
    for yr in range(2021,2026):
        for hf in('01','07'):
            a=D(f'{yr}-{hf}-01'); tr=end<=a; te=(A[:,8]>0)&(day>=a)&(day<a+184)
            if te.sum() and tr.sum()>100: b=logit(X[tr],y[tr],A[tr,7]); pr[te]=1/(1+np.exp(-X[te]@b)); ba[te]=np.average(y[tr],weights=A[tr,7])
    k=np.isfinite(pr); w=A[k,7]; c=lambda a,e:np.average((a-np.average(a,weights=w))*(e-np.average(e,weights=w)),weights=w)/np.sqrt(np.average((a-np.average(a,weights=w))**2,weights=w)*np.average((e-np.average(e,weights=w))**2,weights=w)); u=np.clip(A[k,2]/A[k,10],-60,60); a=pr[k]-ba[k]; g=np.digitize(a,np.quantile(a,[.25,.5,.75])); mv=100*A[k,2]
    return dict(link_yes_no=c(a,y[k]-ba[k]),link_size=c(a,u),share_better=[np.average(y[k][g==j],weights=w[g==j]) for j in range(4)],mean_rest_of_move=[np.average(mv[g==j],weights=w[g==j]) for j in range(4)])
o={}; d,p=M.load(BF,GF)['btc']; q=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'); q=q[q.index<END]
mk={'BTC':(np.datetime64(d[0],'D'),p)}|{c:(np.datetime64(q[c].dropna().index[0],'D'),q[c].dropna().values.astype(float)) for c in q.columns}; o['real']=run(mk); S=[]
rng=np.random.default_rng(8)
for _ in range(25):
    n=len(p); ix=rng.permutation(n-1); f={}
    for c,(d0,z) in mk.items():                                         # the same shuffled days for every coin, average move taken out: no trend, links between coins kept
        r=np.diff(z)/z[:-1]; r=r-r.mean(); off=int((d0-np.datetime64(d[0],'D')).astype(int)); m=len(r); j=ix[(ix>=n-1-m)]-(n-1-m); f[c]=(d0,100*np.cumprod(np.r_[1,1+np.clip(r[j[:m]],-.9,None)]))
    S.append(run(f))
o['shuffled days, 25 draws']={k:[float(np.mean([s[k] for s in S])),float(np.std([s[k] for s in S]))] for k in('link_yes_no','link_size')}|{k:np.mean([s[k] for s in S],0).round(3).tolist() for k in('share_better','mean_rest_of_move')}
# (2)
c,hi,lo=ohlc(); pp,pk,hr,days=by_day(c,hi,lo); on,_=C.trend('btc',list(days),pp); s=int(np.searchsorted(days,pd.Timestamp('2018-01-01'))); V=readings(pp,pk,hr); _,low=FC.windows(pp,10); n=len(pp); Y=np.where(np.isfinite(low),low<=-.1,np.nan); Z={}
for k in('today','hourly moves','high-low range'):
    z=low/V[k]; m=np.full(n,np.nan); b=m.copy()
    for t in range(s,n):
        u=z[:t-10]; ok=np.isfinite(u); b[t]=np.nanmean(Y[:t-10]); kk=ok.sum()/10; m[t]=(np.mean(u[ok]<=-.1/V[k][t])*kk+20*b[t])/(kk+20)
    Z[k]=m-b
base=b; K=np.flatnonzero(on&np.isfinite(Y)&(np.arange(n)>=s)); blk=K//60; ub=np.unique(blk); lk=lambda k,i:np.corrcoef(Z[k][i],(Y-base)[i])[0,1]; idx=[K[blk==b] for b in ub]
for k in('hourly moves','high-low range'):
    dd=[lk(k,i)-lk('today',i) for i in (np.concatenate([idx[j] for j in rng.integers(0,len(ub),len(ub))]) for _ in range(500))]; o[f'fall link, {k} less today']=[lk(k,K)-lk('today',K),float(np.std(dd))]
# (3)
for a,(dy,pr) in M.load(BF,GF).items():
    F_=FC.all_of(a,dy,pr); t0=np.array(dy)>=M.FROM[a]; A1,A2=[],[]
    for nm in('direction','continuation','false_start','risk'):
        R=F_[nm]; t=np.asarray(R['t'],int); on_,_=C.trend(a,dy,pr); _,y,m,b=M.probability(R,t0[t]&on_[t]); k=M.separate(R,np.isfinite(y+m+b)); S_=FC.silence(R); A1.append((m[k],y[k])); A2.append((np.where(S_,m,b)[k],y[k]))
    o[f'confidence {a}']=dict(before=M.honesty(A1),fall_back_to_past_share_when_silent=M.honesty(A2))
print(json.dumps(o,indent=1,default=float)); dump('checks',o)
