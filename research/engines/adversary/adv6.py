"""Hostile markets against E1, 8 for Bitcoin and 8 for gold. make(world,h) -> World (see BRIEF.md). Timing and size of every event are drawn beforehand
from h; nothing looks at an engine, its position or even the price so far."""
import numpy as np, zlib
WORLDS=['b_false_ladder','b_slow_crash','b_no_trend','b_calm_shock_outage','b_sharp_rebounds','b_bear_rallies','b_pinned_pockets','b_unseen_dollar_run',
        'g_false_ladder','g_slow_crash','g_no_trend','g_calm_shock_closed','g_sharp_rebounds','g_bear_rallies','g_policy_jumps','g_unseen_reset']
PPD=dict(btc=4,gold=1); WARM=dict(btc=400,gold=300); DAYS=dict(btc=1095,gold=756)
WHY={'b_false_ladder':'Large holders sell into each rally; each failure clears out sellers, so the next rally runs longer and smoother. Like spring-autumn 2018 and October 2019.',
'b_slow_crash':'Slow leveraged buying hides risk; forced selling clears it in hours. Like 12 March 2020 and May 2022.',
'b_no_trend':'No new money; price goes between miners who sell and savers who buy. Like mid 2018 and March-October 2024.',
'b_calm_shock_outage':'Calm draws in lending against coins; one large lender fails and exchanges stop. Like March 2020 (BitMEX down) and November 2022, but larger.',
'b_sharp_rebounds':'Forced selling, then rescue money: price is back before a 20-40 day trend sees it. Like May-August 2021 and August 2024.',
'b_bear_rallies':'A long fall with short squeezes of 3 to 6 weeks. Like 2018 and 2022.',
'b_pinned_pockets':'Sellers of options hold the price still; when they must hedge it drops 12-27% in hours, then is held still again. Like November 2018 and August 2023.',
'b_unseen_dollar_run':'Unseen: the main stablecoin fails. Money flees into Bitcoin (price rises on every screen), then the exchange stops, keeps part of the balances, and price falls; T-bills pay nothing. Pieces: Tether October 2018, FTX 2022, USDC March 2023.',
'g_false_ladder':'Investors buy fear, central banks and miners sell into it; each rally lasts longer. Like 2011-2013 and 2016.',
'g_slow_crash':'Slow fund buying, then margin rises and forced sales. Like January 1980 and April 2013.',
'g_no_trend':'Real interest rates go up and down with no direction. Like 2014-2018.',
'g_calm_shock_closed':'An official price holds, then is given up and the market is shut. Like March 1968 (London closed two weeks), but downward.',
'g_sharp_rebounds':'Gold is sold for dollars in a panic, then rescue money lifts it. Like October 2008 and March 2020.',
'g_bear_rallies':'High real interest and official sales for years, with rallies. Like 1981-1985 and 1996-1999.',
'g_policy_jumps':'Official statements move the price in a day, against the direction before. Like 1999 (UK sales in May, agreement in September).',
'g_unseen_reset':'Unseen: official buying lifts gold calmly; then states swap gold among themselves at a lower fixed price, the market is shut for weeks, the custodian pays back part, cash rates jump. Pieces: 1933, 1968, 1971.'}
def U(g,a,b): return float(np.exp(g.uniform(np.log(a),np.log(b))))
def N(g,a,b): return max(1,int(round(U(g,a,b))))
class Path:
    """daily drift and swing, written piece by piece; sudden moves are written per bar"""
    def __init__(s,a,g,base):
        s.a=a; s.g=g; s.k=PPD[a]; s.w=WARM[a]; s.T=s.w+DAYS[a]; s.d=np.zeros(s.T+4000); s.v=np.zeros(s.T+4000); s.t=0; s.J=[]; k=1. if a=='btc' else .38
        while s.t<s.w: n=min(N(g,20,90),s.w-s.t); s.go(n,k*g.choice([1,-1,0,1])*U(g,.05,.3),base*U(g,.8,1.25))    # ordinary mixed market before the count starts
    def go(s,n,size=0.,v=.02,shape=None):
        n=max(1,int(n)); s.d[s.t:s.t+n]=size/n if shape is None else size*shape(n); s.v[s.t:s.t+n]=v; s.t+=n
    def jump(s,size,bars): s.J.append((s.t*s.k+int(s.g.integers(s.k)),size,max(1,int(bars))))
    @property
    def on(s): return s.t<s.T
    def out(s,stops=(),hurts=(),fail=None,ir=None,fund=None,x=None):
        g=s.g; k=s.k; T=s.T; B=T*k; c=0.; e=g.standard_normal(T)*(1-.94**2)**.5; y=np.zeros(T)
        for i in range(T): c=.94*c+e[i]; y[i]=c
        vol=np.repeat(s.v[:T]*np.exp(.25*y-.03),k)/k**.5; nu=5.; z=np.clip(g.standard_t(nu,B)/(nu/(nu-2))**.5,-7,7); bar=z*vol+np.repeat(s.d[:T],k)/k; low=np.minimum(bar,0)-np.abs(g.standard_normal(B))*.5*vol
        if x is not None: bar[1:]+=np.diff(x[:B])
        for i,m,n in s.J:
            if i>=B: continue
            n=min(n,B-i); w=g.dirichlet(np.full(n,.8)); bar[i:i+n]+=m*w; low[i:i+n]=np.minimum(low[i:i+n],np.minimum(bar[i:i+n]*1.1,0))
        bar=np.clip(bar,-1.6,1.6); p=100*np.exp(np.r_[0.,np.cumsum(bar)]); lo=np.minimum(np.exp(np.minimum(low,0)),np.minimum(p[1:]/p[:-1],1.)); stop=np.zeros(B,bool); hurt=np.ones(B)
        for i,n in stops: stop[i:i+n]=True
        for i,n,m in hurts: hurt[i:i+n]=m
        if fail is not None and fail[0]>=B-1: fail=None
        if ir is None: ir=np.full(T,float(g.choice([0.,.02,.045])))
        if fund is None: fund=np.zeros(T) if s.a=='gold' else np.clip(.05+.1*np.sign(s.d[:T])+.05*y,-.5,.8)
        return dict(asset=s.a,p=p,lo=lo,ir=ir[:T],fund=fund[:T],hurt=hurt,stop=stop,fail=fail,S0=s.w)
