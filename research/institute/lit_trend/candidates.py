"""Formulas of the ranked changes in METHODS.md. Each value at i uses prices up to i only. No market data here.
p: closes of one start hour (one a day). v: daily swing, half-life 20 days, as eng.evol."""
import numpy as np, pandas as pd
def ret(p): return np.r_[0., p[1:]/p[:-1]-1]
def evol(p, hl=20):
    r=ret(p); a=1-.5**(1/hl); o=np.full(len(p),np.nan); v=np.nan
    for i in range(1,len(p)): v=r[i]**2 if v!=v else (1-a)*v+a*r[i]**2; o[i]=v**.5
    return o
def y_e1(p,v,L):
    """present strength before the clip: move over L days in swings"""
    y=np.full(len(p),np.nan); y[L:]=(p[L:]/p[:-L]-1)/(v[L:]*L**.5); return y
def c1_z(p,v,L):
    """1: each day's move divided by the swing known the day before"""
    z=ret(p)/np.r_[np.nan,v[:-1]]; return (pd.Series(z).rolling(L).sum()/L**.5).values
def f_start(y): return np.where(y>0,(1+np.clip(y,0,1))/2,0.)
def c2_hold(p,y,slow=365):
    """2: fast down but the year still up (Correction): keep half instead of nothing"""
    s=np.zeros(len(p),bool); s[slow:]=p[slow:]>p[:-slow]; f=f_start(y); return np.where((y<=0)&s,.5,f)
def c3_macd(p,S,Lg):
    """3: published crossover signal; S, Lg give half-lives log(.5)/log(1-1/n)"""
    q=pd.Series(p); m=lambda n: q.ewm(alpha=1/n,adjust=True).mean(); a=(m(S)-m(Lg))/q.rolling(63).std(); return (a/a.rolling(252).std()).values
def c4_hump(y):
    """4: size falls again when the move is over sqrt(2) swings"""
    phi=lambda u:u*np.exp(-u*u/4); r=2**.5; return np.where(y>r,(1+phi(np.maximum(y,r))/phi(r))/2,f_start(y))
def ma(p,n): return pd.Series(p).rolling(n).mean().values
def c5_gold(p,v):
    """5: gentler start for gold; 37.5 days = squared weights of MA50-MA200 on past moves"""
    return (ma(p,50)/ma(p,200)-1)/(v*37.5**.5)
def c6_floor(v,n=500,q=.05):
    """6: swing never under its own low 5% point of the last n days"""
    return np.fmax(v,pd.Series(v).rolling(n,min_periods=100).quantile(q).values)
def c7_atten(v,n=2500):
    """7: 2-1.5q, q = rank of (swing / its long mean) among all readings so far; smoothed, divided by 1.25"""
    x=pd.Series(v)/pd.Series(v).rolling(n,min_periods=10).mean(); q=x.expanding(min_periods=100).rank(pct=True); return ((2-1.5*q).ewm(span=10).mean()/1.25).fillna(1.).values
def c8_brake(target,k=.15/.40): return k*target
if __name__=='__main__':
    g=np.random.default_rng(1); R=[]; ok=True
    fs={'E1 y':lambda p,v:y_e1(p,v,30),'1 z':lambda p,v:c1_z(p,v,30),'3 fast':lambda p,v:c3_macd(p,8,24),'3 mid':lambda p,v:c3_macd(p,16,48),'3 slow':lambda p,v:c3_macd(p,32,96),'5 gold':c5_gold,
        'f E1':lambda p,v:f_start(y_e1(p,v,30)),'f 1':lambda p,v:f_start(c1_z(p,v,30)),'f 2':lambda p,v:c2_hold(p,y_e1(p,v,30)),'f 4':lambda p,v:c4_hump(y_e1(p,v,30)),'6 floor/v':lambda p,v:c6_floor(v)/v,'7 mult':lambda p,v:c7_atten(v)}
    for k in range(60):
        h=np.zeros(4000); e=g.standard_normal(4000)
        for i in range(1,4000): h[i]=.97*h[i-1]+.12*e[i]
        p=100*np.exp(np.cumsum(.02*np.exp(h)*g.standard_normal(4000))); v=evol(p); row=[]
        for f in fs.values():
            a=np.asarray(f(p,v),float); row+= [np.nanmean(a[900:]),np.nanstd(a[900:])]
            if k<3: b=np.asarray(f(p[:3000],v[:3000]),float); ok&=np.allclose(a[900:3000],b[900:],equal_nan=True)
        R.append(row)
    R=np.array(R); m=R.mean(0); se=R.std(0,ddof=1)/60**.5
    for j,k in enumerate(fs): print(f'{k:10s} mean {m[2*j]:.3f} ({se[2*j]:.3f}) sd {m[2*j+1]:.3f} ({se[2*j+1]:.3f})')
    print('no later data used:',ok,'| brake, coins and gold:',c8_brake(.40),round(c8_brake(.12),3))
