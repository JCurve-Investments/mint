"""Return against fall: constant size, floor, both beliefs, 5.5 and 10 years; single changes; what 30% would need; chances."""
from sim import *; J2=json.load(open(OUT+'s2.json')); s9=J2['share of the rival']; W_['9']=dict(L=s9,cheap=s9); LS={k:np.array(v)/100 for k,v in J2['losses by event'].items()}
M=world(); S=shapes(M); F=(1,2,3,5,7.5,10); BEL=((12.,4.7),(14.,4.6)); O={}; B=3000
SG=np.round(np.arange(0,1.0001,.04),2); CG=(0,.04,.08,.10); GR=[(s,c) for c in CG for s in SG if .9*s+c<=1.0001]; full=lambda s,c,**k:dict(L=s,cheap=s,crash=c/.1)|k; DG=np.round(np.arange(.01,.3001,.01),2)
med=lambda o,c,q=.5:np.quantile(o[:,:,c],q,axis=1)
def best(fv,rv,t,ok=None):
    """highest return whose fall is under t, straight line between neighbours of one family"""
    i=np.argsort(fv); f,r=fv[i],rv[i]; return float(np.interp(t,f,r)) if t>=f[0] else np.nan
rows=[]
def frontier(tag,mid,sd,extra={},ex2={},**k):
    W=[full(s,c)|{a:b*(s if a!='one' else s) for a,b in extra.items()} for s,c in GR]; FW=[full(1,.1)|extra for _ in DG]; EL=np.zeros((len(W)+len(FW),9)); EL[:,8]=np.r_[[s*LS['L'][8] for s,_ in GR],[LS['5'][8]]*len(FW)]; o=run(S,W+FW,FL=[0]*len(W)+list(DG),EL=EL,B=B,mid=mid,sd=sd,**k); n=len(W); R={}
    for h,(cr,cf) in(('5.5 years',(0,1)),('10 years',(2,3))):
        ret,fm,f20=med(o,cr),med(o,cf),med(o,cf,.95); lo,hi=med(o,cr,.05),med(o,cr,.95)
        for judged,fv in(('typical fall',fm),('1-in-20 fall',f20)):
            for t in F:
                z=[]
                for c in CG:
                    if 23*c>t+1e-9: continue
                    j=[i for i,g in enumerate(GR) if g[1]==c]; z.append((best(fv[j],ret[j],t),c,best(fv[j],np.array([GR[i][0] for i in j]),t),j))
                z=[q for q in z if q[0]==q[0]]; a=max(z,key=lambda q:q[0]) if z else (np.nan,np.nan,np.nan,None); j=a[3]; fl=slice(n,None); fd=fv[fl]; dd=best(fd,DG,t) if t>=fd.min() else np.nan
                rows.append(dict(case=tag,belief=mid,horizon=h,judged_by=judged,target=t,constant_return=a[0],constant_low=best(fv[j],lo[j],t) if j else np.nan,constant_high=best(fv[j],hi[j],t) if j else np.nan,trend_share=100*a[2],crash_dollars=100*a[1],constant_1in20_fall=best(fv[j],f20[j],t) if j else np.nan,floor_return=best(fd,ret[fl],t) if t<=fd.max() else np.nan,floor_low=best(fd,lo[fl],t) if t<=fd.max() else np.nan,floor_high=best(fd,hi[fl],t) if t<=fd.max() else np.nan,floor_distance=100*dd,floor_1in20_fall=best(fd,f20[fl],t) if t<=fd.max() else np.nan)); R[h,judged,t]=rows[-1]
    return R
for mid,sd in BEL:
    frontier('base',mid,sd); frontier('floor steers the trend only, crash dollars stand',mid,sd,part=True); frontier('base with doubts (falls count the -50% day)',mid,sd,doubts=True)
