from sim2 import *
import time
def one(tag,surf,R,plans,n=4000,bear=.45,volup=0.,scen=(.2,),forms=(('F1',0),('PUT0',365)),grid=(.05,.1,.2,.3,.45)):
    setn(n); M=pickle.load(open(surf,'rb')); ex,sw,_=base(R); X=sf.state(ex); S=J.share(); ev=np.argwhere(np.random.default_rng(77).random((n,D),dtype=np.float32)<1/3650); En={k:eng(M,ex,*k,X=X,volup=volup) for k in forms}
    for p in plans:
        E=prepare(p,S,ev,bear=bear); b=baseline(E[1])
        for k,(e,l) in En.items():
            d=judge(E[1],mat(e,S,sw,l[.2],ev),b[1],b[0],grid); print(tag,'MINT',p,k[0],'net reward %.2f size %.2f mint %.2f: fall %+.1f%% years %+.1f'%(stats(e,sw)[0],d['s'],d['m'],d['fall'],d['lose']),flush=True)
        del E
L='/tmp/optfull/surf_2017.pkl'; E_='/tmp/optfull/surf_2008.pkl'
one('main .37, 8000',L,.37,(.10,.12,.14),8000); one('.37 bear link .6',L,.37,(.10,),bear=.6); one('.37 no vol... +20 points after the crash',L,.37,(.10,),volup=.2); one('.37 early prices',E_,.37,(.10,))
one('.42',L,.42,(.10,.12)); one('.42 early',E_,.42,(.10,))
