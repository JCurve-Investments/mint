"""B4: the joint target and the frontier. One portfolio at a time; return and fall always from the same path."""
from designs import *; import json, itertools
a='2020'; t=BL[a:]; n=len(t); O={}; g=np.random.default_rng(5); r2=lambda x:json.loads(json.dumps(x,default=float),parse_float=lambda v:round(float(v),3))
def cut(x,sh):                                  # trend at 14% a year at full size, exchange failure 1% a year on the money there
    return x-(np.log1p(x[a:]).mean()-np.log(1.14)/365)-.01*sh/365
s5,_=shared(M4,W4,.5)
SP0=.5*M4+.5*R4                                  # spread trend without crash orders
E_past=pd.DataFrame(dict(ex=M2,sp=SP0,res=RES,cat=CAT))[a:]; E_plan=pd.DataFrame(dict(ex=cut(M2,.5),sp=cut(SP0,.25),res=RES,cat=CAT))[a:]
k=K[a:].values; kc=k-.001/365
def mixes():
    for tr in('ex','sp'):
        for w in np.arange(0,1.01,.05):
            for c in(0,.05,.10,.20):
                for re in np.arange(0,1.01,.1):
                    for cash in(0,.1):
                        if w+c+re+cash<=1.0001: yield tr,round(w,2),c,round(re,1),cash
M=[m for m in mixes() if not(m[1]==0 and m[0]=='sp')]
def path(m,E,kk): tr,w,c,re,cash=m; return w*E[tr].values+c*E.cat.values+re*E.res.values+(1-w-c-re-cash)*t.values+(kk if cash else 0)
XP=np.array([path(m,E_past,k) for m in M]); XQ=np.array([path(m,E_plan,kc) for m in M]); rp,fp=cagr(XP),fall(XP); print(len(M)); O['borrowed MINT + 200-day that made 30% in the past']=(lambda q:dict(size=q,fall=float(fall(t.values+q*(M2[a:].values-t.values)-(q-1)*.01/365))))(next(q for q in np.arange(1,2,.01) if cagr(t.values+q*(M2[a:].values-t.values)-(q-1)*.01/365)>=30))
J=rng_ix(n,600,91,8)
def boot(X):
    R_=np.empty((len(X),len(J)),'f4'); F_=R_.copy()
    for i,x in enumerate(X): y=x[J]; R_[i]=cagr(y); F_[i]=fall(y)
    return R_,F_
RP,FP=boot(XP); RQ,FQ=boot(XQ); name=lambda i:dict(trend=('exchange' if M[i][0]=='ex' else 'spread'),trend_share=M[i][1],shrix=M[i][2],reserve=M[i][3],crash_dollars=M[i][4],bills=round(1-sum(M[i][1:]),2))
goals=[(30,1),(30,3),(30,5),(25,5),(25,10),(20,5)]
def calm(S,F,T=5.5,B=400,per=365):              # highest yearly return with a middle worst fall F, smooth gains, Sharpe S, borrowing at bills
    z=np.random.default_rng(1).standard_normal((B,int(T*per))); lo,hi=.0005,1.5
    for _ in range(18):
        s=(lo+hi)/2; x=(S*s+.0264)/per+s*z/per**.5; e=np.cumsum(np.log1p(np.maximum(x,-.9)),1); f=np.median(100*(1-np.exp((e-np.maximum(np.maximum.accumulate(e,1),0)).min(1))))
        lo,hi=(s,hi) if f<F else (lo,s)
    return 100*(np.exp((S*lo+.0264)-lo*lo/2)-1)
