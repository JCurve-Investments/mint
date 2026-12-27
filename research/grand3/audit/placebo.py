"""P1 shuffled time; P2 incomes that never die; P3 nothing there; P4 incomes that die (to -cost) or fade to nothing. Many-expert book, team formulas, team scaling."""
from attack import *
import json
R=np.random.default_rng(303);nsim=int(sys.argv[2]) if len(sys.argv)>2 else 300; O={}
g0=np.concatenate([z['g'],-z['g']],1);c0=3e-4*np.concatenate([z['t'],z['t']],1)
def run(E,D,L0):
    sd=E[:D].std(0);y=E/sd;w=tfroz(y,D);ff=y@w;
    if w.sum()==0: return None
    u=.10/np.sqrt(Y)/ff[:D].std();bb=(tbayes(y,D)*y).sum(1);RR=rules(ff,D)
    q={'FROZEN':ff,'BAYES':bb,**{k:RR[k]*ff for k in ('CUSUM (team KILL)','stop for good after a fall of 10%','stop after 10%, back when 90 days are up','mean of last 180 days above 0','mean of last 60 days above 0')}}
    return {k:(v[L0:].mean()*Y*u*100, v[L0:].std()*np.sqrt(Y)*u*100) for k,v in q.items()}
def blocks(): k=N//30+1;return (R.integers(0,N,k)[:,None]+np.arange(30)).ravel()[:N]%N
def summ(L):
    K=L[0].keys();return {k:dict(pts=round(float(np.mean([l[k][0] for l in L])),1),lo=round(float(np.quantile([l[k][0] for l in L],.05)),1),hi=round(float(np.quantile([l[k][0] for l in L],.95)),1)) for k in K}
# P1: order of 30-day blocks shuffled (the incomes' average over the whole five years stays)
L=[]
for r in range(nsim):
    p=np.concatenate([np.arange(i*30,min(N,i*30+30)) for i in R.permutation(int(np.ceil(N/30)))])
    v=run(E[p],D,L0); 
    if v: L.append(v)
dd=np.array([l['BAYES'][0]-l['FROZEN'][0] for l in L]);O['P1 shuffled time']=dict(**summ(L),diff=dict(mean=round(float(dd.mean()),1),lo=round(float(np.quantile(dd,.05)),1),hi=round(float(np.quantile(dd,.95)),1),share_above_16_8=round(float((dd>=16.8).mean()),3)));print('P1',json.dumps(O['P1 shuffled time']),flush=True)
# planted worlds: real block days without averages; net mean of the experts that were good in design, scaled

hy=np.array([str(q.year)+('a' if q.month<7 else 'b') for q in d]); DM=(sys.argv[3] if len(sys.argv)>3 else 'half')   # averages removed per half-year, so that slow life and death of the real incomes does not stay inside the blocks
g=z['g'].copy()
if DM=='half':
    for q in np.unique(hy): g[hy==q]-=g[hy==q].mean(0)
else: g-=g.mean(0)
t=z['t'];des=(z['g'][:D]-3e-4*t[:D]).mean(0);good=des>0
def sr_of(a):          # true Sharpe of FROZEN-like book for scale a
    m=np.where(good,a*des,0);sdv=(g-3e-4*(t-t.mean(0))).std(0);w=np.where(good,des/sdv,0);w/=w.sum();s=((g-3e-4*(t-t.mean(0)))/sdv@w).std();return (m/sdv@w)/s*np.sqrt(Y)
s1=sr_of(1.)
def world(S,kind):
    ix=blocks();gg=g[ix];tt=t[ix];mg=np.where(good,S/s1*des+3e-4*tt.mean(0),0)*np.ones((N,1))
    if kind=='dies to its costs': mg[L0:]=0
    if kind=='dies slowly over a year, from a year before': 
        f=np.clip((L0-np.arange(N))/365.,0,1)[:,None];mg=mg*f
    gg=gg+mg;return np.concatenate([gg-3e-4*tt,-gg-3e-4*tt],1)
for kind in ('lives','dies to its costs','dies slowly over a year, from a year before'):
    for S in (0,.5,1,2,3,5):
        if S==0 and kind!='lives': continue
        L=[v for v in (run(world(S,kind),D,L0) for _ in range(nsim)) if v];o=summ(L);k=f'{kind}, true Sharpe {S}';O[k]=o;print(k,len(L),{a:v['pts'] for a,v in o.items()},flush=True)
json.dump(O,open('out/placebo_'+DM+'.json','w'),indent=1)
