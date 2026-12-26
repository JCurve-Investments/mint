"""Q2 risk overrun, Q4 coincidence, loss mechanisms, brake over the long window."""
import sys; sys.path.insert(0,'/home/user/mint/research/round4/final/code'); sys.dont_write_bytecode=True
from cand import *
OX=REP+'engineer/core/out/'; M=world(); I=allin(M); P=past(M,I,share9=.58)
# ---------- Q2(a) overrun on Bitcoin books: size above own wish
@njit(cache=True)
def book2(p,s,v,lo,tgt,ppy,ma,ev,brake,lag,down):
    """eng.book with a separate band for reductions (down). Also returns the wish."""
    n=len(p); H=np.zeros(n); W=np.zeros(n); e=k=1.; h=0.; held=0.; pl=pb=False; tr=0.
    for i in range(n):
        if i: e*=1+(held if lag else h)*(p[i]/p[i-1]-1); k=max(k,e)
        b=e<(1-brake)*k; l=ma and lo[i]; new=h; w=0. if not(s[i]>0 and v[i]==v[i]) else min(min(tgt/(v[i]*ppy**.5),1.)*(.5 if b else 1.)*(.5 if l else 1.),.85)
        go=abs(w-h)>.2 or h-w>down or (w==0 and h>0) or (ma and l!=pl and w!=h)
        if ev and w>0 and (h==0 or b!=pb): go=True
        if go: h=w
        pl=l; pb=b; held=new; H[i]=held if lag else h; W[i]=w
    return H,W
def btc2(M,ma,ev,down,want=False):
    p=M.p[::6][:-1]; n=len(p); W=np.zeros((4,n)); U=np.zeros((4,n))
    for h in range(4):
        q=p[h::4]; v=evol(q); s=np.zeros(len(q)); s[30:]=q[30:]>q[:-30]; m=pd.Series(q).rolling(200).mean().values; lo=np.where(m==m,q<m,False); a,u=book2(q,s,v,lo,.4,365.,ma,ev,.15,False,down); W[h]=np.repeat(np.r_[0.,a],4)[4-h:][:n]; U[h]=np.repeat(np.r_[0.,u],4)[4-h:][:n]
    return W.mean(0),W,U
wb,W,U=btc2(M,False,False,9.); assert np.allclose(wb,I['m'].wb)
rr=M.p[::6][1:]/M.p[::6][:-1]-1; six=pd.date_range(D0,periods=len(rr),freq='6h'); on=(six>=T(A))&(six<=T(Z)); over=np.clip(W-U,0,None); 
def falls_mask(r):
    e=np.r_[1,np.cumprod(1+r)]; pk=np.maximum.accumulate(e); dd=1-e/pk; m=np.zeros(len(r),bool); i=0; ev=[]
    while i<len(r):
        if dd[i+1]>0:
            j=i
            while j<len(r) and dd[j+1]>0: j+=1
            t=i+np.argmax(dd[i+1:j+1])
            if dd[t+1]>=.04: m[i:t+1]=True; ev.append((i,t,dd[t+1]))
            i=j+1
        else: i+=1
    return m,ev
