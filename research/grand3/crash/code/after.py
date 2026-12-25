"""After the registered test: secondary test, controls, stress of the forms on the fresh sets."""
from port import *
from confirm import load_,leg,FORMS,base,tst
from strict import book
import evt2,capital,warnings;warnings.filterwarnings('ignore')
O={}
# secondary test: price move per dollar traded, set c at 8%
r=L('c');r['net']=np.asarray(r.raw-cost(r,'c'));r['impact']=np.log10((-r.own15).clip(lower=1e-4)/(r.vr15/96).clip(lower=1e-6));q=r[np.isfinite(r.impact)];z=q.impact.rank(pct=True)-.5;b,s=cl(q.net,np.c_[np.ones(len(q)),z],q.d);O['secondary']=dict(slope=100*b[1],se=100*s[1],n=len(q),t=b[1]/s[1]);print('secondary: slope of net % on price move per dollar, lowest to highest rank',O['secondary'],'low third',round(100*q.net[z<-1/6].mean(),2),'high third',round(100*q.net[z>1/6].mean(),2))
for k,s0 in(('c','2020-08-01'),('d','2020-08-01')):
    D={d:load_(k,d) for d in(.08,.12,.16)};rng=np.random.default_rng(1);R=base(D[.08]);B=sum(ser(x[0].ts,x[1]*x[2]) for x in R)[s0:]
    # control: the same slots given at random instead of to the nearest
    P=[]
    for i in range(10):
        r,c,o,cp=D[.08];rr=r.copy();u=rng.random((len(r),));rr['rnd']=np.ceil(u*r.live.values);px,xt,J=o['half'];z=book(rr,xt,.005,key='rnd');P.append(100*ser(rr.ts[z],.005*(px-c)[z])[s0:].sum()/(len(B)/365.25))
    A=[leg(D[.08],'half',.005,.10)];sA=ser(A[0][0].ts,.005*A[0][2])[s0:];y=len(B)/365.25;O[f'{k} random slots']=dict(mean=float(np.mean(P)),sd=float(np.std(P)),base=100*B.sum()/y,A=100*sA.sum()/y);print(k,'random slots',O[f'{k} random slots'])
    for f,legs in FORMS.items():
        if f=='base': continue
        F=[leg(D[d],e,w,cp_) for d,e,w,cp_ in legs]
        for lab,fn in(('1% worse price',lambda x:x[2]-.01),('2% worse price',lambda x:x[2]-.02),('gains cut at 10%',lambda x:np.minimum(x[2],.10)),('30% of winners missed',lambda x:np.where((x[2]>0)&(np.random.default_rng(3).random(len(x[2]))<.3),0,x[2])),('50% of winners missed',lambda x:np.where((x[2]>0)&(np.random.default_rng(3).random(len(x[2]))<.5),0,x[2])),('70% of winners missed',lambda x:np.where((x[2]>0)&(np.random.default_rng(3).random(len(x[2]))<.7),0,x[2])),('no fill when 5 or more fill in one minute',lambda x:np.where(x[0].groupby('ts').ts.transform('size').values>=5,0,x[2]))):
            s=sum(ser(x[0].ts,x[1]*fn(x)) for x in F)[s0:];g=tst(s);O[f'{k} {f} {lab}']=g;print(f"{k} {f} {lab:44s} {g['pts']:.2f} ({g['se']:.2f})")
    # episodes
    for f,legs in FORMS.items():
        F=base(D[.08]) if f=='base' else [leg(D[d],e,w,cp_) for d,e,w,cp_ in legs];s=sum(ser(x[0].ts,x[1]*x[2]) for x in F)[s0:];s=s[s!=0];e=s.groupby(np.cumsum(np.r_[True,np.diff(s.index)>np.timedelta64(3,'D')])).sum();print(k,f,'crash episodes',len(e),'share up',round((e>0).mean(),2),'largest share',round(e.max()/e.sum(),2),'worst % of account',round(100*e.min(),2),'median',round(100*e.median(),3));O[f'{k} {f} episodes']=dict(n=len(e),up=float((e>0).mean()),worst=100*e.min())
# no use of the future: scramble everything after t-1 and compare rank inputs and order price
S,Z,t0,a,b=evt2.load3('d','2021-05');br,_=evt2.gate_full('d','2021-05',t0,Z.shape[1]);rng=np.random.default_rng(0);bad=n=0
T=np.flatnonzero(br[a:b]>=.25)+a+2
for t in rng.choice(T,60):
    i=rng.integers(len(S));z=Z[i].copy();k0={q:v[t] for q,v in capital.keys(z,br).items()};P0=order(z,br,1)[0][t];z2=z.copy();z2[t:]=z2[t:]*rng.uniform(.5,1.5,z2[t:].shape);b2=br.copy();b2[t:]=rng.random(len(b2[t:]));P1=order(z2,b2,1)[0][t];k1={q:v[t] for q,v in capital.keys(z2,b2).items()};n+=1;bad+=not(np.array_equal([P0],[P1],equal_nan=True) and all(np.array_equal([k0[q]],[k1[q]],equal_nan=True) for q in k0))
print('orders and ranks changed by scrambling the future:',bad,'of',n);O['lookahead']=[bad,n]
json.dump(O,open(O3+'after.json','w'),indent=1,default=float)
