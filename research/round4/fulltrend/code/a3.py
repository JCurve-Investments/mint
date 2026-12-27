"""200-day rule on Bitcoin inside the account: smaller size against timing, skill-free copies, episodes."""
from base4 import *; from base4 import _pl; O={}
M=world(.03); p=M.p6[:-1]; n=len(p); DY=M.n; T_=rate(M)
PRE=[]
for h in range(4):
    q=p[h::4]; v=ewsd(np.r_[np.nan,q[1:]/q[:-1]-1]); m=pd.Series(q).rolling(200).mean().values; s=np.zeros(len(q)); s[30:]=q[30:]>q[:-30]; PRE.append((q,s,v,np.where(np.isnan(m),False,q<m),m))
def hold(low4,half=.5):
    X=np.zeros((4,n))
    for h in range(4): w,_=FB._bk(PRE[h][0],PRE[h][1],PRE[h][2],np.asarray(low4[h],bool),.2,.85,.15,.5,half,True); X[h]=np.repeat(np.r_[0.,w],4)[4-h:][:n]
    return X.mean(0)
low=[x[3] for x in PRE]; w0,w2=W(M,ma=False),W(M); assert np.abs(hold(low)-w2).max()<1e-12
IX=lambda a,z: slice(4*(pd.Timestamp(a)-M.days[0]).days,4*((pd.Timestamp(z)-M.days[0]).days+1))
WIN={'Oct 2015 to Jun 2025':(LG,'2025-06-30'),'Oct 2015 to Dec 2019':(LG,'2019-12-31'),'Jan 2020 to Jun 2025':(A,Z),'Jan 2022 to Jun 2025':('2022-01-01',Z)}
R=lambda w,**k: ret(go(M,w,crash=0.,**k)); r0,r2=R(w0),R(w2)
def vals(w,r,a,z,full=False):
    c=w[IX(a,z)].mean()/w0[IX(a,z)].mean(); t=R(c*w0)[a:z]; x=r[a:z]; b=T_[a:z]; d=x-t; o=[36500*float(d.mean()),100*float(mdd(t)-mdd(x)),c]
    if full:
        ex,et=x-b,t-b; k=ex.std()/et.std(); e=ex-k*et; y0=r0[a:z]-b; k0=ex.std()/y0.std(); o=dict(average_holding_share=c,growth=[100*float(cagr(q)) for q in(r0[a:z],t,x)],fall=[100*float(mdd(q)) for q in(r0[a:z],t,x)],swing=[100*float(q.std()*365**.5) for q in(r0[a:z],t,x)],timing_points=pair(d),timing_equal_swing=pair(e),against_no_rule_equal_swing=pair(ex-k0*y0),rule_minus_none=pair(x-r0[a:z]))
        J=cb(len(x),2000); f=lambda q:100*mdd(q.values[J]); o['typical fall: no rule, twin, rule']=[float(np.median(f(q))) for q in(r0[a:z],t,x)]; df=f(t)-f(x); o['fall saved against twin: middle, 5%, 95%, share of histories above 0']=[float(np.median(df)),*[float(np.quantile(df,u)) for u in(.05,.95)],float((df>0).mean())]
    return o
for k,(a,z) in WIN.items(): O[k]=vals(w2,r2,a,z,True); print(k,clean(O[k]))
# skill-free copies: B shifted in time (same shift for the four books), B with spells in random order
rng=np.random.default_rng(4); B=1000; res={}
L0=np.array(low[0]); e=np.flatnonzero(np.diff(L0.astype(int)))+1; seg=np.split(np.arange(DY),e); on=[len(s) for s in seg if L0[s[0]]]; off=[len(s) for s in seg if not L0[s[0]]]; O['spells below the average']=dict(number=len(on),middle_days=float(np.median(on)),longest=max(on),share_of_days=float(L0.mean()))
def rand():
    a,b=list(rng.permutation(on)),list(rng.permutation(off)); y=[]
    while a or b:
        if b: y+=[False]*b.pop()
        if a: y+=[True]*a.pop()
    y=np.array(y[:DY]); return np.roll(y,rng.integers(DY))
CP={'shifted in time':lambda:(lambda s:[np.roll(x,s) for x in low])(int(rng.integers(200,DY-200))),'spells in random order':lambda:[rand()]*4}
for nm,f in CP.items():
    V={k:[] for k in WIN}
    for b in range(B):
        w=hold(f()); r=R(w)
        for k,(a,z) in WIN.items(): V[k].append(vals(w,r,a,z))
    for k,(a,z) in WIN.items():
        v=np.array(V[k]); me=vals(w2,r2,a,z); O[f'{nm} | {k}']=dict(rule=me[:2],copies_mean=v[:,:2].mean(0),copies_90=np.quantile(v[:,:2],[.05,.95],0),chance_copy_as_good_return=float((v[:,0]>=me[0]).mean()),chance_copy_as_good_fall=float((v[:,1]>=me[1]).mean()),chance_both=float(((v[:,0]>=me[0])&(v[:,1]>=me[1])).mean())); print(nm,k,clean(O[f'{nm} | {k}']))
# episodes: which falls make the lower fall
D=M.days
for lab,a,z in(('2020',A,Z),('2015',LG,'2025-06-30')):
    x0,x2=r0[a:z],r2[a:z]; ep=lambda x:[(str(x.index[i].date()),str(x.index[q].date()),str(x.index[min(j,len(x)-1)].date()),round(100*d,2)) for i,q,j,d in sorted(FB.episodes(x,.04),key=lambda e:-e[3])[:8]]
    e0,e2=ep(x0),ep(x2); O[f'falls without rule {lab}'],O[f'falls with rule {lab}']=e0,e2; q=[]
    for s,l,_,d in e0:
        win=slice(s,l); q.append(dict(start=s,low=l,no_rule=d,rule_same_days=-100*float((1+x2[win]).prod()-1),average_holding_no_rule=float(pd.Series(w0[::4],D)[win].mean()),average_holding_rule=float(pd.Series(w2[::4],D)[win].mean()),bitcoin=100*float(M.p6[4*(pd.Timestamp(l)-D[0]).days+4]/M.p6[4*(pd.Timestamp(s)-D[0]).days]-1)))
    O[f'same days {lab}']=q
    nul=[]
    for k in range(0,4):
        y0,y2=x0.copy(),x2.copy()
        for s,l,_,_d in e0[:k]: y0=y0.drop(y0[s:l].index); y2=y2.drop(y2[s:l].index)
        nul.append([k,100*float(mdd(y0)),100*float(mdd(y2))])
    O[f'worst fall after taking out the k largest falls of the no-rule form {lab}']=nul
    yr={}
    for y in sorted(set(x0.index.year)): yr[int(y)]=[100*float((1+q[str(y)]).prod()-1) for q in(x0,x2)]+[100*float(mdd(q[str(y)])) for q in(x0,x2)]
    O[f'by year: return no rule, rule, fall no rule, rule {lab}']=yr
    for k in(f'falls without rule {lab}',f'falls with rule {lab}',f'same days {lab}',f'worst fall after taking out the k largest falls of the no-rule form {lab}',f'by year: return no rule, rule, fall no rule, rule {lab}'): print(k); [print('   ',clean(_pl(v))) for v in(O[k] if isinstance(O[k],list) else O[k].items())]
save4('a3_rule_bitcoin',O)
