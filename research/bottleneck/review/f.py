import sys,time;sys.path[:0]=['/tmp/e8/review3','/home/user/wt/e8/research/bottleneck']
from tests import *
import base,tests
t0=time.time()

E=G
# break-even
px=btc_day()["2019-06-01":]
for nm,px,c,py in(('btc',btc_day()["2019-06-01":],.0008,365),('gold',yh("GLD").adj["2005-10-01":],.0017,252)):
    r=px.pct_change().fillna(0).values;s=((px/px.shift(30)>1) if nm=='btc' else px.rolling(35).mean()>px.rolling(138).mean()).values.astype(float);n=len(s);R=lambda w:np.r_[0,w[:-1]]*r-np.abs(np.diff(w,prepend=0))*c
    ch=np.flatnonzero(np.diff(np.r_[0,s,0])!=0);T=list(zip(ch[::2],ch[1::2]));U=[R(np.isin(np.arange(n),np.arange(i,j)).astype(float)) for i,j in T];v=np.array([u.sum() for u in U]);lr=np.log(px.values);lret=np.array([lr[min(j,n-1)]-lr[i] for i,j in T]);yr=n/py
    W=v[lret>0].sum();L=-v[lret<=0].sum();print(nm,'win',W/yr,'loss',L/yr,'even=W/(W+L)',W/(W+L))
    b=R(s);S=lambda z:z.mean()/z.std()*py**.5;g=np.random.default_rng(1);U=np.array(U);o={}
    for q in(.5,.55,.6,.65,.7,.75,.8):
        for half in(0,.5):
            m=[]
            for _ in range(150):
                keep=np.where(lret>0,g.random(len(T))<q,g.random(len(T))>=q);m.append(S(np.where(keep,1.,half)@U))
            o[q,half]=round(np.mean(m),3)
    print(nm,'base sharpe',S(b),'sharpe by accuracy',o)
    # bootstrap of breakeven over trades
    B=[];ln=len(v)
    for _ in range(3000): i=g.integers(0,ln,ln);w=v[i][lret[i]>0].sum();l=-v[i][lret[i]<=0].sum();B.append(w/(w+l) if w+l else np.nan)
    print('breakeven 90% range',np.nanpercentile(B,[5,50,95]))
# HMM
r=np.log(btc_day()["2017-09-01":]).diff().dropna();v=np.sqrt((r**2).ewm(halflife=20).mean()).shift(1);z=(r/v).iloc[60:].clip(-5,5).values;z=z/z.std();print('real always-in z sharpe',z.mean()*365**.5, 'real 30d rule z sharpe',(lambda w:w.mean()/w.std()*365**.5)((pd.Series(z).rolling(30).sum()>0).values[29:-1]*z[30:]))
def sim(m,P,N=800,T=3000,seed=7):
    g=np.random.default_rng(seed);s=np.zeros((T,N),int);s[0]=g.random(N)<.5;stay=np.array([P[0,0],P[1,1]])
    for t in range(1,T):s[t]=np.where(g.random(N)<stay[s[t-1]],s[t-1],1-s[t-1])
    x=m[s]+g.normal(size=(T,N));p=np.full(N,.5);o=np.zeros((T,N))
    for t in range(T):
        q=p*P[0,0]+(1-p)*P[1,0];lr=np.exp((m[0]-m[1])*x[t]-(m[0]**2-m[1]**2)/2);p=q*lr/(q*lr+1-q);o[t]=p
    sc=lambda w:(lambda y:float((y.mean(0)/(y.std(0)+1e-12)).mean()*365**.5))(w[250:-1]*x[251:]);cs=np.cumsum(x,0);ru=np.zeros((T,N));ru[30:]=cs[30:]>cs[:-30];nx=o*P[0,0]+(1-o)*P[1,0];mu=nx*m[0]+(1-nx)*m[1]
    return dict(always=sc(np.ones((T,N))),rule=sc(ru),best_cut=max(sc((o>c)*1.) for c in np.arange(0,1,.05)),size_by_mean=sc(mu),long_only_size=sc(np.maximum(mu,0)),perfect=sc(np.r_[(s[1:]==0)*1.,np.zeros((1,N))]))
m,P=G.hmm(z);print('fit',m,P[0,0],P[1,1],{k:round(x,2) for k,x in sim(m,P).items()},time.time()-t0,flush=True)
L=lambda y:[(lambda mm,PP:(np.round(mm,2).tolist(),round(PP[0,0],3),round(PP[1,1],3)))(*G.hmm(y,150))];h=len(z)//2;print('halves',L(z[:h]),L(z[h:]));g=np.random.default_rng(3)
for i in range(4):q=g.permutation(z);mm,PP=G.hmm(q,150);print('shuffled returns fit',mm.round(2),PP[0,0].round(3),PP[1,1].round(3),{k:round(x,2) for k,x in sim(mm,PP,300).items()},flush=True) if time.time()-t0<85 else None
