from common import *
from scipy.special import ndtr as N
def put(S,K,r,q,s,t):
    t=np.maximum(t,1e-9); v=np.maximum(s*np.sqrt(t),1e-9); F=S*np.exp((r-q)*t)
    d1=np.log(F/K)/v+v/2; return np.exp(-r*t)*(K*N(-(d1-v))-F*N(-d1))
def vega(S,K,r,q,s,t):
    v=s*np.sqrt(t); F=S*np.exp((r-q)*t); d1=np.log(F/K)/v+v/2; return S*np.exp(-q*t)*np.exp(-d1**2/2)/np.sqrt(2*np.pi)*np.sqrt(t)
def smile(A,b,S,K,t):
    z=np.clip(-np.log(K/S)/(A*np.sqrt(np.maximum(t,1/252))),-2,3); return A*(1+b*z)
_T={}
def atm(V,b,T=21/252):
    "at-the-money volatility such that the smile replicates index V"
    if b not in _T:
        g=np.r_[np.linspace(.03,.6,40),np.linspace(.65,2.2,25)]; o=[]
        for A in g:
            k=np.linspace(-9*A*np.sqrt(T),9*A*np.sqrt(T),4001); K=np.exp(k); s=smile(A,b,1.,K,T); p=put(1.,K,0,0,s,T); Q=np.where(K<1,p,p+1-K)
            f=Q/K**2*K; o.append(np.sqrt(2/T*np.sum((f[1:]+f[:-1])/2)*(k[1]-k[0])))
        _T[b]=(np.array(o),g)
    return np.interp(V,*_T[b])
def book(S,V,r,q,b=.22,zs=.5,zl=2.,costv=.004,costn=.00003,dear=0.,H=21,naked=False):
    """daily excess return of 21 staggered spreads; V index as fraction. Return on day t uses info to t; position entered at t-1 close or earlier."""
    S,V=np.asarray(S,float),np.asarray(V,float); n=len(S); r=np.broadcast_to(r,n); q=np.broadcast_to(q,n); A=atm(V,b); A0=np.maximum(A+dear,.02); T=H/252
    out=np.zeros(n)
    K1=S*np.exp(-zs*A0*np.sqrt(T)); K2=S*np.exp(-zl*A0*np.sqrt(T))
    def val(i,j): # value at day j of spread opened day i (arrays)
        t=(H-(j-i))/252
        def leg(K): 
            return np.where(t<=0,np.maximum(K-S[j],0),put(S[j],K,r[j],q[j],smile(A[j],b,S[j],K,t),t)) if True else 0
        return leg(K1[i])-(0 if naked else leg(K2[i]))
    i0=np.arange(n-1); 
    s1=smile(A0,b,S,K1,T); s2=smile(A0,b,S,K2,T)
    prem=put(S,K1,r,q,s1,T)-(0 if naked else put(S,K2,r,q,s2,T))
    c=costv*(vega(S,K1,r,q,s1,T)+(0 if naked else vega(S,K2,r,q,s2,T)))+costn*S*(1 if naked else 2)
    ml=(K1 if naked else K1-K2)-(prem-c)
    prev=prem-c   # cash kept; mark
    for h in range(1,H+1):
        i=np.arange(0,n-h); v=val(i,i+h); pr=prev[i]
        out[i+h]+=(pr-v)/ml[i]/H + pr/ml[i]/H*r[i+h]/252
        prev=np.r_[v,np.full(h,np.nan)]
    out[:H]=0
    return out,ml/S,prem/S
