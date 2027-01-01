"""T5s book against E1 and plain trend: what is left (shown)."""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('t5s.py').read().split("for n,z in T.items():")[0])
t=sum(np.sign(p/p.shift(k)-1) for k in(20,60,120))/3; tr=((t*(.4/365**.5)/r.B.rolling(60).std()).clip(-1,1)).shift(1)*ret
def alpha(cost,z,lag=0):
    k=(W1.shift(lag)/2).clip(-1,1).rolling(5).mean(); pos=(k*(.4/365**.5)/r.B.rolling(60).std()).clip(-1,1); g=pos.shift(1)*ret-cost*1e-4*pos.diff().abs().shift(1)-1e-4*pos.shift(1).abs()
    d=pd.DataFrame(dict(g=g,e=(B.e1-B.tb),t=tr,b=ret)); d=d[z].dropna(); f=lambda q:np.linalg.lstsq(np.c_[np.ones(len(q)),q[:,1:]],q[:,0],rcond=None)[0][0]*36500; v=d.values; n=len(v); o=[f(v[((rng.integers(0,n,n//60+1)[:,None]+np.arange(60)).ravel()[:n])%n]) for _ in range(1000)]; return f(v),np.std(o),d.g.mean()/d.g.std()*365**.5,d.g.std()*365**50**0*365**-.5*365**.5
for n,z in(('2015-18',slice('2015-10','2018')),('2019-25',slice('2019',None))):
    for c_,l in((5,0),(10,0),(5,1),(5,2)): a=alpha(c_,z,l); print(n,f'cost {c_} bp, {l} more days late: Sharpe {a[2]:.2f}; left after E1, 20/60/120-day trend and holding: {a[0]:+.1f} ({a[1]:.1f}) points a year')
