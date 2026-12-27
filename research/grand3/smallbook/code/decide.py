"""What decides: income of the event bids as a fixed number, the other unknowns, looser assumptions, time a record needs, attacks, past year."""
from book import *
d=draw();O={};B=len(d['mu']);full=lambda x:np.full(B,float(x));P=lambda r,a,b,c=2:round(float(((r[:,0]>=a)&(r[:,c]<b)).mean()),3)
def line(r): return dict(ret=round(float(np.median(r[:,0])),1),ret_90=[round(float(np.quantile(r[:,0],q)),1) for q in(.05,.95)],fall=round(float(np.median(r[:,2])),1),fall_at_cost=round(float(np.median(r[:,1])),1),fall_95=round(float(np.quantile(r[:,2],.95)),1),g30_5=P(r,30,5),g20_5=P(r,20,5),g15_5=P(r,15,5),g15_2=P(r,15,2),under1=round(float((r[:,2]<1).mean()),3),events=round(float(np.median(r[:,3]))),simple=round(float(np.median(r[:,5])),1))
GRID=[(w,p,e) for w in(0,.1,.2,.3,.4,.5,.6,.7,.8) for p in(0,.1) for e in(.05,.1,.15,.2,.25) if w+p+e<=1]
def best(dd,A,grid=GRID,goals=((30,5),(20,5),(15,2),(15,1)),**k):
    """best chance of every goal over the mixes (chosen and read on the same histories: flatters a little, so the no is safe)"""
    R=[(run(dd,A,w,p,e,0.,False,**k),(w,p,e)) for w,p,e in grid];return {f'{a}/{b}':max((P(r,a,b),m) for r,m in R) for a,b in goals}
which=sys.argv[1:]
if 'fixed' in which:
    F={}
    for A in(5000,10000,25000,50000):
        for E in(500,1000,2000,3000,4000,5000,7000,10000):
            dd=dict(d,E=full(E))
            for o in(False,True): F[f'{A} E={E} {"taken out" if o else "stays in"}']=best(dd,A,out=o);print(A,E,o,F[f'{A} E={E} {"taken out" if o else "stays in"}'],flush=True)
    O['event income fixed, best mix each time']=F
if 'loose' in which:
    G={}
    calm=dict(d,bad=np.zeros_like(d['bad']))
    for A in(5000,10000,25000):
        for n,dd,k,gr in(('as planned',d,{},GRID),('no extra bad week',calm,{},GRID),('no failures either',calm,dict(fail=False),GRID),('and half the account may stand at Kalshi',calm,dict(fail=False),GRID+[(w,p,e) for w in(0,.1,.2,.3,.5) for p in(0,.1) for e in(.35,.5)]),('and MINT earns 24',dict(calm,mu=full(24)),dict(fail=False),GRID)):
            for o in(False,True): G[f'{A} {n} {"taken out" if o else "stays in"}']=best(dd,A,gr,out=o,**k);print(A,n,o,G[f'{A} {n} {"taken out" if o else "stays in"}'],flush=True)
    O['looser assumptions']=G
S2=dict(w=.2,pot=.1,ev=.1,res=0.,mix=False)
if 'unknown' in which:
    H={}
    for nm,A,a,b,m in(('SMALL2 20/5',10000,20,5,S2),('SMALL2 15/5',10000,15,5,S2),('$5,000 20/5',5000,20,5,dict(w=.2,pot=.1,ev=.25,res=0.,mix=False)),('$25,000 15/5',25000,15,5,dict(w=.4,pot=.1,ev=.2,res=0.,mix=False))):
        for o in(False,True):
            r=run(d,A,**m,out=o);h=(r[:,0]>=a)&(r[:,2]<b);H[f'{nm} {"taken out" if o else "stays in"}']=dict(chance=round(float(h.mean()),3),**{k:[round(float(h[v>np.median(v)].mean()),2),round(float(h[v<=np.median(v)].mean()),2)] for k,v in(('event dollars',d['E']),('MINT mean',d['mu']),('crash orders',d['kc']),('thin orders',d['kt']))},no_failure=round(float(h[(r[:,2]<15)].mean()),2));print(nm,o,H[f'{nm} {"taken out" if o else "stays in"}'],flush=True)
    O['chance in the upper / lower half of each unknown']=H
