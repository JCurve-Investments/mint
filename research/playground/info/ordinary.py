"""F1 and waiting in the laboratory's ordinary histories (generators 1, 2, and both without edge), in real Bitcoin, and in world D. Bitcoin half only, above cash, equal swing."""
from ana import *; from core import *; import gen,time
RU=dict(f1=dict(f1=1.),f1h=dict(f1=.5),f1d=dict(f1=2.),wait3=dict(wait=3),wait7=dict(wait=7),wait14=dict(wait=14))
def daily(p6,kw,s0,cash):
    W,V,TO=mint(p6,**kw); r=p6[1:]/p6[:-1]-1; y=.5*W[:-1]*(r-cash/4)-.5*TO[:-1]*(.0008+.02*np.nan_to_num(V[:-1],nan=.04)); n=len(y)//4*4; return y[:n].reshape(-1,4).sum(1)[s0:]
def rows(lab,Z):
    """Z rule -> [histories, days]"""
    o=[]; m=Z['mint']
    for k in Z:
        x=Z[k]; eq=x.mean(1)*36500*np.array([a.std()/max(b.std(),1e-9) for a,b in zip(m,x)])-m.mean(1)*36500; n=len(x)
        o.append(dict(world=lab,rule=k,own=round(x.mean()*36500,2),swing=round(100*x.std()*365**.5,2),equal_swing_gain=round(eq.mean(),2),error=round(eq.std()/max(n,1)**.5,2)))
    return o
out=[]; t=time.time(); N=400
for lab,g,e in(('laboratory 1, real blocks',1,1),('laboratory 2, model',2,1),('laboratory 1, no edge',1,0),('laboratory 2, no edge',2,0)):
    Z={k:[] for k in['mint',*RU]}
    for s in range(N):
        rng=np.random.default_rng([77,g,e,s]); o=gen.GEN[g](rng)
        if not e: o=gen.noedge(o,g,np.random.default_rng([78,g,s]),[79,g,s])
        p=np.r_[1.,np.exp(np.cumsum(o.r.ravel()))][::6]; c=np.r_[np.repeat(o.ir,4)]
        for k in Z: Z[k].append(daily(p,RU.get(k,{}),gen.W0,c))
    out+=rows(lab,{k:np.array(v) for k,v in Z.items()})
i0=(pd.Timestamp('2015-10-01')-base.RD[0]).days; j0=(pd.Timestamp('2020-01-01')-base.RD[0]).days; c=np.repeat(R.ir,4); Z={k:daily(P6,RU.get(k,{}),0,c) for k in['mint',*RU]}
for lab,a in(('real since October 2015',i0),('real since 2020',j0)):
    m=Z['mint'][a:]; n=len(m); rb=np.random.default_rng(3); ix=((rb.integers(0,n,(2000,n//91+1))[:,:,None]+np.arange(91))%n).reshape(2000,-1)[:,:n]
    for k in Z:
        x=Z[k][a:]; f=lambda x,m:(x.mean(-1)*m.std(-1)/x.std(-1)-m.mean(-1))*36500; out.append(dict(world=lab,rule=k,own=round(x.mean()*36500,2),swing=round(100*x.std()*365**.5,2),equal_swing_gain=round(float(f(x,m)),2),error=round(f(x[ix],m[ix]).std(),2)))
O=pd.DataFrame(out); O.to_csv('out/ordinary.csv',index=False); print(O.to_string()); print(time.time()-t)
D,B,_=load('D',.2); Gm,Fm=GF(D,D.mint); print('D: trend',Gm.mean(),'false',Fm.mean()); P,Q=GF(D,B[...,:-1].reshape(len(B),-1)); z=frontier(P,Q,[.9*Gm.mean()])[0]; print('frontier at 90%',saving(z[0],z[1],Gm,Fm)); L=[]
for k in RU: a,b=GF(D,D[k]); L.append(dict(rule=k,kept=a.mean()/Gm.mean(),false=b.mean(),saved=saving(a,b,Gm,Fm),eq=eqs(D,k,.2)))
print(pd.DataFrame(L).to_string())
for w,p in(('A',.2),('B',.2),('C',.2),('D',.2)): print(w,'mean days counted',load(w,p)[0].groupby('k').n.mean()@np.r_[p,(1-p)*FM])