one=lambda tag,extra={},**k:frontier(tag,12.,4.7,extra,**k)
one('crash orders 1 instead of .5',crash=1.); one('crash orders 0',crash=0.); one('new contracts .25% each, half level',dict(sh=1,one=-.13),shl=.45); one('new contracts .25% each, full level',dict(sh=1,one=-.13),shl=.9); one('new contracts .5% each, full level',dict(sh=2,one=-.26),shl=.9); one('200-day rule keeps the MINT level',mode='same')
for sr in(.35,.5,.75,1.,1.5): one(f'an unlinked income of Sharpe {sr:g}, swing half of the trend (6.5)',dict(new=1),new=(sr,6.5))
Q=pd.DataFrame(rows); Q.to_csv(OUT+'frontier.csv',index=False,float_format='%.2f'); pd.set_option('display.width',250,'display.max_rows',500,'display.max_columns',30); q=Q[(Q.case.str.startswith('base'))]; print(q.round(1).to_string())
q=Q[(Q.belief==12)&(Q.judged_by=='typical fall')&(Q.horizon=='5.5 years')]; print(q.pivot(index='case',columns='target',values='constant_return').round(1).to_string()); print(q.pivot(index='case',columns='target',values='floor_return').round(1).to_string())
# what 30% needs: the whole account keeps its daily shape; its reward for risk and size are free
x=S.X[1]; rngs=[]; h=2008
def need(target_fall,ret=30.,years=5.5,shape=True):
    """Sharpe above T-bills and swing that give middle return 30 and middle fall target, by simulation with blocks of candidate 5's days"""
    n=int(years*365.0) if years!=5.5 else 2008; e=x.e[2]-x.e[2].mean(); e=e/e.std(); q_=x.q[2]/x.q[2].mean(); ix=cb(len(e),1500,seed=4)[:, :]; reps=-(-n//ix.shape[1]); ix=np.concatenate([cb(len(e),1500,seed=4+i) for i in range(reps)],1)[:,:n]; Z=e[ix] if shape else np.random.default_rng(1).standard_normal(ix.shape); qq=q_[ix] if shape else 1.; c=x.ir[ix]
    def f(sr,sw): y=c+sw/100/365**.5*Z+sr*sw/36500*qq; return np.median(cagr(y)),np.median(fall(y))
    lo,hi=.2,30.
    for _ in range(22):
        sr=(lo*hi)**.5; a,b=.2,80.
        for _ in range(16):
            sw=(a*b)**.5
            if f(sr,sw)[1]<target_fall: a=sw
            else: b=sw
        if f(sr,(a*b)**.5)[0]<ret: lo=sr
        else: hi=sr
    return (lo*hi)**.5,(a*b)**.5
for t in(1,5,10): 
    for y in(5.5,10): O[f'30% with a typical fall of {t} over {y} years: Sharpe, swing']=need(t,years=y); 
    O[f'same, evenly spread days, 5.5 years, fall {t}']=need(t,shape=False); print(t,O[f'30% with a typical fall of {t} over 5.5 years: Sharpe, swing'],O[f'30% with a typical fall of {t} over 10 years: Sharpe, swing'],O[f'same, evenly spread days, 5.5 years, fall {t}'])
# planned Sharpe of candidates
for mid,sd in BEL:
    rng=np.random.default_rng(1); X,ir=draw(S,rng,1500,2008,mid=mid,sd=0.)
    for n in('2','3','5','6','8','9'): w=vec(W_[n]); y=np.tensordot(w.astype('f4'),X,1); O[f'planned Sharpe {n} at {mid:.0f}']=[float(np.median(y.mean(1)/y.std(1)*365**.5)),float(np.median(y.std(1))*36500**.5*10**.5/10**.5*1.) if False else float(100*np.median(y.std(1))*365**.5)]; print(NAMES[n],mid,O[f'planned Sharpe {n} at {mid:.0f}'])
# chances over 5.5 years
C=[('1',0),('2',0),('3',0),('3b',0),('4',0),('5',0),('6',0),('5',.10),('5',.15),('8',0),('9',0)]; EL=np.array([LS[n] for n,_ in C]); ch=[]
for mid,sd in BEL:
    for tag,k in(('no failures, no doubts',{}),('companies may fail',dict(fail=True)),('companies may fail, all doubts',dict(fail=True,doubts=True))):
        o=run(S,[W_[n] for n,_ in C],FL=[f for _,f in C],EL=EL,B=20000,N=2008,n5=2007,mid=mid,sd=sd,**k)
        for (n,f),q in zip(C,o): r,d=q[:,0],q[:,1]; ch.append(dict(belief=mid,case=tag,candidate=NAMES[n]+(f' in a {100*f:.0f}% floor' if f else ''),ret=np.median(r),lo=np.quantile(r,.05),hi=np.quantile(r,.95),typical_fall=np.median(d),fall_1in20=np.quantile(d,.95),**{f'p{a}_{b}':100*((r>=a)&(d<=b)).mean() for a,b in((30,1),(20,10),(15,10),(10,5))},p_loss=100*(r<0).mean(),p_fall_over_30=100*(d>30).mean()))
C=pd.DataFrame(ch); C.to_csv(OUT+'chances.csv',index=False,float_format='%.2f'); print(C.round(1).to_string()); save('s4',O)
