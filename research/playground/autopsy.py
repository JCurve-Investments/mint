"""Why the false-breakout market cost 10.4% a year and 33%. The academy's own 80 histories. python3 -B autopsy.py -> out/autopsy.json"""
from rules import *
import worlds2,itertools,json
HS=[(g,h) for g in(1,2) for h in range(40)]; DATA=[worlds2.make('false_breakouts',g,h) for g,h in HS]; F=np.array([M.ir[S0:] for M,_ in DATA]); O={}
def run_(sw,data=DATA): return np.array([one2(M,x,'6',sw,{})[0][S0:] for M,x in data])
def show(n,r,f=F): a=cagr(r); O[n]=dict(ret=round(a.mean(),2),err=round(a.std()/len(a)**.5,2),fall=round(float(np.median(fall(r))),1),swing=round(100*(r-f).std()*365**.5,1)); print(n,O[n])
B=run_({}); show('version 6',B); show('T-bills',F)
for n,s in dict(no_bitcoin=dict(nob=True),no_gold=dict(nog=True),no_costs=dict(mult=0.),no_brake=dict(brake=9.),no_200=dict(ma=False),neither=dict(brake=9.,ma=False),no_crash=dict(crash=0.),half_size=dict(tgt=.2)).items(): show(n,run_(s))
show('late',np.array([one2(M,x|dict(late=1),'6',{},{})[0][S0:] for M,x in DATA]))
# --- order-free split (Shapley) of the brake, 200-day rule and size by swing on the yearly return
P=['brake','ma','size']; val={}
for S in itertools.product((0,1),repeat=3):
    s={}; 
    if not S[0]: s['brake']=9.
    if not S[1]: s['ma']=False
    if not S[2]: s['tgt']=9.                                                             # full size .85 always
    val[S]=cagr(run_(s)).mean()
from math import factorial as f_
sh={}
for i,n in enumerate(P):
    t=0
    for S in val:
        if not S[i]: k=sum(S); u=list(S); u[i]=1; t+=f_(k)*f_(2-k)/f_(3)*(val[tuple(u)]-val[S])
    sh[n]=round(t,2)
O['full size .85, no protections']=round(val[(0,0,0)],2); O['protections, order-free']=sh; print(O['full size .85, no protections'],sh)
# --- anatomy of the trades of the four books: loss at entry, giving back, chances missed
T=[]; onr=[]; offr=[]
for M,x in DATA:
    p=M.p[::6][:-1]
    for h in range(4):
        q=p[h::4]; s=np.zeros(len(q)); s[30:]=q[30:]>q[:-30]; H=btc2(M)[0][h::4]; v=eng.evol(q); H=book2(q,np.r_[np.zeros(30),q[30:]/q[:-30]-1],v,v,roll(q,200),.4,365.,True,True,False,tup({})); r=np.r_[q[1:]/q[:-1]-1,0]; l=np.log1p(r); on=s>0; onr.append(l[S0:][on[S0:]].sum()); offr.append(l[S0:][~on[S0:]].sum())
        i=S0
        while i<len(q)-1:
            if H[i]>0:
                j=i
                while j<len(q)-1 and H[j]>0: j+=1
                z=np.r_[0,np.cumsum(.5*H[i:j]*r[i:j])]*100; pk=z.max(); c=100*.5*np.abs(np.diff(np.r_[0,H[i:j],0]))@(.0008+.02*v[i:j+1]); T.append((j-i,z[-1],pk,z[-1]-pk,c)); i=j
            i+=1
T=pd.DataFrame(T,columns='days net best giveback cost'.split()); T['net']-=T.cost; Y=len(DATA)*4*N3/365
O['trades']=dict(per_year=round(len(T)/Y,1),days_median=float(T.days.median()),won=round(100*(T.net>0).mean()),points_a_year=round(T.net.sum()/Y,2),never_rose_points=round(T.net[T.best<=.25].sum()/Y,2),rose_then_fell_points=round(T.net[(T.best>.25)&(T.net<0)].sum()/Y,2),winners_points=round(T.net[T.net>0].sum()/Y,2),best_open_profit=round(T.best.sum()/Y,2),given_back=round(T.giveback.sum()/Y,2),cost=round(T.cost.sum()/Y,2),share_never_rose=round(100*(T.best<=.25).mean()))
O['bitcoin log points a year, signal on / off']=[round(100*np.sum(onr)/Y),round(100*np.sum(offr)/Y)]; print(O['trades'],O['bitcoin log points a year, signal on / off'])
# --- does the loss come from false breakouts or from their clockwork? same falls and rises, other lengths
def cyc(up,dn,irregular,n=40,k=.016):
    """rises and falls whose size grows with the root of their length (the academy's: 16% in 18 days); irregular: lengths log-uniform over a factor 16 with the same mean"""
    R=[]; 
    for g in(1,2):
        for h in range(n//2):
            rng=np.random.default_rng([4242,up,dn,int(irregular),g,h]); o=gen.GEN[g](rng); x=dict(fund=np.full(DT,.03),mult=1.,late=0,bad=None,ev={},hurt=None); t=W0; q=True
            while t<LT:
                m=up if q else dn; d=max(int(round(np.exp(rng.uniform(np.log(m/4.7),np.log(m*3.4))) if irregular else rng.uniform(.65,1.35)*m)),1); y=.035*d**.5*rng.uniform(.75,1.25)*(1 if q else -1); e=min(t+d,LT); gen.force(o,t,e,y*(e-t)/d); t=e; q=not q
            gen.force(o,W0,LT,0.); worlds2.gold_paced(o,W0,LT); M=finish(o,x); M.fund=worlds2.funding(o,rng); R.append((one2(M,x,'6',{},{})[0][S0:],M.ir[S0:]))
    r=np.array([a for a,_ in R]); return round(cagr(r).mean(),1),round(cagr(r).std()/len(r)**.5,1),round(float(np.median(fall(r))),1)
O['cycle']={}
for up,dn in((5,4),(9,7),(18,13),(35,26),(70,52),(140,104),(280,208)):
    O['cycle'][f'{up}+{dn} days']=dict(regular=cyc(up,dn,False),irregular=cyc(up,dn,True)); print(up,dn,O['cycle'][f'{up}+{dn} days'],flush=True)
json.dump(O,open('out/autopsy.json','w'),indent=1)
