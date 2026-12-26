import pandas as pd,numpy as np,json,itertools
from scipy.stats import norm
R=np.random.default_rng(41); r=lambda p:pd.read_csv(p,index_col=0,parse_dates=True)
f=r('/home/user/w/run/review2/first.csv');s=r('reserves/out/daily.csv');c=r('forced2/out/daily.csv')['b_coin_pairs_unhedged'];n=r('runaway/out/daily.csv')
g=r('/home/user/w/run/front/regulated_daily.csv')
I=f.index.intersection(s.index);I=I[(I>='2020-01-01')&(I<'2025-07-01')]
P=pd.DataFrame({'mint':f.mint,'mint200':f.mint200,'mint60':f.mint60,'round1':g['60% MINT+200 + regulated'],'reg200':s.mint_regulated_200,'reserve':s.reserve_funds_50k,'cat':s.catastrophe_fund,'tb':s.tbill,'crash':c}).loc[I].fillna(0.)
def rebal(w,plan=False):                       # parts reset to weights monthly; crash orders act on the whole account
    X=P.copy()
    if plan:
        for k in('mint','mint200','reg200'):   # 14% a year at full size
            e=X[k]-X.tb;X[k]=X[k]-(np.log1p(X[k]).mean()-np.log(1.14)/365)
            if k!='reg200':X[k]-=.008/365
        for k in('reserve','cat'):X[k]=X.tb+(X[k]-X.tb)-.5*(X[k]-X.tb).mean()
        X['crash']=X.crash-.5*X.crash.mean()
    v=np.array([w.get(k,0) for k in('mint','mint200','reg200','reserve','cat','tb')]);M=X[['mint','mint200','reg200','reserve','cat','tb']].values;out=[];h=v.copy();mth=P.index.month.values
    for t in range(len(M)):
        if t and mth[t]!=mth[t-1]:h=v.copy()
        a=h.sum()+w.get('cash',0);q=(h*M[t]).sum()/a+(X.crash.values[t] if w.get('cash') else 0);out.append(q);h=h*(1+M[t])
    return pd.Series(out,P.index)
def st(x):
    w=(1+x).cumprod();y=len(x)/365;e=x-P.tb.reindex(x.index);roll=w.pct_change(365).dropna()
    return dict(ret=round(100*(w.iloc[-1]**(1/y)-1),1),fall=round(100*(1-w/np.maximum(w.cummax(),1)).max(),1),sharpe=round(e.mean()/e.std()*365**.5,2),since2022=round(100*((1+x['2022':]).prod()**(365/len(x['2022':]))-1),1),
      years={str(a):round(100*((1+b).prod()-1),1) for a,b in x.groupby(x.index.year)},year_windows_up=round(float((roll>0).mean()),2),windows_30=round(float((roll>=.3).mean()),2),worst_day=round(100*x.min(),1))
def ix(T,n=4000,B=91,L=None): L=L or T;k=L//B+1;return (R.integers(0,T,(n,k))[:,:,None]+np.arange(B)).reshape(n,-1)[:,:L]%T
def gain(x,y):                                # points a year at y's swing
    a=(x-P.tb).values;b=(y-P.tb).values;J=ix(len(a));f=lambda a,b:(a.mean(-1)/a.std(-1)-b.mean(-1)/b.std(-1))*b.std()*36500 if a.ndim>1 else (a.mean()/a.std()-b.mean()/b.std())*b.std()*36500
    z=f(a[J],b[J]);return dict(gain=round(f(a,b),2),se=round(z.std(),2),p=round(float(1-norm.cdf(f(a,b)/z.std())),3))
CORE=dict(reg200=.6,reserve=.2,cat=.1,cash=.1);GROWTH=dict(mint200=.9,cash=.1)
M={'MINT':dict(mint=1.),'MINT + 200-day':dict(mint200=1.),'60% MINT + T-bills':dict(mint=.6,tb=.4),'CORE':CORE,'GROWTH':GROWTH,
 'CORE with exchange MINT':dict(mint200=.6,reserve=.2,cat=.1,cash=.1),'CORE without crash orders':dict(reg200=.6,reserve=.2,cat=.1,tb=.1),'CORE without catastrophe fund':dict(reg200=.6,reserve=.3,cash=.1),'CORE without reserve':dict(reg200=.6,cat=.1,tb=.2,cash=.1),
 '30% trend, rest reserves':dict(reg200=.3,reserve=.4,cat=.2,cash=.1),'10% trend, rest reserves':dict(reg200=.1,reserve=.6,cat=.2,cash=.1),'75% trend':dict(mint200=.75,reserve=.1,cat=.05,cash=.1)}
