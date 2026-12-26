"""Part 2: how much of the falls is plain chance at MINT's Sharpe. Everything on daily profit, October 2015 to June 2025."""
from base import *
M=real(); m=mint(M); PP=account(M,m,parts=True); r=PP.total.values; c=rf(M).values; n=len(r); B=4000; L=np.log1p; rg=np.random.default_rng(1); mu,sd=r.mean(),r.std(); O={}
def st(X):
    """worst fall, number of falls >=4%, points lost in them, time under water"""
    e=np.cumprod(1+X,1); pk=np.maximum(np.maximum.accumulate(e,1),1); u=1-e/pk; w=u.max(1); N=np.zeros(len(X)); S=N.copy(); T_=N.copy()
    for i in range(len(X)):
        z=np.flatnonzero(np.r_[True,u[i]<=0,True]); a=z[:-1]; b=z[1:]-1; k=b>a
        q=np.maximum.reduceat(np.r_[u[i],0],a[k]) if k.any() else np.zeros(0); big=q>=.04; N[i]=big.sum(); S[i]=100*q[big].sum(); T_[i]=(b-a)[k].max() if k.any() else 0
    return w*100,N,S,T_
def summ(X,k=None):
    w,N,S,U=st(X); q=lambda z:[float(np.median(z)),float(np.quantile(z,.05)),float(np.quantile(z,.95))]; return dict(worst=q(w),falls4=q(N),points4=q(S),longest_days=q(U),share_worse_than_real=float((w>=W0).mean()),cagr=float(np.median(100*cagr(X))),share_points_worse=float((S>=S0).mean()))
W0,N0,S0,U0=[x[0] for x in st(r[None])]; O['real']=dict(worst=W0,falls4=N0,points4=S0,longest_days=U0,sharpe=mu/sd*365**.5)
def blk(L_,x=r,seed=2):
    g=np.random.default_rng(seed); J=((g.integers(0,n,(B,n//L_+1))[:,:,None]+np.arange(L_))%n).reshape(B,-1)[:,:n]; return x[J]
O['a normal independent days']=summ(mu+sd*rg.standard_normal((B,n)))
O['b own days, random order']=summ(blk(1)); 
for k in(5,20,91,365): O[f'c own days in blocks of {k}']=summ(blk(k))
# days standardised by their own swing: removes volatility clusters but keeps order
v=pd.Series(r).ewm(halflife=20,adjust=False).std().shift(1).bfill().values; z=(r-mu)/np.maximum(v,sd*.3); z=z/z.std()*sd; z=z-z.mean()+mu; O['real order, swing made even']=summ(z[None].repeat(1,0))
x14=L(r).mean()-np.log(1.14)/365; O['d planning 14%, blocks of 91']=summ(blk(91)-x14); O['d planning 14%, normal days']=summ(mu-x14+sd*np.random.default_rng(5).standard_normal((B,n)))
# serial link of profits
s=pd.Series(r); O['serial link']={str(k):float(s.rolling(k).sum().dropna().var()/(k*s.var())) for k in(5,20,60,120,250)}; g=np.random.default_rng(4); sim=np.array([[pd.Series(p_).rolling(k).sum().dropna().var()/(k*p_.var()) for k in(5,20,60,120,250)] for p_ in (r[g.permutation(n)] for _ in range(400))]); O['serial link, random order 90% range']={str(k):[float(np.quantile(sim[:,i],q)) for q in(.05,.95)] for i,k in enumerate((5,20,60,120,250))}
# two halves losing together: real against gold's days shifted against Bitcoin's
b_=(PP.btc).values; gg=PP.gold.values; both=lambda a,b:float(100*(a+b)[(a<0)&(b<0)].sum()/(n/365)); sh=[both(b_,np.roll(gg,int(k))) for k in np.random.default_rng(6).integers(100,n-100,2000)]; O['points a year on days both halves lose']=dict(real=both(b_,gg),chance=[float(np.mean(sh)),float(np.quantile(sh,.05)),float(np.quantile(sh,.95))],link=float(np.corrcoef(b_,gg)[0,1]))
# N equal bets, each with MINT's Sharpe and the same total swing; or same total Sharpe split
Sx=mu/sd; NB={}
for rho in(0.,.1,.3,.5):
    for N in(1,2,3,5,10,20):
        div=(N/(1+(N-1)*rho))**.5; X=Sx*sd*div+sd*np.random.default_rng(7).standard_normal((1500,n)); w=np.median(st(X)[0]); k=(mu/(Sx*sd*div)); w2=np.median(st(mu+(sd/div)*np.random.default_rng(7).standard_normal((1500,n)))[0]); NB[f'link {rho}, {N} bets']=dict(sharpe=float(Sx*div*365**.5),fall_same_swing=float(w),return_same_swing=float(100*(np.exp((Sx*sd*div-sd*sd/2)*365)-1)),fall_same_return=float(w2))
O['equal bets, normal days']=NB
# ceiling for shape: same Sharpe, normal independent days, at what return is the median worst fall equal to that with the real shape
def med(k,X): return np.median(st(c.mean()+k*(X-c.mean()))[0])
XR=blk(91)[:1500]; XN=(mu+sd*np.random.default_rng(8).standard_normal((1500,n))); X1=blk(1)[:1500]; tgt=med(1,XR)
def solve_(X): 
    lo,hi=.3,3.
    for _ in range(18): m_=(lo+hi)/2; lo,hi=(m_,hi) if med(m_,X)<tgt else (lo,m_)
    return lo
O['shape ceiling']=dict(median_fall_real_shape=float(tgt),median_fall_random_order=float(med(1,X1)),median_fall_normal=float(med(1,XN)),size_allowed_normal=float(solve_(XN)),return_real=float(100*cagr(r)))
O['shape ceiling']['return_at_same_fall']=float(100*cagr(c+O['shape ceiling']['size_allowed_normal']*(r-c)))
# the rule itself on Bitcoin days in random order (trends destroyed, drift and tails kept), and with drift removed
p=M.p6; R6=M.r6.reshape(-1,4); wg=m['wg']; q={}
for nm in('drift kept','drift removed'):
    A=[]; g=np.random.default_rng(9)
    for i in range(400):
        x=R6[g.permutation(len(R6))].ravel(); x=x-(x.mean()-x.var()/2*0 if nm=='drift removed' else 0); M2=NS(**vars(M)); M2.p6=np.r_[1.,np.cumprod(1+x)]*p[0]; M2.r6=x; M2.name='real'; A.append(account(M2,dict(wb=books(M2.p6,ma=False)[0].mean(0),wg=wg)).values)
    q[nm]=summ(np.array(A))
O['rule on random-order Bitcoin']=q
json.dump(clean(O),open(OUT+'chance.json','w'),indent=1)
for k,v_ in clean(O).items(): print(k,v_)