shp=lambda X:((X-t.values).mean(1)/(X-t.values).std(1)*365**.5)
inv=[i for i in range(len(M)) if M[i][1]>=.05]; SP,SQ=shp(XP),shp(XQ)
bp=max(inv,key=lambda i:SP[i]); bq=max(inv,key=lambda i:SQ[i]); O['best Sharpe of any mix with trend']=dict(past=[SP[bp],name(bp)],planning=[SQ[bq],name(bq)])
FR={}
for F in(1,2,3,5,7.5,10):
    i=max(np.flatnonzero(fp<F),key=lambda i:rp[i]); mq=np.median(FQ,1); ok=np.flatnonzero(mq<F); q=max(ok,key=lambda j:np.median(RQ[j]))
    FR[f'fall under {F}%']=dict(hindsight=dict(ret=rp[i],fall=fp[i],mix=name(i),chance_same_fall_again=float((FP[i]<F).mean())),planning=dict(ret_middle=np.median(RQ[q]),fall_middle=mq[q],ret_90=[np.quantile(RQ[q],.05),np.quantile(RQ[q],.95)],chance_fall_held=float((FQ[q]<F).mean()),mix=name(q)),limit_smooth=dict(past_sharpe=calm(SP[bp],F),planning_sharpe=calm(SQ[bq],F)))
nc=[i for i in range(len(M)) if M[i][4]==0]; i=max([i for i in nc if fp[i]<1],key=lambda i:rp[i]); O['under 1% without crash orders (their lows inside the day reach 2%)']=dict(ret=rp[i],fall=fp[i],mix=name(i),planning_middle=[np.median(RQ[i]),np.median(FQ[i])])
O['highest return under a fall']=FR; GG={}
for R_,F in goals:
    c1=((RP>=R_)&(FP<F)).mean(1); c2=((RQ>=R_)&(FQ<F)).mean(1); i=c1.argmax(); j=c2.argmax(); h=np.flatnonzero(rp>=R_); near=min(h,key=lambda z:fp[z]) if len(h) else None
    lo,hi=0.,16.
    for _ in range(12): m=(lo+hi)/2; lo,hi=(m,hi) if calm(m,F,B=200)<R_ else (lo,m)
    GG[f'{R_}/{F}']=dict(reached_in_past=bool(((rp>=R_)&(fp<F)).any()),smallest_past_fall_with_that_return=None if near is None else [rp[near],fp[near],name(near)],best_chance_past=[c1[i],name(i)],best_chance_planning=[c2[j],name(j)],sharpe_needed_smooth=lo)
O['goals']=GG
# ---------- the joint target: what must be added
def solve(base,extra,B=300,need=30.,F=1.,seed=2,n_=2008):
    """base: (days) excess+bills path; extra(rng,shape): unit-swing yearly noise with zero mean. finds the largest swing s and the mean m giving middle return 30 and middle fall under 1"""
    q=np.random.default_rng(seed); b=base[rng_ix(n,B,91,seed)][:,:n_]; z=extra(q,b.shape); lo,hi=0.,.6; best=None
    for _ in range(14):
        s=(lo+hi)/2; l2,h2=-.1,1.
        for _ in range(16):
            m=(l2+h2)/2; l2,h2=(m,h2) if np.median(cagr(b+m/365+s*z/365**.5))<need else (l2,m)
        f=np.median(fall(b+l2/365+s*z/365**.5))
        if f<F: best=(l2,s,f); lo=s
        else: hi=s
    return best
N=lambda q,sh:q.standard_normal(sh)
def wins(k):                                     # k wins a year, small loss on all other days
    def f(q,sh): p=k/365; w=q.random(sh)<p; return (w-p)/(p*(1-p))**.5
    return f
def losses(k): f=wins(k); return lambda q,sh:-f(q,sh)
JT={}
for lab,E in(('past',E_past),('planning',E_plan)):
    for w in(0,.05,.10,.20):
        for nm,ex in(('smooth',N),('50 big wins a year',wins(50)),('12 big wins a year',wins(12)),('12 big losses a year',losses(12))):
            if lab=='planning' and nm!='smooth' : continue
            b=solve(w*E.ex.values+(1-w)*t.values,ex); JT[f'{lab}, {w:.0%} MINT+200, {nm}']='impossible: the trend part alone falls further' if b is None else dict(extra_points=100*b[0],swing=100*b[1],sharpe=b[0]/b[1] if b[1]>1e-4 else None,fall=b[2])
