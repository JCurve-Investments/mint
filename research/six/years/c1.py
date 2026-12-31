from sim import *
from scipy.optimize import brentq
X=load(); W=World(X); inc=dict(dips=.10,carry=.10,merger=.10,float=.20); M=lambda **k:W.run(.23,.23,crash=.10,inc=inc,**k)
R=[]
for full in(False,True):
    a=stats(M(full=full)); r0=np.median(a['ret']); f0=np.median(a['fall']); g=lambda s:stats(W.run(s/2,s/2,full=full)); 
    def sol(fn,lo=.35,hi=.7):
        for _ in range(7):
            m=(lo+hi)/2; lo,hi=(m,hi) if fn(g(m)) else (lo,m)
        return (lo+hi)/2
    s1=sol(lambda z:np.median(z['ret'])<r0); s2=sol(lambda z:np.median(z['fall'])<f0)
    b=g(s1); e=g(s2)
    for n,z in(('MIX',a),(f'fused {s1:.2f} same return',b),(f'fused {s2:.2f} same fall',e)): R.append(dict(case='full' if full else 'central',form=n,**show(z)))
    L=lambda z:(z['y']<0).mean(1); d=L(a)-L(b); print('gain in chance',100*d.mean(),'sim error',100*d.std()/len(d)**.5)
    for n,k in dict(no_streams=dict(inc=dict(merger=.10,float=.20)),no_funds=dict(inc=dict(dips=.10,carry=.10)),no_crash=dict(crash=0.)).items():
        q=dict(crash=.10,inc=inc); q.update(k); R.append(dict(case='full' if full else 'central',form='MIX '+n,**show(stats(W.run(.23,.23,full=full,**q)))))
    R.append(dict(case='full' if full else 'central',form='yardstick fused .42 + shares .21',**show(stats(W.run(.21,.21,full=full,inc=dict(shares=.21))))))
D=pd.DataFrame(R).round(1); D.to_csv('out_mix_sim.csv',index=False); print(D.to_string())
# if the incomes are worth nothing / twice as much
import sim
for f in(0,.5,2,4):
    old=dict(VAL); [VAL.__setitem__(k,old[k]*f) for k in old]; z=stats(M()); print('income value x',f,{k:round(v,1) for k,v in show(z).items() if k in('ret','lose','fall','fall20')}); VAL.update(old)
