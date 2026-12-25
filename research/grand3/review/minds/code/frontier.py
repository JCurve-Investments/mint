"""Own checks of the frontier figures. Paths drawn with my own code."""
import numpy as np,pandas as pd,json,itertools
d=pd.read_csv('/home/user/w/r/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True);t=d['T-bills'].values;n=len(d);O={}
def cg(x): return 100*(np.exp(np.log1p(x).sum(-1)*365/x.shape[-1])-1)
def fl(x): e=np.cumsum(np.log1p(x),-1);return 100*(1-np.exp((e-np.maximum(np.maximum.accumulate(e,-1),0)).min(-1)))
# 1. smooth income alone: Sharpe needed for 30 a year with middle fall 1 in 5.5 years, daily looks
def need(shock,bills=.0264,R=.30,F=1.,B=1500,N=2008,seed=4):
    g=np.random.default_rng(seed);z=shock(g,(B,N));lo,hi=.2,30
    for _ in range(18):
        S=(lo+hi)/2;l2,h2=1e-5,.5                       # swing so that the middle return is R
        for _ in range(18):
            s=(l2+h2)/2;x=(bills+S*s)/365+s*z/365**.5;l2,h2=(s,h2) if np.median(cg(x[:300]))<100*R else (l2,s)
        f=np.median(fl((bills+S*s)/365+s*z/365**.5));lo,hi=(S,hi) if f>F else (lo,S)
    return round(S,2),round(100*S*s,1),round(100*s,2)
N=lambda g,sh:g.standard_normal(sh)
def wins(k): p=k/365;return lambda g,sh:((g.random(sh)<p)-p)/(p*(1-p))**.5
L=lambda k:(lambda g,sh:-wins(k)(g,sh));T4=lambda g,sh:g.standard_t(4,sh)/2**.5
for k,f in {'smooth':N,'fat tails (t4)':T4,'50 wins':wins(50),'12 wins':wins(12),'12 losses':L(12)}.items(): O['30/1 '+k+': Sharpe, points, swing']=need(f);print(k,O['30/1 '+k+': Sharpe, points, swing'],flush=True)
# what 12 wins a year means
S,p,s=O['30/1 12 wins: Sharpe, points, swing'];q=12/365;O['12 wins: size of one win and cost of an idle day, % of account']=[round((p+ s*365**.5*(1-q)/(q*(1-q))**.5)/365,3) if False else round((p/365+s/365**.5*(1-q)/(q*(1-q))**.5),2),round(p/365-s/365**.5*q/(q*(1-q))**.5,4)];g=np.random.default_rng(1)
x=(.0264+p/100)/365+s/100/365**.5*wins(12)(g,(3000,2008));O['12 wins: chance of 30/1 in 5.5 years, return 90% range, worst calendar year middle']=[round(float(((cg(x)>=30)&(fl(x)<1)).mean()),2),[round(float(v),1) for v in np.quantile(cg(x),[.05,.95])],round(float(np.median([min(cg(y[i:i+365]) for i in range(0,1825,365)) for y in x[:500]])),1)]
# 2. best past mix under a fall of 1, 5, 10
c=d['crash orders cautious'].values;r=d['fund reserve cautious'].values;h=d['SHRIX cautious'].values;M=d['MINT + 200-day'].values;SP=.5*d['exchange trend, four speeds'].values+.5*d['fund trend, four speeds'].values
def mixes(step,cats): 
    for tr in(0,1):
        for w in np.arange(0,1.001,step):
            for ca in cats:
                for re in np.arange(0,1.001,.1):
                    for k in(0,1):
                        if w+ca+re+.1*k<=1.0001: yield tr,w,ca,re,k
def path(m): tr,w,ca,re,k=m;b=(M,SP)[tr];return t+w*(b-t)+ca*(h-t)+re*(r-t)+k*(c-.1*t)     # crash dollars earn no interest
for lab,ms in {'team grid':list(mixes(.05,(0,.05,.1,.2))),'finer grid, SHRIX to 40%':list(mixes(.02,(0,.05,.1,.2,.3,.4)))}.items():
    X=np.array([path(m) for m in ms],'f4');R,F=cg(X),fl(X)
    for f in(1,5,10): i=max(np.flatnonzero(F<f),key=lambda i:R[i]);O[f'{lab}: best past return under {f}']=[round(float(R[i]),1),round(float(F[i]),1),[('MINT200','SPREAD')[ms[i][0]]]+[round(float(v),2) for v in ms[i][1:]]];print(lab,f,O[f'{lab}: best past return under {f}'],flush=True)
    if lab=='team grid': Xa,ma=X,ms
# 3. planning level: trend cut to 14 a year at full size, failure 1% a year on exchange money, crash orders less .1
cut=lambda x,sh:x-(np.log1p(x).mean()-np.log(1.14)/365)-.01*sh/365
b0,b1=cut(M,.5),cut(SP,.25);k_=c-.001/365;Y=np.array([t+m[1]*((b0,b1)[m[0]]-t)+m[2]*(h-t)+m[3]*(r-t)+m[4]*(k_-.1*t) for m in ma]);g=np.random.default_rng(12);J=((g.integers(0,n,(500,n//91+1))[:,:,None]+np.arange(91))%n).reshape(500,-1)[:,:n]
RQ=np.array([(np.median(cg(y[J])),np.median(fl(y[J]))) for y in Y])
for f in(1,5,10): i=max(np.flatnonzero(RQ[:,1]<f),key=lambda i:RQ[i,0]);O[f'planning: best middle return under {f}']=[round(float(v),1) for v in RQ[i]]+[[round(float(v),2) for v in ma[i]]];print(f,O[f'planning: best middle return under {f}'],flush=True)
i=[j for j,m in enumerate(ma) if RQ[j,1]<1];i=max(i,key=lambda i:RQ[i,0]);y=Y[i];O['planning mix: chance its fall stays under 1']=round(float((fl(y[J])<1).mean()),2)
j=max([j for j in range(len(ma)) if fl(Xa[j])<1],key=lambda j:cg(Xa[j]));O['best past mix: middle fall in reshuffled histories, chance under 1']=[round(float(np.median(fl(Xa[j].astype(float)[J]))),2),round(float((fl(Xa[j].astype(float)[J])<1).mean()),2)]
print(json.dumps(O,indent=0));json.dump(O,open('../out/frontier.json','w'),indent=1)
