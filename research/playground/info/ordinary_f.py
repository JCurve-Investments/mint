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
