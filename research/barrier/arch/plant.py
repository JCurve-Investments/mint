"""planted proof on 60 TRAIN markets: real facts and holdings, returns with random common signs by 10-day blocks (no link left) + planted reward. learnt to 2010, judged 2011-16"""
from run import *; import time
P,K,S,C,M,F=pickle.load(open('/tmp/arch2.pkl','rb')); rng=np.random.default_rng(77); NW=int(sys.argv[1]) if len(sys.argv)>1 else 8
A={k:[m for m in P if S[m]=='A' and K[m]==k and len(P[m][:'2010'])>2000][:n] for k,n in(('share',20),('fund',20),('fut',20))}; NM=sum(A.values(),[])
SET={'a':dict(pull=np.inf),'b':{},'c':dict(z=1.64),'d':dict(eta=4.,etac=12.),'e':dict(pull=.1),'f':dict(a=.002,b=1/750)}; NAM=dict(zip('abcdef',ALLD))
def world(k,R,rng):
    sg=pd.Series(1.,pd.bdate_range('1980','2017')); sg[:]=np.repeat(rng.choice([-1,1],len(sg)//10+1),10)[:len(sg)]; O={}
    for i,m in enumerate(NM):
        D=P[m][:'2016-12-31'].copy(); s=D.u.ewm(halflife=60,min_periods=20).std().shift(1).bfill().values; u=(D.u-D.u.mean()).values*sg.reindex(D.index,method='ffill').values; on=D.h0.values>.01; sl=D.slow.values>.01; y=D.index.year.values
        g={'a':sl,'d':sl,'f':np.where(((y+i)//3)%2==0,sl,~sl),'b':on*np.where(((y+i)//4)%2==0,2.,0.),'c':on&(D.x4.values<-.15),'e':on&(D.own.values>.5)}[k]*1.
        if k=='a': g=g-.0
        D['u']=u+R/252**.5*s*g; D['xE']=D.E1*D.u-D.c*D.E1.diff().abs().fillna(0); O[m]=D
    return O
print('reward planted = yearly reward while the paying rule is in; gain in points a year at 10% swing, over E1 / over the frozen twin; spread over worlds')
for k in (sys.argv[2] if len(sys.argv)>2 else 'abcdef'):
    for R in(0.,.5,1.,2.):
        r=[];t=time.time()
        for w in range(NW):
            W=world(k,R,np.random.default_rng(1000*w+7)); W1=W
            L=Learner(NAM[k],W,K,SET[k]); q=[summ(panel(L,W,K,T('2010-12-31'),T('2011'),T('2017'),learn=l)[0])[:2] for l in(True,False)]; r.append((q[0][0],q[0][0]-q[1][0],q[0][0]/q[0][1]>1.8))
        r=np.array(r,float); print(f'{NAM[k]:14s} planted {R:3.1f}: gain {r[:,0].mean():+.2f} (spread {r[:,0].std(ddof=1):.2f}), over twin {r[:,1].mean():+.2f} ({r[:,1].std(ddof=1):.2f}), seen {r[:,2].mean()*100:.0f}% {time.time()-t:.0f}s',flush=True)
