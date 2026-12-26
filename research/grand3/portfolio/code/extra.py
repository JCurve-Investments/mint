"""Later cycles: puts on the coin only while the trend holds it; planning level and chances; lows inside the day; a hypothetical Indian tax case."""
from designs import *; import json
from scipy.stats import norm
a='2020'; t=BL.reindex(D20); O={}; w1=shrunk(risk=.082); B=build(w1); D5=B['D5 joint'].reindex(D20)
# ---- cycle 3: puts (real first prices from floor.py), coin of GROWTH insured month by month
A=pd.read_csv('/home/user/w/run/r3/portfolio/options.csv',parse_dates=['ex','d0']); hourly=pd.read_csv(X.R+'grand_reg/cb_BTC-USD.csv'); cb=pd.Series(hourly.c.values,pd.to_datetime(hourly.t+3600,unit='s')).sort_index(); cb=cb[~cb.index.duplicated()&(cb.index<=T('2025-07-01'))]; at=lambda z:float(cb.asof(z))
wc=pd.Series(W1.mean(0).reshape(len(DAYS),4).mean(1),DAYS); P_=A[(A.c=='P')&(A.ex>='2020')&(A.n>=14)].sort_values('d0')
def bs(S,k,s,T_):
    if T_<=0: return max(k-S,0)
    q=(np.log(S/k)+s*s*T_/2)/(s*T_**.5); return k*norm.cdf(-(q-s*T_**.5))-S*norm.cdf(-q)
h=pd.Series(0.,D20); free=T('2020-01-01'); rolls=0; tot=0
for z in P_.itertuples():
    if z.d0<free or not z.trend or z.ex>END: continue
    S=at(z.d0+pd.Timedelta('12h')); K0=z.k*S; size=.45*wc[z.d0]; lo,hi=.05,3.
    for _ in range(40): m=(lo+hi)/2; lo,hi=(m,hi) if bs(S,K0,m,z.n/365)<z.prem*S else (lo,m)
    days=pd.date_range(z.d0,z.ex.normalize()); v0=z.prem*S; u=size/S; prev=v0
    for d in days:
        e=d+pd.Timedelta('24h'); val=max(K0-at(z.ex),0) if d==z.ex.normalize() else bs(at(e),K0,lo,(z.ex-e).total_seconds()/86400/365)
        if d in h.index: h[d]+=u*(val-prev)
        prev=val
    h[z.d0]-=size*(z.cost-z.prem); free=z.ex.normalize()+pd.Timedelta('1D'); rolls+=1; tot+=size*(z.pay-z.cost)
Gp=GROWTH.reindex(D20)+h; O['GROWTH with near-the-money puts on its coin while the trend is on']=dict(rolls=rolls,cost_points_a_year=100*tot/5.5,stats=stats(Gp),before_2022=stats(Gp[:'2021']),since2022=stats(Gp['2022':]),against_rival=versus(Gp,M2.reindex(D20),falls=False))
# ---- planning level
def cut(x): return x-(np.log1p(x[a:]).mean()-np.log(1.14)/365)
F=1/36500; Kp=K.reindex(D20); c0,c2,c4,q1,q4=[cut(x).reindex(D20) for x in(M0,M2,M4,R1,R4)]; idle=(.25*(1-day(W4))).clip(lower=0).shift(1).fillna(0).reindex(D20); us=np.minimum(.1,idle)
PL={'MINT':c0-.5*F,'MINT + 200-day':c2-.5*F,'60% MINT + T-bills':.6*(c0-.5*F)+.4*t,'CORE':.6*q1+.2*RES.reindex(D20)+.1*CAT.reindex(D20)+Kp-.1*F,'GROWTH':.9*c2+Kp-.55*F,'D5 (SPREAD)':.5*c4+.5*q4+Kp*us/.1-us*.0225/365-.25*F,'D1':w1['ex']*c4+w1['reg']*q4+w1['cat']*CAT.reindex(D20)+(.9-sum(w1.values()))*t+Kp-.27*F}
PA={'MINT':M0,'MINT + 200-day':M2,'60% MINT + T-bills':.6*M0+.4*TB,'CORE':CORE,'GROWTH':GROWTH,'D5 (SPREAD)':D5,'D1':B['D1 shrunk weights']}
J=rng_ix(len(D20),3000,91,33); goals=[(30,1),(30,3),(30,5),(25,5),(25,10),(20,5),(15,5),(10,3)]
def ch(x):
    y=x.reindex(D20).values[J]; r,f=cagr(y),fall(y); return dict(middle=[np.median(r),np.median(f)],ret_90=[np.quantile(r,.05),np.quantile(r,.95)],fall_9_in_10=np.quantile(f,.9))|{f'{u}/{v}':float(((r>=u)&(f<v)).mean()) for u,v in goals}
