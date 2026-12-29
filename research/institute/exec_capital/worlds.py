"""training worlds only (bank 31001)"""
from lib import *; import scen,time
HN=int(sys.argv[1]); out=[]
def V(I): return {'band .02 centre':dict(band=.02,edge=0.),'band .02 edge':dict(band=.02,edge=1.),'band .05 centre':dict(band=.05,edge=0.),'band .05 edge':dict(band=.05,edge=1.),'slice 3 h':dict(ns=3),'confirm 1 day':dict(wb=conf(I.wb,4)),
 'crash 0':dict(crash=0.),'crash 5':dict(crash=.05),'crash 15':dict(crash=.15),'sweep 1%':dict(zs=.01),'sweep 2%':dict(zs=.02),'coins .25':dict(coins=.25),'coins .30':dict(coins=.30),'coins .45':dict(coins=.45),'gold contract +.5%':dict(GF=.9,gs=.005,P=dict(gfee=0.))}
def go(M,x,I,**k):
    r,L,S,H,O=ex(M,I,mult=x['mult'],ev=x['ev'],**k)
    if x['hurt'] is not None: r=r-(x['hurt']-1)*np.diff(L[:,CO])/L[:-1,CI]
    return r[S0:],S[S0:]
if __name__=='__main__':
    t=time.time()
    for h in range(HN):
        for w in scen.WORLDS:
            M,x=scen.make(w,h); I=targets(M,x,'E1',{}); b,S=go(M,x,I); ir=M.ir[S0:]; f=float(fall(b)); bs=(b-ir).std()
            for n,k in ({'E1':{}}|V(I)).items():
                r,Q=go(M,x,I,**k); u=(r-ir).std()/bs if bs>1e-9 else 1.; o=dict(world=w,h=h,mech=h%4,name=n,ret=cagr(r),fall=float(fall(r)),eq=cagr(r)-cagr(scaled(b,ir,u)),eqfall=cagr(r)-fallmatch(b,ir,float(fall(r))),saved=36500*(Q[:,7:14].sum(1).mean()-S[:,7:14].sum(1).mean()),stress=w in scen.STRESS); out.append(o)
        pd.DataFrame(out).to_csv('/tmp/bn1m/worlds.csv',index=False); print(h,time.time()-t,flush=True)
