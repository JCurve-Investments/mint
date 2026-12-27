"""4: is what the learner counts the same as what the account earns? Evidence = sum of P1's daily evidence for a full lesson (Best MINT rows; and version 6 rows). Pay = after-cost gain at equal swing of the same cut on version 6."""
from two import *
def evid(r,k):
    g,w,f,u,c,p=r; ge=g-w*f; A=max(ge.sum(),0)/(ge**2).sum(); now=(c[:,k]&(w>0)); w0=np.r_[0,w[:-1]]; bef=np.r_[False,now[:-1]]; co=np.where((w==0)|(w0==0),0,.5*u*np.abs(w*now-w0*bef)); x=-.5*ge*now-co; return 100*365*(x-A*x*ge).mean(),100*365*x.mean()
def go(r1,r6): return [(k,*evid(r1,k),*evid(r6,k),eq(lay(r6,np.where(r6[4][:,k],.5,1.)),r6[0]-r6[1]*r6[2])) for k in range(4)]
print('past, points a year: evidence Best MINT, plain money Best MINT, evidence version 6, plain money version 6, pay on version 6')
for z in go(R1,R6): print(L.CONDS[z[0]],np.round(z[1:],2))
O=[]
for b in 'ABC':
    for s in range(31000,31250):
        rng=np.random.default_rng([s,9]); r1,r6,h,*_=world(b,'none',s,pts=float(rng.normal(0,5)))
        O+=[(b,*z) for z in go(r1,r6)]
D=pd.DataFrame(O,columns='b k ev1 plain1 ev6 plain6 pay'.split()); out=[]
for b,d in D.groupby('b'):
    for x in ('ev1','plain1','ev6','plain6'): m=d[(d.pay.abs()>1)]; out.append(dict(b=b,measure=x,link=np.corrcoef(d[x],d.pay)[0,1],slope=np.polyfit(d[x],d.pay,1)[0],shift=(d.pay-d[x]).mean(),wrong_sign=(np.sign(m[x])!=np.sign(m.pay)).mean()))
T=pd.DataFrame(out).round(3); print(T.to_string()); T.to_csv(H2+'/out/aim.csv',index=False)