if 'clock' in which:
    w=S['ev_5000']['2024-07':'2025-06'].resample('W').sum();sd=w.std();T={}
    for E in(1000,2000,4000):
        s=E/FULL;T[f'E={E}: error of the yearly figure']={f'{n} weeks':round(float(sd*s**.5*52/n**.5)) for n in(4,8,16,26,52)}
    for lo,hi in((2000,4000),(1000,3000),(0,2000),(1000,2000)):
        s=lambda E:max(E,300)/FULL;T[f'weeks to tell {hi} from {lo} (5% false alarm, 80% power)']=round(float(((1.645*s(lo)**.5+.84*s(hi)**.5)*sd*52/(hi-lo))**2),1)
    T['share of the assumed range at or above']={x:round(float((d['E']>=x).mean()),2) for x in(1000,2000,2500,3000,3500,4000)};O['clock']=T;print(json.dumps(T,indent=1))
if 'attack' in which:
    K={};nx={k:np.zeros_like(d[k]) for k in('fx','fk')}
    fk=nx['fk'].copy();fk[:,400]=True;fx=nx['fx'].copy();fx[:,400]=True;z=dict(d,**nx)
    C=[('as planned (failures by chance)',d,{}),('ten times as many bids to stand behind',d,dict(crowd=10.)),('no failure',z,{}),('event and coin income ends after one year',d,dict(stop=365)),('Kalshi fails in month 14, all cash there lost',dict(d,fk=fk,fx=nx['fx']),{}),('coin exchange fails in month 14',dict(d,fk=nx['fk'],fx=fx),{}),('costs double',d,dict(extra=1.)),('cancelled trades: half of the event profit gone',d,dict(evk=.5)),('fills a tenth (events and coins)',d,dict(evk=.1,potk=.1)),('MINT earns nothing',d,dict(muk=0.)),('event bids earn nothing',dict(d,E=full(1.)),{}),('all: income ends after a year, costs double, half cancelled, MINT nothing, Kalshi fails',dict(d,fk=fk),dict(stop=365,extra=1.,evk=.5,muk=0.))]
    for nm,A,m in(('SMALL2 $10,000',10000,S2),('best cell $10,000, 20% events',10000,dict(S2,ev=.2)),('$5,000, 25% events',5000,dict(w=.2,pot=.1,ev=.25,res=0.,mix=False)),('$25,000',25000,dict(w=.3,pot=.1,ev=.2,res=0.,mix=False))):
        for n,dd,k in C: K[f'{nm}: {n}']=dict(line(run(dd,A,**m,**k)),taken_out=line(run(dd,A,**m,out=True,**k)));q=K[f'{nm}: {n}'];print(nm,n,{x:q[x] for x in('ret','fall','fall_95','g30_5','g20_5','under1','events')},'| out',q['taken_out']['ret'],q['taken_out']['fall'],q['taken_out']['g20_5'],flush=True)
    O['attacks']=K
if 'size2' in which:
    V={}
    for A in(5000,10000,25000):
        for ev in(.05,.1,.2,.25):
            for n,k in(('old number of bids',{}),('ten times as many bids to stand behind',dict(crowd=10.))):
                for o in(False,True): V[f'{A} trend 20% pot 10% events {ev:.0%}, {n}, {"taken out" if o else "stays in"}']=q=line(run(d,A,.2,.1,ev,0.,False,out=o,**k));print(A,ev,n,o,{x:q[x] for x in('ret','fall','fall_95','g30_5','g20_5','g15_5','events')},flush=True)
    c10={}
    for A in(5000,10000,25000,50000):
        for o in(False,True): c10[f'{A} {"taken out" if o else "stays in"}']=best(d,A,out=o,crowd=10.);print(A,o,c10[f'{A} {"taken out" if o else "stays in"}'],flush=True)
    V['best chances if ten times as many bids']=c10;O['SMALL2 by event cash']=V
f=OUT+'decide.json'
try: D0=json.load(open(f))
except Exception: D0={}
D0|=json.loads(json.dumps(O,default=float));json.dump(D0,open(f,'w'),indent=1)
