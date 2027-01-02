"""A3 frontier and test D. My own world. python3 d.py"""
import numpy as np,pandas as pd,sys
rng=np.random.default_rng(77); R='/home/user/mint/research/'; N=int(sys.argv[1]) if len(sys.argv)>1 else 4000; T=3652; TB=.04/365
b=pd.read_csv(R+'bottle2/base_btc.csv',index_col=0,parse_dates=True); g=pd.read_csv(R+'bottle2/base_gold.csv',index_col=0,parse_dates=True); b=b[(b.index>='2015-10-01')&(b.index<'2025-07-01')]; ix=b.index
xb=(b.e1-b.tb).values; hb=b.held.values; g=g[g.index<'2025-07-01']; xg=(g.e1-g.tb).reindex(ix).fillna(0).values; hg=g.held.reindex(ix).ffill().fillna(0).values
t=pd.read_csv(R+'solve/engine/daily_TLT_monthend.csv',index_col=0,parse_dates=True); t=t[t.index<'2025-07-01']; print(t.columns.tolist())
tl=t.iloc[:,0].values.astype(float); tl=tl[np.abs(tl)>1e-6]; tl=tl-tl.mean(); sdy=tl.std()*36**.5; print('bond rule swing a year %.3f'%sdy)
n=len(ix)
def world(plan,harsh,seed=1):
    rng=np.random.default_rng(seed); I=np.empty((N,T),np.int32); cur=rng.integers(0,n,N)
    for k in range(T): j=rng.random(N)<1/60; cur=np.where(j,rng.integers(0,n,N),(cur+1)%n); I[:,k]=cur
    eg=(np.log1p(.06)-.04); eb=2*(np.log1p(plan)-.04)-eg; out=[]
    for x,h,e in((xb,hb,eb),(xg,hg,eg)):
        hm=h.mean(); c=(x.mean()*365-e)/365/hm; z=x-c*h
        Z=z[I].astype(np.float32)
        if harsh:
            s=rng.random(N)<1/3; M=np.empty((N,T),bool)
            for k in range(T): s=np.where(s,rng.random(N)>1/1095,rng.random(N)<1/2190); M[:,k]=s
            hh=h[I].astype(np.float32); Z+=(e/365/hm)*hh*np.where(M,-1.,.5).astype(np.float32); del M,hh
        out.append(Z)
    m=.5*out[0]+.5*out[1]; H=(.5*hb+.5*hg)[I].astype(np.float32)
    if harsh: k=rng.random((N,T))<1/3652; m=m-.08*k+.08/3652; global K; K=k
    return m,H
def score(r):
    w=np.cumsum(np.log1p(r),1); pk=np.maximum(np.maximum.accumulate(w,1),0); dd=1-np.exp((w-pk).min(1)); y=w[:,364::365][:,:10]; y=np.diff(np.c_[np.zeros(len(y)),y],axis=1); return np.array([np.expm1(np.median(w[:,-1])/T*365)*100,np.median(dd)*100,(y<0).mean()*100,np.quantile(dd,.95)*100])
def payers(seed):
    rng=np.random.default_rng(seed+100); day=np.arange(T)
    # disaster bonds: coupon less storms; storms in Aug-Oct
    st=np.zeros((N,T),np.float32); pbig,psm=1/50,1/8
    for y in range(10):
        d=rng.integers(213,304,N)+y*365; u=rng.random(N); st[np.arange(N),d]=np.where(u<pbig,-.34,np.where(u<pbig+psm,-.08,0))
    dis=st+rng.normal(0,.03/365**.5,(N,T)).astype(np.float32)+(.02+pbig*.34+psm*.08)/365
    pr=rng.normal(.00525/365,.005/365**.5,(N,T)).astype(np.float32); pr[rng.random((N,T))<1/36525]-=.25
    me=(day%30.4375)>=27.4375; bo=np.zeros((N,T),np.float32); k=me.sum(); bo[:,me]=rng.choice(tl,(N,k))+.17*sdy/k*10; return dis,pr,bo,me
def mix(m,H,s,P,on=(1,1,1),zero=False):
    dis,pr,bo,me=P; r=TB+s*m; idle=1-s*H
    wd=.2*on[0]; idle=idle-wd; wp=np.clip(idle,0,.4*on[1]); rest=idle-wp; wb=np.where(me,np.clip(rest,0,.5*on[2]),0); short=min(float(np.quantile(idle,0.01)),0)
    f=1. if not zero else 0.
    r=r+wd*(dis-(1-f)*.02/365)+wp*(pr-(1-f)*.00525/365)+wb*(bo-np.where(me,(1-f)*.17*sdy/me.sum()*10,0)); return r,(wp.mean(),wb[:,me].mean(),short)
def solve(f,target,i,lo,hi):
    for _ in range(11):
        mid=(lo+hi)/2; v=f(mid)[i]; lo,hi=(mid,hi) if v<target else(lo,mid)
    return (lo+hi)/2
if __name__=='__main__':
    for harsh in(0,1):
        for plan in(.14,.10):
            m,H=world(plan,harsh); P=payers(1); nm=f"{'harsh' if harsh else 'plain'} plan {plan:.0%}"; full=score(TB+m); print(nm,'full MINT return, fall, losing years, 1-in-20 fall',full.round(1),'idle %.2f'%(1-H.mean()),flush=True)
            for lab,ex in(('bills',lambda s:0),('+funding',lambda s:.00525/365*(1-s*H)),('+funding+crash',lambda s:.00525/365*(1-s*H)+.005/365)):
                f=lambda s:score(TB+s*m+ex(s)); s=solve(f,5.,1,.02,1.); print('   fall 5%%: %-15s size %.2f return %.2f losing years %.1f'%((lab,s)+tuple(f(s)[[0,2]])),flush=True)
            for base in(1.,.6):
                B=score(TB+base*m); 
                for lab,on,z in(('D all three',(1,1,1),0),('disaster only',(1,0,0),0),('pair only',(0,1,0),0),('bond rule only',(0,0,1),0)):
                    f=lambda s:score(mix(m,H,s,P,on)[0]); s=solve(f,B[0],0,.2*base,1.3*base); q=f(s); w=mix(m,H,s,P,on)[1]; z0=score(mix(m,H,s,P,on,True)[0]) if on==(1,1,1) else q
                    print('   base %.2f %-15s MINT cut to %.3f: fall %+.1f%% losing years %+.1f | 1-in-20 fall %+.1f%% | used pair %.2f bond %.2f overdrawn %.2f'%(base,lab,s/base,(q[1]/B[1]-1)*100,q[2]-B[2],(q[3]/B[3]-1)*100,*w),'| payers pay nothing: return %.2f against %.2f'%(z0[0],B[0]) if on==(1,1,1) else '',flush=True)
            del m,H,P
