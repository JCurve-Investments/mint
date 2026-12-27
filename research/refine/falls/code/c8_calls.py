"""Part 5, M2: a call plus T-bills instead of the coin = the coin plus a put at the same strike. What must a put pay back before that beats holding less?"""
from base import *; from math import erf
M=real(); m=mint(M); b=account(M,m,start=None); c=rf(M,None); q=pd.read_csv(f'{RAW}/volopt/skew_BTC.csv',index_col=0,parse_dates=True); q=cutc(q); A='2019-04-02'; D=M.days[M.days>=A]; q=q.reindex(D).ffill(); p=pd.Series(M.p6[::4][:M.n],M.days); pn=pd.Series(M.p6[4::4],M.days); w=pd.Series(m['wb'][::4],M.days)
from scipy.stats import norm
def bs(S,K,s,t):
    if t<=0: return max(K-S,0.)
    d=(np.log(S/K)+s*s*t/2)/(s*t**.5); return K*norm.cdf(s*t**.5-d)-S*norm.cdf(-d)
def put(k,term,f=1.,half=.01):
    """daily profit of puts on the coins held (points of the account as a share), bought when the trend starts, renewed at expiry, size follows the holding; f multiplies the option volatility"""
    o=np.zeros(len(D)); paid=got=0.; K=0.; left=0; u=0.; iv=(q.atm if k>.97 else q['put']).values*f; P,N,H=p[D].values,pn[D].values,w[D].values
    for i in range(len(D)):
        S=P[i]; tgt=.5*H[i]/S
        if u>0 and left<=0: got+=u*max(K-S,0); u=0.                      # expiry (its value is already booked)
        if tgt>0 and u==0: K=k*S; left=term
        if abs(tgt-u)>1e-3*max(tgt,u,1e-12) :
            if tgt==0 and u==0: continue
            v=bs(S,K,iv[i],left/365); e=abs(bs(S,K,iv[i]+half,left/365)-v); du=tgt-u; o[i]-=abs(du)*e
            if du>0: paid+=du*(v+e)
            else: got+=-du*max(v-e,0)
            u=tgt
        if u>0:
            v0=bs(S,K,iv[i],left/365); left-=1; v1=bs(N[i],K,iv[min(i+1,len(D)-1)],left/365); o[i]+=u*(v1-v0)
        if tgt==0: u=0.
    return pd.Series(o,D),got/paid if paid else np.nan,paid
O={}; base=b[A:]; cc=c[A:]
def rf_(x): return float((np.log1p(x).mean()-np.log1p(cc).mean())*365/mdd(x))
def same_fall(x,z): k=solve(lambda k:mdd(scale(z.values,cc.values,k)),mdd(x)); return float(100*(cagr(x)-cagr(scale(z.values,cc.values,k))))
yrs=len(D)/365
for term in(7,30,90):
    for k in(1.,.9,.8):
        h,r,pd_=put(k,term); x=base+h; row=dict(payback=r,premium_a_year=100*pd_/yrs,net_a_year=float(36500*h.mean()),ret=float(100*cagr(x)),fall=float(100*mdd(x)),against_smaller_mint_same_fall=same_fall(x,base))
        lo,hi=.2,1.6                                     # option volatility multiple at which it just equals the smaller MINT
        for _ in range(14):
            f=(lo+hi)/2; h2,r2,_p=put(k,term,f); lo,hi=(f,hi) if same_fall(base+h2,base)>0 else (lo,f)
        h2,r2,_p=put(k,term,lo); row|=dict(volatility_multiple_needed=lo,payback_needed=r2,fall_then=float(100*mdd(base+h2))); O[f'{term} days, strike {k:.0%}']=row; print(term,k,clean(row))
h,_,_=put(1.,30); O['main: 30 days, at the money, against smaller MINT']=fair(base+h,base,cc); h2,_,_=put(1.,30,half=.02); O['double cost']=dict(net_a_year=float(36500*h2.mean()))
O['MINT same days']=dict(ret=float(100*cagr(base)),fall=float(100*mdd(base))); rv=pd.Series(np.log(p).diff().values,M.days).rolling(30).std().shift(-30)*365**.5; k_=(w[D]>0); O['option volatility over what followed (30 days), trend days']=float((q.atm[k_]/rv[D][k_]).median()); O['same, all days']=float((q.atm/rv[D]).median())
print(clean(O['main: 30 days, at the money, against smaller MINT'])); [print(z,clean(O[z])) for z in list(O)[-3:]]
# parity check: coin + put - (call + strike in cash) = 0
S,K,s,t=100.,90.,.7,30/365; d=(np.log(S/K)+s*s*t/2)/(s*t**.5); call=S*norm.cdf(d)-K*norm.cdf(d-s*t**.5); print('parity gap',S+bs(S,K,s,t)-call-K)
json.dump(clean(O),open(OUT+'calls.json','w'),indent=1)
