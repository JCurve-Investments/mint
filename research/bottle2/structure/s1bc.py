"""S1b choice of the short contract against spot; S1c routing of a holding. usage dev|exam"""
from s1 import *
mode=sys.argv[1]; FEE=.0005
def roll(x,n=30): return (x.rolling(n,min_periods=int(.8*n)).mean().shift(1)*365).where(ok)
c30,u30=roll(C),roll(U); sp=R['sp']
def basis(c,choose,fee=FEE,sfee=.001):
    a,b=c30[c].values,u30[c].values; o=np.zeros(len(idx)); pos=0; w=ok[c].values&np.isfinite(sp[c].values); w0=w&np.isfinite(a)&np.isfinite(b); t=365*tb.values; rc,ru,rs=R['cm'][c].values,R['um'][c].values,sp[c].values; fc,fu=C[c].values,U[c].values
    for i in range(len(idx)):
        n=pos
        if not w0[i]: n=0
        else:
            k=(1 if a[i]>b[i] else 2) if choose else 2; best=a[i] if k==1 else b[i]; cur=(a[i] if pos==1 else b[i]) if pos else 0
            if pos==0: n=k if best>t[i]+.03 else 0
            elif choose and best>cur+.03: n=k
            if n and (a[i] if n==1 else b[i])<t[i]: n=0
        x=0.
        if n!=pos: x-=(fee+sfee) if (pos==0 or n==0) else 2*fee
        if n and w[i]: x+=rs[i]-(rc[i] if n==1 else ru[i])+(fc[i] if n==1 else fu[i])-t[i]/365
        o[i]=x; pos=n if w[i] else 0
    return pd.Series(np.where(w,o,np.nan),idx)
def route(c,side,fee=FEE,gap=.03):
    """saving against always the dollar contract, for a holding of size 1 (side +1 long, -1 short)"""
    g=(c30[c]-u30[c]).values*side; o=np.zeros(len(idx)); s=0; w=ok[c].values
    for i in range(len(idx)):
        n=s if w[i] and np.isfinite(g[i]) else 0
        if w[i] and np.isfinite(g[i]): n=1 if (s==0 and g[i]<-gap) else (0 if (s==1 and g[i]>gap) else s)
        x=-abs(n-s)*2*fee
        if n and w[i]: x+=side*((R['cm'][c].values[i]-R['um'][c].values[i])-Gp[c].values[i])
        o[i]=x; s=n
    return pd.Series(np.where(w,o,np.nan),idx)
cs=list(C.columns)
B1=pd.DataFrame({c:basis(c,True) for c in cs}); B0=pd.DataFrame({c:basis(c,False) for c in cs}); RL=pd.DataFrame({c:route(c,1) for c in cs}); RS=pd.DataFrame({c:route(c,-1) for c in cs})
for k,O in (('S1b choice of two',B1),('  dollar contract only',B0),('  DIFFERENCE',B1-B0),('S1c routing a long',RL),('S1c routing a short',RS)):
    for n,o in cell(O,mode).items(): b=book(o); print(f'{k:24s} {n:26s}',f(blk(b)),b.groupby(b.index.year).sum().mul(100).round(1).to_dict(),'weak',cond(b))
if mode=='exam':
    for c in('BTC','ETH'):
        for k,O in(('S1b diff',B1-B0),('route long',RL),('route short',RS)): print(c,k,f(blk(O[c])),O[c].groupby(idx.year).sum().mul(100).round(1).to_dict())
    h=LB.held.reindex(idx).fillna(0); print('MINT Bitcoin half: route long x its own weight',f(blk(RL.BTC*h),2),(RL.BTC*h).groupby(idx.year).sum().mul(100).round(2).to_dict(),'weak',cond(RL.BTC*h))
