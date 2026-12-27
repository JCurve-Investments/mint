"""Part 2, cycle 2 and stress: S-C2, losses and margin of the stacked designs in the scenarios of falls/."""
from p2 import *; O={}
def sc2(M,cr=.5,ca=3.): v=dict(K.VARIANTS['broker'])|dict(gold_side=.0002,gold_fee=0.); L=K.ledger(M,m2['wb'],m2['wg'],v); gn=.5*pd.Series(np.r_[0,m2['wg'][:-1]],M.days); r=pd.Series(np.maximum(M.ir,0),M.days); return (L.total+gn*(r-(r+.0025/365)-.003/365)).reindex(D)+level(xK,cr)+.20*level(xC,ca),L
for F,M in(('funding 3%',M3),('real funding',MA)):
    b_=K.ledger(M,m2['wb'],m2['wg'],'best').total.reindex(D); x,L=sc2(M); O[F]=dict(m=metrics(x,TB),vs_same_costs=versus(x,b_),since2022=versus(x['2022':],b_['2022':],fall=False),points_if={'all incomes 0':36500*float((sc2(M,0,0)[0]-b_).mean()),'crash 0':36500*float((sc2(M,0,3)[0]-b_).mean()),'insurance 0':36500*float((sc2(M,.5,0)[0]-b_).mean()),'top':36500*float((sc2(M,1,6)[0]-b_).mean())}); print(F,clean(O[F]))
# ---------- losses. holdings: share of the account
w=pd.Series(m2['wb'][::4],M3.days).reindex(D); g=pd.Series(np.r_[0,m2['wg'][:-1]],M3.days).reindex(D); op=(xR-xR.round(7).mode()[0]).abs()>3e-7
def H(nm,w,g):
    z=dict(coin=0.,perp=0.,cash=0.,crash=0.,cme=0.,gold=.5*g,res=0.,ins=0.,buf=0.,other=0.)
    if nm in('S-A','S-B'): z|=dict(coin=.375,perp=.5*w-.375,cash=.025,crash=.10,res=.35 if nm=='S-A' else .15,ins=0. if nm=='S-A' else .2,buf=.15)
    elif nm=='MINT + 200-day, best costs': z|=dict(coin=.375,perp=.5*w-.375,cash=.025)
    elif nm=='MINT + 200-day as recorded': z|=dict(coin=.375,perp=.5*w-.375,cash=.125)
    elif nm=='GROWTH as recorded': z|=dict(coin=.3375,perp=.45*w-.3375,cash=.1125,crash=.10,gold=.45*g)
    elif nm=='S-C': z|=dict(cme=.5*w,crash=.10,ins=.2,res=.25,buf=.45)
    elif nm=='S-C2': z|=dict(cme=0.,other=.5*w,crash=.10,ins=.2,buf=.15)
    return z
cl=lambda x:min(max(1+1.2*x,.05)/.88-1,0)                                                 # filled crash orders, as in falls/c6
def S(z,o=1.):
    ex=z['coin']+z['cash']+z['crash']; B=lambda q,adl=None:(z['coin']+z['cme']+z['other']+np.maximum(z['perp'],0))*q+np.minimum(z['perp'],0)*(q if adl is None else max(q,adl))
    s={}; s['Bitcoin -50% in a day, short leg lost']=B(-.5,-.25)+z['crash']*cl(-.5); s['same, short leg kept']=B(-.5)+z['crash']*cl(-.5); s['Bitcoin -40% and gold -15%']=B(-.4)+z['crash']*cl(-.4)-.15*z['gold']; s['all three: that, and insurance fund -30%']=s['Bitcoin -40% and gold -15%']-.3*z['ins']; s['insurance fund -30%']=-.3*z['ins']
    s['dollar token at .88']=-.12*np.minimum(z['cash']+np.maximum(-z['perp'],0),max(z['cash'],1e-9)*1. )-.12*z['crash']
    left=np.maximum(ex+(z['coin']+np.maximum(z['perp'],0))*(-.5)+np.minimum(z['perp'],0)*(-.25)+z['crash']*cl(-.5),0); s['exchange fails with nothing back, quiet day']=-ex*np.ones_like(z['perp'],float); s['exchange fails on the day of the -50%']=s['Bitcoin -50% in a day, short leg lost']-left
    s['gold futures broker fails, buffer lost']=-z['buf']*np.ones_like(z['perp'],float); return s