O['joint target']={k_:v for k_,v in JT.items() if v is not None}
# a smooth income linked with MINT
def linked(rho,w,B=300):
    q=np.random.default_rng(4); I=rng_ix(n,B,91,4); e=(E_past.ex-t).values; u=(e-e.mean())/e.std(); b=(w*E_past.ex+(1-w)*t).values[I]; z=rho*u[I]+(1-rho*rho)**.5*q.standard_normal(I.shape); lo,hi=0.,.2; best=None
    for _ in range(13):
        s=(lo+hi)/2; l2,h2=0.,1.
        for _ in range(16): m=(l2+h2)/2; l2,h2=(m,h2) if np.median(cagr(b+m/365+s*z/365**.5))<30 else (l2,m)
        f=np.median(fall(b+l2/365+s*z/365**.5)); lo,hi,best=(s,hi,(l2,s)) if f<1 else (lo,s,best)
    return None if best is None else dict(points=100*best[0],sharpe=best[0]/best[1])
O['link with MINT (5% MINT)']={str(r_):linked(r_,.05) for r_ in(-.5,-.2,0,.2,.5)}
# ---------- how the fall is measured
def need(T,per=365,q=.5,F=1.,R0=.30,B=400):
    lo,hi=.1,40.; z=np.random.default_rng(6).standard_normal((B if T*per<20000 else 150,max(1,int(round(T*per)))))
    for _ in range(14):
        S=(lo+hi)/2; s=(np.log(1+R0)-.0264)/S; x=np.log(1+R0)/per+s*z/per**.5; e=np.cumsum(x,1); f=np.quantile(100*(1-np.exp((e-np.maximum(np.maximum.accumulate(e,1),0)).min(1))),q); lo,hi=(S,hi) if f>F else (lo,S)
    return lo
O['Sharpe needed, by window and clock']={'1 day (even chance)':need(1/365),'1 day (99 of 100 days)':need(1/365,q=.99,B=4000),'1 month':need(1/12),'1 year':need(1),'5.5 years':need(5.5),'5.5 years, nine in ten':need(5.5,q=.9),'5.5 years, looked at every hour':need(5.5,per=8760),'10 years':need(10)}
bk={'MINT':M0[a:].values,'MINT + 200-day':M2[a:].values,'CORE':CORE[a:].values,'GROWTH':GROWTH[a:].values,'10% trend mix':path(('ex',.1,.05,.7,.1),E_past,k)}
def win(x,L): c=np.array([fall(x[i:i+L]) for i in range(0,len(x)-L+1,max(1,L//10))]); return float((c<1).mean())
O['share of past windows with a fall under 1%']={b:{'1 day':win(x,1),'1 month':win(x,30),'1 year':win(x,365),'5.5 years':win(x,len(x))} for b,x in bk.items()}
# ---------- many small incomes
inc={'crash orders':.5,'fund reserve at 40%':.2,'SHRIX at 10%':.3,'thin pairs':.2,'dollar coins':.075,'closed-end funds':.1}; avg=np.mean(list(inc.values())); tests=38+3+5+9+5; need_n=(30-2.64)/avg
O['many small incomes']=dict(found=inc,average_points=avg,registered_tests_both_rounds=tests,tests_per_income=tests/len(inc),incomes_needed_for_30=need_n,tests_needed=need_n*tests/len(inc),each_needs_sharpe_if_unlinked=7.9/need_n**.5,largest_link_if_each_has_sharpe_1=(need_n/62.4-1)/(need_n-1),event_bids='2,000 dollars a year: 8 points at 25,000, 2 at 100,000; zero without access')
O['floor by options']=dict(rate=2.64,spend_a_year_with_1pct_room=3.64,gain_needed_per_option_dollar=(30)/3.64,found='1.6 (.2) in the trend, 1.3 (.2) always; errors too small because contracts overlap')
json.dump(r2(O),open('../out/frontier.json','w'),indent=1)
for k_,v in r2(O).items():
    print('##',k_)
    if isinstance(v,dict): [print('  ',x,y) for x,y in v.items()]
    else: print(v)