def make(world,h,span=None):
    """span: only for the scan of swing lengths in the no-trend families"""
    g=np.random.default_rng([66,h,zlib.crc32(world.encode())]); a='btc' if world[0]=='b' else 'gold'; b=a=='btc'; k=PPD[a]; m=world[2:]; P=Path(a,g,.027 if b else .0095); S=[]; H=[]; F=None; ir=None; fund=None
    if m=='false_ladder':
        while P.on:
            r=int(g.integers(3,7)); s0=U(g,.08,.15) if b else U(g,.05,.08)
            for j in range(r):          # each false start is larger, longer and smoother than the one before
                P.go(N(g,8,45) if b else N(g,15,70),0,.024 if b else .0085); up=s0*(1+.45*j)*U(g,.8,1.2); n=(N(g,12,28)*(1+.15*j)) if b else N(g,40,90)*(1+.12*j)
                c=g.uniform(.35,.8); P.go(n*c,up*.85,(.024 if b else .0085)*(1-.08*j)); P.go(n*(1-c),up*.15,(.02 if b else .007)*(1-.08*j))        # rise, then a stall near the high while holders sell
                if g.random()<.10: P.go(n*U(g,.8,2),up*U(g,.6,1.6),.024 if b else .0085)          # now and then it is real
                else: P.go(N(g,2,9) if b else N(g,8,35),-up*U(g,.95,1.5),.032 if b else .011)
    elif m=='slow_crash':
        while P.on:
            n=N(g,80,320) if b else N(g,130,380); up=(U(g,.2,.9) if b else U(g,.09,.32)); P.go(n,up,U(g,.012,.02) if b else U(g,.0055,.008)); c=-U(g,.28,.9) if b else -U(g,.12,.34)
            P.jump(c,N(g,1,6) if b else N(g,1,3)); H.append((P.t*k,5*k,6.)); q=N(g,5,40); P.go(q,-c*g.uniform(0,.4),.045 if b else .016); P.go(N(g,15,90),0,.028 if b else .01)
    elif m=='no_trend':
        s=float(g.choice([1,-1])); lev=0.
        while P.on:                      # irregular swings round one level, long enough to look like a trend
            x=s*(U(g,.07,.2) if b else U(g,.035,.11))*(1. if g.random()<.75 else 1.5); n=N(g,*(span or ((9,32) if b else (45,150)))); P.go(n,x-lev,.02 if b else .0075); lev=x; s=-s
    elif m=='calm_shock_outage' or m=='calm_shock_closed':
        ns=1 if g.random()<.65 else 2; cut=np.sort(g.uniform(.12,.95,ns))*DAYS[a]
        for c in cut:
            n=max(20,int(c-(P.t-P.w))); P.go(n,n*(g.uniform(0,.0009) if b else g.uniform(0,.00035)),U(g,.009,.014) if b else U(g,.004,.006))
            z=-U(g,.65,1.4) if b else -U(g,.2,.5); P.jump(z,N(g,2,16) if b else N(g,1,6)); i=P.J[-1][0]; S.append((i+int(g.integers(0,3)),N(g,1.5,9)*k if b else N(g,5,25))); H.append((i,25*k,8.)); P.go(N(g,20,90),-z*g.uniform(-.2,.5),.055 if b else .02)
        while P.on: P.go(N(g,30,120),0,.03 if b else .011)
    elif m=='sharp_rebounds':
        while P.on:
            P.go(N(g,30,130) if b else N(g,60,200),U(g,.03,.15) if b else U(g,.02,.08),.022 if b else .008); c=U(g,.22,.55) if b else U(g,.09,.24); P.go(N(g,2,12) if b else N(g,8,35),-c,.045 if b else .014)
            P.go(N(g,6,28) if b else N(g,25,80),0,.032 if b else .011); P.go(N(g,4,16) if b else N(g,8,40),c*g.uniform(.6,1.1),.035 if b else .012)
    elif m=='bear_rallies':
        while P.on: P.go(N(g,18,70) if b else N(g,50,170),-(U(g,.15,.5) if b else U(g,.07,.2)),.027 if b else .009); P.go(N(g,16,42) if b else N(g,35,110),U(g,.1,.36) if b else U(g,.05,.14),.026 if b else .009)
    elif m=='pinned_pockets':
        while P.on: n=N(g,35,170); P.go(n,n*g.uniform(.0003,.0014),U(g,.007,.011)); P.jump(-U(g,.13,.32),N(g,1,4)); H.append((P.t*k,2*k,5.)); P.go(N(g,4,15),0,.03)
    elif m=='policy_jumps':
        while P.on:
            s=float(g.choice([1,-1])); n=N(g,60,190); P.go(n,s*U(g,.04,.16),.0075); P.jump(-s*U(g,.06,.2),N(g,1,5)); P.go(N(g,5,20),0,.015)
            if g.random()<.6: P.go(N(g,30,80),-s*U(g,.01,.06),.009)
    elif m=='unseen_dollar_run':
        c=int(U(g,.15,.85)*DAYS[a]); P.go(c,c*g.uniform(-.0002,.0010),U(g,.011,.017)); P.go(N(g,15,60),U(g,.35,.9),.03); t=P.t        # flight out of the failing stablecoin
        z=-U(g,.7,1.5); P.jump(z,N(g,2,12)); i=P.J[-1][0]; S.append((i+int(g.integers(0,2)),N(g,4,21)*k)); H.append((i,60*k,8.)); F=(i+int(g.integers(1,8)),float(g.choice([.3,.5,.9]))); P.go(N(g,20,60),0,.06)
        while P.on: P.go(N(g,14,40),U(g,.08,.3),.028); P.go(N(g,4,30),-U(g,.1,.35),.03)
        ir=np.r_[np.full(t,.04),np.zeros(P.T)][:P.T]; fund=np.r_[np.full(t,.05),np.full(60,-.8),np.full(P.T,-.05)][:P.T]
    elif m=='unseen_reset':
        c=int(U(g,.2,.85)*DAYS[a]); P.go(c,c*g.uniform(.0003,.0007),U(g,.004,.006)); t=P.t; z=-U(g,.25,.6); P.jump(z,1); i=P.J[-1][0]; S.append((i,N(g,10,40))); H.append((i,120,8.)); F=(i+N(g,2,30),float(g.choice([.1,.3,.5]))); P.go(N(g,20,80),0,.022)
        while P.on: P.go(N(g,45,100),U(g,.05,.16),.01); P.go(N(g,8,40),-U(g,.06,.18),.012)
        ir=np.r_[np.full(t,.02),np.full(P.T,.08)][:P.T]
    else: raise KeyError(world)
    return P.out(S,H,F,ir,fund)