out={'past':{},'planning':{},'round1_stored':st(P.round1)};S={};Q={}
for k,w in M.items():S[k]=rebal(w);Q[k]=rebal(w,True);out['past'][k]=st(S[k]);out['planning'][k]={a:b for a,b in st(Q[k]).items() if a in('ret','fall','sharpe')}
out['test CORE vs MINT']=gain(S['CORE'],S['MINT']);out['gain']={k:gain(S[k],S['MINT']) for k in('GROWTH','MINT + 200-day','CORE with exchange MINT')};out['gain']['round1']=gain(P.round1,S['MINT']);out['CORE vs round1']=gain(S['CORE'],P.round1)
out['links']=(P[['reg200','reserve','cat','crash']].sub(P.tb,axis=0).assign(crash=P.crash)).corr().round(2).to_dict()
# chances over 5.5 years
goals=[(30,1),(30,3),(30,5),(25,5),(25,10),(20,5),(15,5),(10,3),(0,1)]
def chance(x):
    J=ix(len(x),3000);z=x.values[J];w=np.cumprod(1+z,1);y=z.shape[1]/365;ret=100*(w[:,-1]**(1/y)-1);pk=np.maximum(np.maximum.accumulate(w,1),1);dd=100*(1-w/pk).max(1)
    return {f'{a}/{b}':round(float(((ret>=a)&(dd<b)).mean()),3) for a,b in goals}|dict(ret_mid=round(float(np.median(ret)),1),fall_mid=round(float(np.median(dd)),1),fall_90=round(float(np.quantile(dd,.9)),1))
out['chance']={k:dict(past=chance(S[k]),planning=chance(Q[k])) for k in('MINT','CORE','GROWTH','75% trend','30% trend, rest reserves','10% trend, rest reserves')}
# hindsight frontier: grid of weights
best={}
G=[dict(mint200=a/20,reserve=b/20,cat=d/20,tb=(18-a-b-d)/20,cash=.1) for a in range(0,19) for b in range(0,19-a,2) for d in range(0,min(5,19-a-b))]
A=[(w,st(rebal(w))) for w in G if w['tb']>=0]
for lim in(1,2,3,5,7.5,10):
    k=max((a for a in A if a[1]['fall']<lim),key=lambda a:a[1]['ret'],default=None)
    if k:best[f'<{lim}%']=dict(weights={a:round(b,2) for a,b in k[0].items() if b},ret=k[1]['ret'],fall=k[1]['fall'],planning={a:b for a,b in st(rebal(k[0],True)).items() if a in('ret','fall')})
out['frontier_hindsight']=best
# room rule
def room(x,L,K):
    w=pk=1.;o=[];sz=[]
    for a,b in zip(x.values,P.tb.values):
        q=min(1,max(0,K*(L-(1-w/pk))/.126));o.append(b+q*(a-b)-.0005*abs(q-(sz[-1] if sz else q)));sz.append(q);w*=1+o[-1];pk=max(pk,w)
    return pd.Series(o,x.index),np.mean(sz)
out['room_rule']={}
for k in('CORE','GROWTH'):
    for L in(.05,.10):
        for K in(2,4):x,m=room(S[k],L,K);a=st(x);c0=min(1,m);y=P.tb+c0*(S[k]-P.tb);b=st(y);out['room_rule'][f'{k} limit {L:.0%} strength {K}']=dict(ret=a['ret'],fall=a['fall'],size=round(m,2),same_average_size_constant=[b['ret'],b['fall']],chance=chance(x))
# small accounts with event bids
W=(P.index>='2024-07-01');nd=n.usd_per_10000.reindex(P.index).fillna(0.)
sm={}
base0=rebal(CORE)[W]
for A0 in(25000,50000,100000):                 # rule N needs up to $10,300 lying ready: CORE is run on the rest, that cash earns nothing
    sh=1-10300/A0
    for lab in('as recorded','half','none'):
        d0=nd[W].values;d1=d0-(.5*d0.mean() if lab=='half' else 0);d1=d1*(lab!='none');eq=A0;E=[]
        for a,d in zip(base0.values,d1):eq0=eq;eq=eq*(1+a*(sh if lab!='none' else 1))+d;E.append(eq/eq0-1)
        x=pd.Series(E,base0.index);sm[f'${A0:,} {lab}']={a:b for a,b in st(x).items() if a in('ret','fall')}
out['with event bids, July 2024 to June 2025']=sm
S=pd.DataFrame(S);S.to_csv('challenger/out/daily.csv',float_format='%.8f');json.dump(out,open('challenger/out/mix.json','w'),indent=1,default=float)
for k,v in out.items(): print('##',k);print(json.dumps(v,default=float) if not isinstance(v,dict) else '\n'.join(f'{a}: {json.dumps(b,default=float)}' for a,b in v.items()))