R_={}; NM=['MINT + 200-day as recorded','MINT + 200-day, best costs','GROWTH as recorded','S-A','S-B','S-C','S-C2']
for nm in NM:
    a=S(H(nm,w.values,g.values)); l=[S(H(nm,np.array([x]),np.array([.85]))) for x in(0.,.85)]
    for k_ in a: v=np.broadcast_to(a[k_],w.shape); lv=[float(np.ravel(q[k_])[0]) for q in l]; R_.setdefault(k_,{})[nm]=[100*float(min(v.min(),*lv)),100*float(np.mean(v))]
O['losses, worst and average day, % of account']=R_; print(pd.DataFrame({k_:{n:f'{v[0]:.1f} ({v[1]:.1f})' for n,v in d.items()} for k_,d in R_.items()}).T.to_string())
# ---------- margin left, plain arithmetic at the largest holdings
def gold_buf(buf,q,mm=.10): n=.425; left=buf+n*q; need=mm*n*(1+q); return dict(left=left,needed=need,spare=left-need)
mg={}
mg['gold futures, buffer .15']={f'gold {int(100*q)}%, margin {int(100*mm)}%':gold_buf(.15,q,mm) for q in(-.10,-.15,-.20,-.25) for mm in(.05,.10,.20)}
f=lambda q,mm:dict(left=.45+.425*q[0]+.425*q[1],needed=mm*.425*(1+q[0])+.10*.425*(1+q[1])); mg['S-C, buffer .45 (Bitcoin and gold futures)']={f'Bitcoin {int(100*q[0])}%, gold {int(100*q[1])}%, Bitcoin margin {int(100*mm)}%':(lambda z:z|dict(spare=z['left']-z['needed']))(f(q,mm)) for q in((-.4,-.15),(-.5,0.)) for mm in(.35,.5,1.)}
def exch(wb,q,crash_filled,mm=.05,hair=1.):
    P=.5*wb-.375; coin=.375*(1+q); usd=.025+P*q+(0. if crash_filled else .10); cb=.10*(1+q*1.2)/.88 if crash_filled else 0.; eq=hair*(coin+max(cb,0))+usd; need=mm*abs(P)*(1+q)+mm*max(-usd,0); return dict(dollars=usd,equity=eq,needed=need,spare=eq-need)
mg['exchange, S-A and S-B']={f'trend {wb}, Bitcoin {int(100*q):+d}%, crash orders {"filled" if c else "resting"}, coins count {int(100*h)}%':exch(wb,q,c,hair=h) for wb,q,c in((0.,.3,False),(0.,.6,False),(0.,1.,False),(.85,-.5,True),(0.,-.5,True),(.85,-.7,True)) for h in(1.,.8)}
O['margin']=mg; [print(a,'\n   ','\n    '.join(f'{x} {clean(y)}' for x,y in b_.items())) for a,b_ in mg.items()]
# history: gold buffer refilled monthly; plain loop
gp=pd.Series(M3.pg,M3.days).pct_change().fillna(0).reindex(D); low=9.; 
for (y,m_),i in pd.Series(range(len(D)),D).groupby([D.year,D.month]):
    bf=.15
    for j in i: bf+=.5*g.iloc[j]*gp.iloc[j]; low=min(low,bf-.10*.5*g.iloc[j]); 
O['gold buffer: smallest spare in the record, refilled monthly']=low; print('gold buffer smallest spare',low)
O['exchange money']={n:float(np.mean(H(n,.3,.5)['coin']+H(n,.3,.5)['cash']+H(n,.3,.5)['crash'])) for n in NM}; O['shares at largest']=dict(gold=float(.5*g.max()),bitcoin=float(.5*w.max()),coins_broker_plus=float((.5*w).max())); print(O['exchange money'],O['shares at largest'])
save('p2b',O)
