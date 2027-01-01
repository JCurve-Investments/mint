"""what perfect knowledge of the paying rule would gain in the planted worlds"""
import sys; sys.argv=['plant.py','1','']
from plant import *
for k in 'abcdef':
    o=[]
    for R in(1.,2.):
        r=[]
        for w in range(6):
            W=world(k,R,np.random.default_rng(1000*w+7)); HS={}
            for i,m in enumerate(W):
                D=W[m]; on=D.h0.values>.01; sl=D.slow.values>.01; y=D.index.year.values
                HS[m]={'a':D.slow.values,'d':D.slow.values,'f':np.where(((y+i)//3)%2==0,D.slow.values,np.where(sl,0,D.w0.values)),'b':D.E1.values*(((y+i)//4)%2==0),'c':D.E1.values*(D.x4.values<-.15),'e':D.E1.values*(D.own.values>.5)}[k]
            r.append(summ(panel(None,W,K,T('2010-12-31'),T('2011'),T('2017'),H0=HS)[0])[0])
        o.append(f'R {R}: {np.mean(r):+.2f}')
    print(NAM[k],'told the truth gains',o,flush=True)