O['planning level']={k:dict(stats=stats(v),blocks=ch(v)) for k,v in PL.items()}; O['past level, blocks']={k:ch(v) for k,v in PA.items()}
# planning gain of D5 against GROWTH: mostly the smaller loss at one company
# ---- crash orders at zero and one point: what D5 and GROWTH become
for q_ in(-.265,0.,1.):
    k2=crash(q_).reindex(D20); O[f'crash orders at {q_:+.2f} a year']={'GROWTH':stats(.9*M2.reindex(D20)+k2),'D5':stats(.5*M4.reindex(D20)+.5*R4.reindex(D20)+k2*us/.1-us*.0225/365),'D4':stats(M2.reindex(D20)+k2-.00225/365)}
O['crash dollars ready in D5']=dict(mean=float(us.mean()),days_below_10=float((us<.0999).mean()))
# ---- lows inside the day: coin low of the UTC day times yesterday's coin share, gold's bad days taken in the same hour
hl=pd.Series(hourly.l.values,pd.to_datetime(hourly.t,unit='s')); lo=hl[hl.index<T('2025-07-01')].resample('D').min(); op=pd.Series([at(d) for d in D20],D20); low=(lo.reindex(D20)/op-1).clip(upper=0)
gr=gld().pct_change().reindex(D20).fillna(0).clip(upper=0); ce=day(W1).reindex(D20); ce4=day(W4).reindex(D20); cr=Rw4.reindex(D20); gs=WG.shift(1).reindex(D20)
def deep(x,coin,gold,cr_=0.):
    e=(1+x.reindex(D20)).cumprod(); p=e.shift(1).fillna(1); l=p*(1+coin*low+gold*gr-cr_); return 100*float((1-l/np.maximum(e.cummax().shift(1).fillna(1),1)).max())
O['worst fall with lows inside the day']={'MINT + 200-day':deep(M2,.5*ce,.5*gs),'GROWTH':deep(GROWTH,.45*ce,.45*gs),'CORE':deep(CORE,.3*Rw1.reindex(D20),.3*gs),'D5':deep(D5,.25*ce4+.25*cr,.5*gs)}
# ---- hypothetical Indian tax case on the exchange form: 31.2% on every winning coin holding period, no set-off; funds: 31.2% on the year's net gain, losses carried
p=mint(W1,WG,parts=True).reindex(D20); coin=p.b_gain+p.b_cost+p.b_drift; hold=ce>.001; pid=(hold!=hold.shift()).cumsum(); g_=coin.groupby(pid).sum(); fund=reg_acct(Rw1,RG,BL).reindex(D20)
tax_ex=.312*g_.clip(lower=0).sum(); rest=(M2.reindex(D20)-coin).groupby(D20.year).sum(); x=M2.reindex(D20).copy(); last=pd.Series(D20,D20).groupby(pid).last()
for k_,d in last.items(): x[d]-=.312*max(g_[k_],0)
for y_,v in rest.items(): x[x.index[x.index.year==y_][-1]]-=.312*max(v,0)
f_=fund.copy(); carry=0.
for y_,v in fund.groupby(D20.year).sum().items(): net=v+carry; f_[f_.index[f_.index.year==y_][-1]]-=.312*max(net,0); carry=min(net,0)
O['hypothetical Indian resident, tax only']={'exchange form before':stats(M2.reindex(D20)),'exchange form after':stats(x),'fund form before':stats(fund),'fund form after':stats(f_),'1% withheld on each coin sale, points a year':100*float(.5*np.abs(np.diff(ce.values,prepend=0)).sum()/2*.01/5.5)}
j=lambda x:json.loads(json.dumps(x,default=float),parse_float=lambda v:round(float(v),3)); json.dump(j(O),open('../out/extra.json','w'),indent=1)
for k,v in j(O).items(): print('##',k,json.dumps(v))
