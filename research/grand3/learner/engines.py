"""Frozen filter on MINT's engines, no tuning; then: how many months until it would report a death? Engines' own days in 63-day blocks, average removed, planted Sharpe."""
from rules import *
from scipy.optimize import brentq
rd=lambda p:pd.read_csv(p,index_col=0,parse_dates=True)
W='/home/user/w/';a=rd(W+'run/front/candidate_daily.csv');g=rd(W+'run/front/regulated_daily.csv');f=rd(W+'r/research/grand2/forced/out/daily.csv');f2=rd(W+'r/research/grand2/forced2/out/daily.csv');rs=rd(W+'r/research/grand2/reserves/out/daily.csv');sx=rd(W+'run/r2/reserves/shrix_excess.csv').iloc[:,0]
S={'Best MINT':a['MINT']-a['T-bills'],'regulated reserve (futures)':g['regulated reserve']-a['T-bills'],'fund reserve':rs['reserve_funds_50k']-rs['tbill'],'funding book (30 coins)':a['income book']-a['T-bills'],'crash orders, contracts':f['net'],'crash orders, coin pairs':f2['b_coin_pairs_unhedged'],'catastrophe fund SHRIX':sx}
O={};KEEP={}
def filt_states(z,A):
    x=dict(z=z,A=A,known={},day=None);e,p=post(x);return e,p     # belief, chance that the income is at or below zero
@njit(cache=True)
def many(Z,g,q0,pri,lam):
    n,m=Z.shape;k=len(g);M=np.zeros((n,m));D=np.zeros((n,m))
    for j in range(m):
        p=q0.copy();q=np.zeros(k)
        for t in range(n):
            v=min(4.,max(-4.,Z[t,j]));tot=0.
            for i in range(k): q[i]=((1-lam)*p[i]+lam*pri[i])*np.exp(-.5*(v-g[i])**2);tot+=q[i]
            a=0.;b=0.
            for i in range(k):
                p[i]=q[i]/tot;a+=p[i]*g[i]
                if g[i]<=0.: b+=p[i]
            M[t,j]=a;D[t,j]=b
    return M,D
@njit(cache=True)
def state(z,g,pri,lam):
    p=pri.copy()
    for t in range(len(z)): v=min(4.,max(-4.,z[t]));p=((1-lam)*p+lam*pri)*np.exp(-.5*(v-g)**2);p/=p.sum()
    return p
