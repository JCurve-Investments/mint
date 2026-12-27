"""Topic 1, cycle 3: what could spoil a fall floor."""
from com import *; from p1 import KG
@njit(cache=True)
def fl(X,cash,m,d,every,late,cost,const):
    """m x cushion, floor d under the high, checked every `every` days, acted on `late` days later; const>0: constant size"""
    B,N=X.shape; o=np.empty((B,5))
    for b in range(B):
        W=pk=1.; f=0.; k=const if const>0 else min(1.,m*d); sk=0.; q=np.zeros(N+late+1)-1; st=0
        for i in range(N):
            x=X[b,i]; kd=k*(1+cash+x)/(1+cash+k*x); W*=1+cash+k*x; pk=max(pk,W); f=max(f,1-W/pk); sk+=k; st+=k<.1
            if const>0: kn=const
            else:
                if i%every==0: q[i+late]=max(0.,min(1.,m*(1-(1-d)*pk/W)))
                kn=q[i] if q[i]>=0 else kd
            W-=cost*abs(kn-kd)*W; k=kn
        o[b]=np.array([W,f,sk/N,st/N,k])
    return o
M=real(); r=account(M,mint(M)); c=rf(M); v=(r-c).values; n=len(v); sw=v.std()*365**.5; CASH=.026/365; w_=mint(M); q=pd.Series(np.nan_to_num(np.hypot(.5*w_['wb'][::4]*btc_vol(M)[::4],.5*np.r_[0,w_['wg'][:-1]]*gold_vol(M))),M.days)[START:].values; q=q/q.mean(); B,N=6000,3650
def paths(L=91,mid=14.,sd=4.6,jump=None,seed=4):
    g=np.random.default_rng(seed); J=((g.integers(0,n,(B,N//L+1))[...,None]+np.arange(L))%n).reshape(B,-1)[:,:N]; lv=np.log1p(np.maximum(g.normal(mid,sd,B),-50)/100)/365+sw*sw/2/365-CASH; X=(v-v.mean()*q)[J]+lv[:,None]*q[J]
    if jump: X=X.copy(); X[g.random(X.shape)<jump[0]/365]-=jump[1]
    return X
rows=[]; O={}
for nm,X in(('planning',paths()),('21-day blocks',paths(L=21)),('income half as large',paths(mid=8.3)),('company loss of 12% at 1% a year',paths(jump=(.01,.12))),('Bitcoin -50% day at 1% a year',paths(jump=(.01,.21)))):
    C=[fl(X,CASH,0.,0.,1,0,.001,k) for k in KG]; bad=np.array([np.quantile(o[:,1],.95) for o in C]); mid=np.array([np.median(o[:,1]) for o in C]); W=np.array([np.median(o[:,0]) for o in C]); y=lambda w:100*(w**.1-1)
    for lab,(m,d,e,l) in {'10% floor, daily':(5.5,.10,1,0),'10% floor, weekly':(5.5,.10,7,0),'10% floor, monthly':(5.5,.10,30,0),'10% floor, daily, 2 days late':(5.5,.10,1,2),'15% floor, daily':(5.5,.15,1,0),'20% floor, daily':(5.5,.20,1,0)}.items():
        o=fl(X,CASH,m,d,e,l,.001,0.); g=np.arange(B)%20; b=np.quantile(o[:,1],.95); a=np.median(o[:,1]); kb=np.interp(b,bad,KG); ka=np.interp(a,mid,KG); D=[y(np.median(o[g==j,0]))-y(np.interp(np.interp(np.quantile(o[g==j,1],.95),[np.quantile(z[g==j,1],.95) for z in C],KG),KG,[np.median(z[g==j,0]) for z in C])) for j in range(20)]
        rows.append(dict(world=nm,rule=lab,ret=y(np.median(o[:,0])),low=y(np.quantile(o[:,0],.05)),high=y(np.quantile(o[:,0],.95)),fall=100*a,bad_fall=100*b,size=o[:,2].mean(),time_under_a_tenth=100*o[:,3].mean(),ends_under_a_tenth=100*np.mean(o[:,4]<.1),const_same_bad=kb,gain_same_bad=y(np.median(o[:,0]))-y(np.interp(kb,KG,W)),se=np.std(D,ddof=1)/20**.5,const_same_typical=ka,gain_same_typical=y(np.median(o[:,0]))-y(np.interp(ka,KG,W)),low_const=y(np.quantile(C[int(np.argmin(abs(KG-kb)))][:,0],.05)),high_const=y(np.quantile(C[int(np.argmin(abs(KG-kb)))][:,0],.95)),loses_to_const=100*np.mean(o[:,0]<C[int(np.argmin(abs(KG-kb)))][:,0])))
T=pd.DataFrame(rows); T.to_csv(OUT+'p1_floor_stress.csv',index=False,float_format='%.2f'); pd.set_option('display.width',260,'display.max_columns',30); print(T.round(1).to_string())
# the real ten years, floor rule against the constant with the same past fall (description)
cc=float(c.mean()); 
for a,b in(('2015-10-01','2025-06-30'),('2020-01-01','2025-06-26')):
    x=(r-c)[a:b].values[None]; C=np.array([fl(x,cc,0.,0.,1,0,.001,k)[0] for k in KG]); y=lambda w:100*(w**(365/x.shape[1])-1)
    for d in(.05,.10,.15): o=fl(x,cc,5.5,d,1,0,.001,0.)[0]; k=np.interp(o[1],C[:,1],KG); O[f'{a[:4]} floor {d}']=dict(ret=y(o[0]),fall=100*o[1],size=o[2],const=k,const_ret=y(np.interp(k,KG,C[:,0])))
print(json.dumps(clean(O),indent=0)); O['stress']=rows; save('p1c',O)