r2=P['2'].r; md,ev=falls_mask(r2[LG:Z].values); dd=pd.Series(md,r2[LG:Z].index).reindex(DAYS).eq(True).values; md6=np.repeat(dd,4)
print('falls of 4%+ since Oct 2015 (refined):',len(ev)); tot=(.5*W.mean(0)*rr)[md6].sum(); ov=(.5*over.mean(0)*rr)[md6].sum(); print('Bitcoin points in falls',100*tot,'of which size above the wish',100*ov,'| all days: overrun earned',100*(.5*over.mean(0)*rr)[on].sum(),'mean overrun',over.mean(0)[on].mean(),'mean size',W.mean(0)[on].mean())
# ---------- Q2(b) other markets first: 9 coins + yahoo funds/futures not BTC, gold
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','c','adj','m','kind']); Y['date']=pd.to_datetime(Y.date); Y=Y[Y.date<END]; Y=Y[~Y.m.isin(['GC=F','GLD','IAU','BTC-USD','BTC=F','GBTC','IBIT','GLDM'])]
C=cut(pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet')); mk={}
for c in C: mk[c]=(C[c].dropna(),365.,.4,.0005,'coin')
for m,g in Y.groupby('m'):
    s=g.set_index('date').adj.where(lambda x:x>0).dropna(); s=s[~s.index.duplicated()]
    if len(s)>1500: mk[m]=(s,252.,.12 ,.0005,g.kind.iloc[0])
def one(s,ppy,tgt,cost,down):
    p=s.values.astype(float); v=evol(p); sig=np.zeros(len(p)); sig[30:]=p[30:]>p[:-30]; h,_=book2(p,sig,v,np.zeros(len(p),bool),tgt,ppy,False,False,.15,False,down); r=np.r_[0,p[1:]/p[:-1]-1]; r=np.clip(r,-.95,3); H=np.r_[0,h[:-1]]; vv=np.nan_to_num(v,nan=.04); return pd.Series(H*r-np.abs(np.diff(np.r_[H,h[-1]]))*(cost+.0003+.02*vv),s.index),np.abs(np.diff(h)).sum()/len(p)*ppy
res=[]; SR=lambda x,ppy:x.mean()/x.std()*ppy**.5
diffs={}
for m,(s,ppy,tgt,cost,kind) in mk.items():
    a,ta=one(s,ppy,tgt,cost,9.); b,tb=one(s,ppy,tgt,cost,.10); 
    if a.std()==0: continue
    b2=b*a.std()/b.std(); diffs[m]=(b2-a)/a.std(); res.append((m,kind,SR(a,ppy),SR(b,ppy)-SR(a,ppy),fall(a.values),fall(b2.values),ta,tb))
Rz=pd.DataFrame(res,columns='m kind sr dsr fall fall_b turn turn_b'.split()); Rz.to_csv(OX+'overrun_markets.csv',index=False,float_format='%.4f')
def boot(names,ppy):
    X=pd.DataFrame({k:diffs[k] for k in names}); d=X.mean(axis=1).dropna().sort_index(); n=len(d); L=91; g=np.random.default_rng(5); ix=((g.integers(0,n,(3000,n//L+1))[...,None]+np.arange(L))%n).reshape(3000,-1)[:,:n]; z=d.values[ix].mean(1)*ppy**.5; return d.mean()*ppy**.5,z.std(),(z<=0).mean()
print(Rz.groupby('kind')[['sr','dsr','fall','fall_b','turn','turn_b']].mean().round(3)); print('coins',boot([m for m in mk if mk[m][4]=='coin' and m in diffs],365.)); print('others',len(diffs),boot([m for m in mk if mk[m][4]!='coin' and m in diffs],252.))
for nm,ma,ev_ in(('MINT refined',False,False),('full trend',True,False),('corrected',True,True)):
    for dn in (9.,.10):
        i=NS(**vars(I['m' if not ma else 'l'])); i.wb=btc2(M,ma,ev_,dn)[0]; x=ret(v2(M,i,crash=0 if nm=='MINT refined' else .1)); print(nm,dn,[round(q,2) for q in (cagr(x[A:Z]),fall(x[A:Z]),cagr(x[LG:Z]),fall(x[LG:Z]))])
# ---------- brake, long window at equal swing
nb=inputs(M,brake=9.); x=ret(v2(M,I['m'],crash=0))[LG:Z]; y=ret(v2(M,nb,crash=0))[LG:Z]; print('brake long: with',cagr(x),fall(x),'without',cagr(y),fall(y),'sharpe',[ (q.values-M.ir[-len(DAYS[DAYS>=T(LG)]):][:len(q)]).mean()/q.std()*365**.5 for q in(x,y)])
# ---------- Q4 coincidence
z=P['2'].z; i=I['m']; g=i.pg; gr=np.r_[0,g[1:]/g[:-1]-1]; b=.5*np.array([(.0) for _ in range(1)]); br=.5*(i.wb*rr).reshape(-1,4).sum(1); gg=.5*np.r_[0,i.wg[:-1]]*gr; on=(DAYS>=T(LG))&(DAYS<=T(Z)); br,gg=br[on],gg[on]; f0=fall(br+gg); sh=[fall(br+np.roll(gg,k)) for k in range(91,len(gg)-91,13)]; jd=lambda a,b_:np.minimum(pd.Series(a).rolling(5).sum(),pd.Series(b_).rolling(5).sum()); w=(pd.Series(br).rolling(20).sum().values,pd.Series(gg).rolling(20).sum().values); both=((w[0]<-.02)&(w[1]<-.01)).mean(); bs=[((w[0]<-.02)&(np.roll(w[1],k)<-.01)).mean() for k in range(91,len(gg)-91,13)]
print('worst fall real',f0,'shifted copies median',np.median(sh),'share as low',np.mean(np.array(sh)<=f0),'| both halves down over 20 days: real',100*both,'shifted',100*np.mean(bs),'p',np.mean(np.array(bs)>=both),'corr',np.corrcoef(br,gg)[0,1])