PR=prior((0,0.,.8,np.log(.5),-.2));R=np.random.default_rng(9)
for n,s in S.items():
    s=s.dropna();s=s[s.index<'2025-07-01']
    if n=='crash orders, contracts': s=s['2020-01-01':]
    A=round(len(s)/((s.index[-1]-s.index[0]).days/365.25));A=365 if A>300 else 252
    sparse=(s==0).mean()>.5
    sd=s.expanding(180).std().shift(2) if sparse else s.rolling(250,min_periods=180).std().shift(2)     # crash orders are idle most days: swing from all past days
    z=(s/sd.replace(0,np.nan)).dropna();z=z[np.isfinite(z)];e,p=filt_states(z.values,A);sr=float(s.mean()/s.std()*np.sqrt(A));y=pd.Series(e,z.index);live=z.index>='2022-01-01';w=pd.Series(shift2((e>0).astype(float),1.),z.index);u=(s/s.std()*10/np.sqrt(A))[z.index]
    d=boot(((w-1)*u)[live].resample('MS').sum(),L=3);h=boot(u[live].resample('MS').sum(),L=3);own=float(((w-1)*s[z.index])[live].mean()*A*100)
    x=dict(z=z.values,day=z.index,A=A,adm=int((~live).sum()),kz=np.zeros(len(z)),known={});B95=bayes(x);oth={k:float(((v-1)*s[z.index].values)[live].mean()*A*100) for k,v in dict(CUSUM=cusum(x,3),BAYES95=B95,fall3=fall(x,3),last3y=ndays(x,3)).items()}
    r=dict(first_day=str(z.index[0])[:10],sharpe=round(sr,2),hold_since_2022=h,stop_less_hold=d,own_points_a_year=round(own,2),others_own_points={k:round(v,2) for k,v in oth.items()},share_of_days_out=round(float(1-w[live].mean()),2),belief_end=round(float(e[-1]),2),chance_below_zero_end=round(float(p[-1]),2),lowest_belief_since_2022=round(float(y[live].min()),2),lowest_on=str(y[live].idxmin())[:10],first_out=str(w[live][w[live]==0].index[0])[:10] if (w[live]==0).any() else None)
    # months to notice: from the belief the filter really holds on 30 June 2025, future days = own days in 63-day blocks with the average replaced
    q0=state(z.values,G/np.sqrt(A),PR,1-np.exp(-.1/A));v=z.values.copy();ev=(v!=0) if sparse else np.ones(len(v),bool);m1=v[ev].mean();v0=np.where(ev,v-m1,0.);E1=ev.astype(float);T=12*A;i=R.integers(0,len(v)-63,(T//63+1,800));ix=(i[:,None,:]+np.arange(63)[None,:,None]).reshape(-1,800)[:T];N=v0[ix];Ev=E1[ix];r['sharpe_of_z']=round(float(z.mean()/z.std()*np.sqrt(A)),2)
    fst=lambda C:np.where(C.any(0),C.argmax(0),T)/A*12;qq=lambda x:[('>144' if v>=143.9 else round(float(v))) for v in np.quantile(x,[.25,.5,.75])]
    for lab,c in (('lives as before',1.),('lives at half',.5),('dead: earns nothing',0.),('dead: pays half back',-.5)):
        M,D=many(N+Ev*m1*c,G/np.sqrt(A),q0,PR,1-np.exp(-.1/A));du=fst(D>.5);de=fst(M<0);r[lab]=dict(doubtful_months=qq(du),dead_months=qq(de),said_doubtful_within_2y=round(float((du<24).mean()),2),said_dead_within_2y=round(float((de<24).mean()),2),said_dead_within_5y=round(float((de<60).mean()),2))
    S0=r['sharpe_of_z'];lim=lambda S1:(lambda I:(lambda b:round(12*(np.exp(-b)+b-1)/I))(brentq(lambda b:(np.exp(b)-b-1)/I-20,1e-9,60)))((S0-S1)**2/2);r['best in theory (one false alarm in 20 years), months: earns nothing / pays half back']=[lim(0),lim(-S0/2)]
    O[n]=r;KEEP[n]=(pd.Series(e,z.index),z);print('\n',n);[print('   ',k,v) for k,v in r.items()]
# the chosen learner as it stands: four engines as one family, equal swing each, 2022 on
Q=['Best MINT','regulated reserve (futures)','crash orders, contracts','catastrophe fund SHRIX'];LL=[]
for n in Q: e,z=KEEP[n];A=365;z=z[z.index>='2020-07-01'];LL.append(dict(name=n,fam='MINT',z=(z/(1 if n!='catastrophe fund SHRIX' else 1)).values,day=z.index,A=252 if n=='catastrophe fund SHRIX' else 365,adm=int((z.index<'2022-01-01').sum()),kz=np.full(len(z),.1),E=shift2(e.reindex(z.index).values,.5)))
P=lambda W:pd.DataFrame({x['name']:series(x,w) for x,w in zip(LL,W)}).mean(axis=1).dropna();h=P([np.ones(len(x['z'])) for x in LL]);sh=P(share(LL,[x['E'] for x in LL]));O['sharing among the four engines less equal swing, 2022 on, points at 10%']=dict(diff=boot(sh-h,L=3),equal=boot(h,L=3));print(O['sharing among the four engines less equal swing, 2022 on, points at 10%'])
json.dump(O,open('out/engines.json','w'),indent=1,default=float)
