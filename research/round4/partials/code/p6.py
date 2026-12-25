"""Topic 6: what do dead coins change? All Binance dollar coins with 250+ days, 2017 to June 2025; ended = last price before 25 June 2025."""
from com import *; from p2b import hold,ret
G={}; info=[]
for k,(s,qv_) in allcoins(250).items():
    g=pd.DataFrame(dict(qv=qv_))
    G[k]=s; info.append(dict(s=k,days=len(s),dead=s.index[-1]<pd.Timestamp('2025-06-25'),qv=float(g.qv.astype(float).tail(90).median()),qv0=float(g.qv.astype(float).head(180).median()),last=str(s.index[-1].date()),fall_from_high=float(1-s.iloc[-1]/s.max())))
I=pd.DataFrame(info).set_index('s'); print(len(I),'coins, ended',int(I.dead.sum()),'typical fall from the high: ended',I[I.dead].fall_from_high.median(),'alive',I[~I.dead].fall_from_high.median()); yrs=I.days.sum()/365; print('share that ends in a year',I.dead.sum()/yrs)
big=set(I[~I.dead].qv.nlargest(50).index); D={}
for k,s in G.items():
    p=s.values; w=hold(p,365,'coin'); nb=hold(p,365,'coin','BR_none'); r=np.r_[0,p[1:]/p[:-1]-1]; v=ewsd(np.r_[np.nan,r[1:]]); cv=np.nan_to_num(np.minimum(.4/(np.r_[np.nan,v[:-1]]*365**.5),1))      # constant-risk holding
    D[k]=dict(trend=pd.Series(ret(p,w,'coin'),s.index)[30:],hold=pd.Series(r*cv,s.index)[30:],raw=pd.Series(r,s.index)[30:],nobrake=pd.Series(ret(p,nb,'coin'),s.index)[30:],w=pd.Series(np.r_[0,w[:-1]],s.index)[30:],cv=pd.Series(cv,s.index)[30:])
def coll(K,f,extra=0.):
    X={}
    for k in K:
        x=f(D[k]).copy()
        if extra and I.dead[k]: x.iloc[-1]-=extra*(D[k]['w'].iloc[-1] if f is T_ else D[k]['cv'].iloc[-1])
        X[k]=x
    return X
T_=lambda d:d['trend']; H_=lambda d:d['hold']; N_=lambda d:d['nobrake']; sh=lambda x:float(x.mean()/x.std()*365**.5) if x.std()>0 else 0.
sets=dict(all_=list(G),alive=[k for k in G if not I.dead[k]],ended=[k for k in G if I.dead[k]],alive_and_large_today=[k for k in G if k in big]); O=dict(coins=len(I),ended=int(I.dead.sum()),ends_a_year=float(I.dead.sum()/yrs)); rows=[]
def line(nm,K,extra=0.):
    t,h,n=(coll(K,f,extra) for f in(T_,H_,N_)); F={q:pd.DataFrame(x)['2018':] for q,x in(('t',t),('h',h),('n',n))}; m={q:np.array([sh(x[k]) for k in K]) for q,x in(('t',t),('h',h),('n',n))}; V={q:F[q] for q in F}; ix=boot(len(F['t']),300,91); se={}
    pf={q:F[q].mean(axis=1) for q in F}; b=lambda x:np.array([sh(x.values[i]) for i in ix]); 
    mk=lambda A:np.nanmean(A,0)
    dT=pd.DataFrame({k:(t[k]/t[k].std()-h[k]/h[k].std())*365**.5 for k in K if t[k].std()>0 and h[k].std()>0})['2018':]; Vd=np.nan_to_num(dT.values); Nn=dT.notna().values.astype(float); z=[]
    for i in ix[:200]: c=Nn[i].sum(0); ok=c>100; z.append((Vd[i].sum(0)[ok]/c[ok]).mean())
    rows.append(dict(set=nm,coins=len(K),trend_sharpe=m['t'].mean(),hold_sharpe=m['h'].mean(),trend_minus_hold=(m['t']-m['h']).mean(),error=np.std(z),brake_cost=(m['n']-m['t']).mean(),basket_trend=sh(pf['t']),basket_trend_error=b(pf['t']).std(),basket_hold=sh(pf['h']),basket_hold_error=b(pf['h']).std(),trend_pays_share=(m['t']>0).mean()))
for nm,K in sets.items(): line(nm,K)
line('all, ended coins lose 50% more on the last day',sets['all_'],.5); line('all, ended coins lose everything on the last day',sets['all_'],1.); 
seen_early=[k for k in G if G[k].index[0]<pd.Timestamp('2021-01-01')]; line('listed before 2021, all',seen_early); line('listed before 2021, alive today',[k for k in seen_early if not I.dead[k]])
bench_=[k for k in G if k in('ADA','AVAX','BCH','DOGE','DOT','ETH','LINK','LTC','SOL','XRP')]; line('the ten coins MINT studies quote',bench_)
rnd=[]; g=np.random.default_rng(0); 
for _ in range(500): rnd.append(np.mean([sh(D[k]['trend']) for k in g.choice(seen_early,10,replace=False)]))
O['ten bench coins against ten drawn at random (listed before 2021)']=dict(bench=float(np.mean([sh(D[k]['trend']) for k in bench_])),random_mean=float(np.mean(rnd)),random_sd=float(np.std(rnd)),share_as_good=float(np.mean(np.array(rnd)>=np.mean([sh(D[k]['trend']) for k in bench_]))))
T=pd.DataFrame(rows); T.to_csv(OUT+'survivors.csv',index=False,float_format='%.3f'); pd.set_option('display.width',250,'display.max_columns',20); print(T.round(2).to_string()); print(clean(O))
# held at the end?
O['trend rule still in the coin on the last day, ended coins']=float(np.mean([D[k]['w'].iloc[-1]>0 for k in sets['ended']])); print('in at the end',O['trend rule still in the coin on the last day, ended coins'])
# Yahoo: how many dead markets would overturn a conclusion (gap dead minus alive in coins applied to the others)
a,d=T.set_index('set').loc['alive'],T.set_index('set').loc['ended']; gap={q:float(d[q]-a[q]) for q in('trend_sharpe','hold_sharpe','trend_minus_hold','brake_cost')}; O['gap ended minus alive']=gap; print('gap',gap)
from p2b import markets
Y={k:v for k,v in (panel()|markets()).items() if v[2]!='coin' and k not in('y_^VIX','y_^IRX')}; tm=[]; hd=[]
for k,(s,ppy,_) in Y.items():
    p=s.values.astype(float); r=np.r_[0,p[1:]/p[:-1]-1]; v=ewsd(np.r_[np.nan,r[1:]]); w=np.nan_to_num(np.minimum(.12/(np.r_[np.nan,v[:-1]]*ppy**.5),1)); q=lambda x:x[140:].mean()/x[140:].std()*ppy**.5; tm.append(q(ret(p,hold(p,ppy,'share'),'share'))); hd.append(q(r*w))
d=np.mean(tm)-np.mean(hd); O['other markets']=dict(markets=len(Y),trend=float(np.mean(tm)),hold=float(np.mean(hd)),trend_minus_hold=float(d),dead_share_that_makes_trend_equal_to_holding=float(-d/(gap['trend_minus_hold']-d)) if gap['trend_minus_hold']>d else None); print(clean(O['other markets']))
O['table']=T.to_dict('records'); save('p6',O)
