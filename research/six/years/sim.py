from lib import *
class World:
    """N ten-year histories from the joint daily past, with the level of each income drawn once per history"""
    def __init__(s,X,N=20000,B=91,seed=1,years=10,win=False,sd=5.8,skew=1.):
        s.X=X; s.N=N; s.T=365*years; r=np.random.default_rng(seed); s.idx=blocks(r,N,s.T,len(X),B).astype(np.int32); s.z={k:r.standard_normal(N) for k in('btc','gold','crash','shares')+tuple(STREAM)+tuple(FUND)}
        L=len(X); w=np.minimum(np.minimum(np.arange(L)+1,np.arange(L)[::-1]+1),B).astype(float); s.wt=w/w.sum()  # how often a day is drawn: edge days of the record come up less, so means are taken with these weights
        s.c=calib(X,sd=sd); s.win=win; u=lambda q:r.random((N,s.T),dtype=np.float32)<q/365
        s.ev=dict(crash35=np.argwhere(u(.05)),x1=np.argwhere(u(.01)),x2=np.argwhere(u(.01)),xc=np.argwhere(u(.01)),k1=np.argwhere(u(.002)),k2=np.argwhere(u(.002)),**{f:np.argwhere(u(RARE[f][0])) for f in FUND})
    def level(s,k,known=False):
        c=s.c; z=0 if known else s.z.get(k,0)
        if k=='btc': return c['mb']+c['eb']*z
        if k=='gold': return c['mg']+c['eg']*z
        return (dict(VAL,shares=.3*SH,crash=0)[k]+VSD[k]*z)/100
    def shape(s,k):
        x=s.X['g_'+k if k in('btc','gold') else k].values; m=x@s.wt
        if s.win and k in('btc','gold'):                           # take the income off winning days instead of all days
            t=s.c['mb' if k=='btc' else 'mg']/365; p=x>0; return np.where(p,x*(1-(m-t)/(x[p]@s.wt[p])),x)-t
        return x-m
    def run(s,wb=.5,wg=.5,crash=0.,inc={},T=.04,known=False,full=False,rare=True,crashes=None,fails=None,fee=0.,both=None,days=None):
        """wb, wg: size of each half (fused MINT = .5, .5); crash: dollars kept for crash orders; inc: streams in units of 10% swing, funds in share of the account"""
        X=s.X; free=1-wb-wg-crash-sum(inc.get(f,0) for f in FUND)-inc.get('shares',0); idle=wb*X.idle_btc.values+wg*X.idle_gold.values
        d=wb*s.shape('btc')+wg*s.shape('gold')+(idle+1-wb-wg)*T/365; m=(wb*s.level('btc',known)+wg*s.level('gold',known))-fee
        for k,w in inc.items(): d=d+w*s.shape(k); m=m+w*s.level(k,known)
        if crash:
            x=X.crash.values; d=d+crash*10*(x*(.56/100/365)/(x@s.wt)-.56/100/365)-crash*T/365; m=m+crash*10*(.0056+ (0 if known else .0012*s.z['crash']))     # .30 a year after interest lost at 2.6%
        r=d[s.idx].astype(np.float32); r+=(np.broadcast_to(m,(s.N,))/365).astype(np.float32)[:,None]
        def hit(e,l): a=s.ev[e]; r[a[:,0],a[:,1]]=(1+r[a[:,0],a[:,1]])*(1-l)-1
        if rare:
            for f in FUND:
                if inc.get(f): hit(f,inc[f]*RARE[f][1])
        if full if crashes is None else crashes:
            a=s.ev['crash35']; hit('crash35',.35*wb*X.held_btc.values[s.idx[a[:,0],a[:,1]]]+.29*crash)
        if full if fails is None else fails:
            q=wb+wg
            for e,l in dict(x1=.17*q,x2=.17*q,xc=crash,k1=.22*q,k2=.22*q).items(): hit(e,l)
        return r
SH=16.
