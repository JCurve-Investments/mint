"""added after the results: smallest order, inner falls of crash shares, transfer fee, lower limit both ways in training worlds"""
from lib import *
M=real(); I=targets(M,XR,'E1',{}); b=ex(M,I); O=b[4]; x=np.abs(O[(O[:,1]==0)&(np.abs(O[:,3])>1e-6),3]); on=won('2020-01-01')
for A in (1e4,5e4,1e5,1e6): print(f'account {A:.0f}: contract orders under 100 dollars {100*(x*A<100).mean():.0f}%, their share of turnover {100*x[x*A<100].sum()/x.sum():.1f}%')
rows=[]
for n,k in {'band .005':dict(band=.005),'band .01':dict(band=.01)}.items(): t=ex(M,I,**k); rows+=[judge(t[0],b[0],M.ir,n,a,t[2],b[2]) for a in WINS]
print(pd.DataFrame(rows).round(2).to_string())
for q in (0,.05,.1,.15):
    t=ex(M,I,crash=q)
    for a in WINS:
        o=won(a); r=t[0][o]; low=np.minimum(t[1][1:,14][o]-1,np.minimum(r,0)); print(f'crash {q} {a[:4]} closing fall {fall(r):.2f}, fall inside the day {eng.lowfall(r,low):.2f}, worst single day low {100*low.min():.2f}')
import scen
eng_ok=calendar(CAL); run.DT=DT; out=[]
for h in range(24):
    for w in scen.WORLDS:
        M,x=scen.make(w,h); I=targets(M,x,'E1',{}); ir=M.ir[S0:]
        def go(**k):
            t=ex(M,I,mult=x['mult'],ev=x['ev'],**k); r=t[0]; r=r-(x['hurt']-1)*np.diff(t[1][:,CO])/t[1][:-1,CI] if x['hurt'] is not None else r; return r[S0:],t[1][-1,13]
        (y,c0),(z,c1)=go(),go(zs=.02,P=dict(zd=.02)); u=(z-ir).std()/max((y-ir).std(),1e-9); out.append((w,h%4,w in scen.STRESS,cagr(z)-cagr(scaled(y,ir,u)),c0,c1))
d=pd.DataFrame(out,columns='w m s eq c0 c1'.split()); 
for s,g in d.groupby('s'): q=g.groupby('w').eq.mean(); print('stress' if s else 'ordinary','both ways 2%: ',round(q.mean(),3),'err',round(max(q.std()/len(q)**.5,g.groupby('m').eq.mean().std()/2),3),'closings',g.c0.mean(),g.c1.mean())
