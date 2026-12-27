"""B3: does the 200-day rule complement crash orders, and does side income pay for its slow recovery? No parameter search."""
from designs import *; import json
a='2020'; d=(M2-M0)[a:]; raw=KC_[a:]; O={}; idx=d.index
def be(x,L=91): x=x.dropna(); g=(x.index-x.index[0]).days//L; b=x.groupby(g).mean(); return 36500*x.mean(),36500*b.std()/len(b)**.5
px=btc()[::4].reindex(DAYS); below=(px<px.rolling(200).mean()).astype(float).shift(1).fillna(0).gt(0)[a:]; on=pd.Series((W_ex(ma=0).mean(0)).reshape(len(DAYS),4).mean(1),DAYS).shift(1).fillna(0)[a:]>.02; bind=below&on
O['rule minus MINT, points a year']=be(d); O['links day, week, month (raw crash income)']=[d.corr(raw)]+[d.resample(r).sum().corr(raw.resample(r).sum()) for r in('W','ME')]
big=raw>=raw[raw>0].quantile(.8); near=big.astype(float).rolling(3,center=True,min_periods=1).max().gt(0)
O['crash paydays (top fifth of days with fills)']=dict(days=int(big.sum()),share_of_crash_income=raw[big].sum()/raw.sum(),rule_that_day_total=100*d[big].sum(),rule_day_before_to_after_total=100*d[near].sum(),mint_that_day_total=100*M0[a:][big].sum(),rule_total=100*d.sum(),share_below_200=float(below[big].mean()),rule_binding=float(bind[big].mean()))
for n,m in(('price above 200-day average',~below),('below, trend off (rule idle)',below&~on),('below, trend on (rule at work)',bind)):
    O[n]=dict(share_of_days=float(m.mean()),crash_income_share=float(raw[m].sum()/raw.sum()),crash_per_day_against_average=float(raw[m].mean()/raw.mean()),rule_minus_mint_total=100*d[m].sum(),mint_total=100*M0[a:][m].sum())
# recovery: falls of the 200-day book over 4%, days back to the old high, with cautious side incomes on top
def eps(x,th=.04):
    e=(1+x).cumprod(); pk=e.cummax(); q=1-e/pk; g=(pk!=pk.shift()).cumsum(); o=[]
    for k,z in q.groupby(g):
        if z.max()>th: lo=z.idxmax(); o.append(dict(start=str(z.index[0].date()),low=str(lo.date()),fall=round(100*z.max(),1),down=(lo-z.index[0]).days,back=(z.index[-1]-lo).days))
    return o
side={'MINT':M0,'200-day':M2,'200-day + crash cautious':M2+K-.075*.03/365*1,'200-day + crash as recorded':M2+KC_,'200-day, idle Bitcoin money in reserve +.5':M2+.5*(1-day(W1)).shift(1).fillna(0)*(.5/36500)}
for n,x in side.items():
    x=x[a:]; l=eps(x); O['recovery '+n]=dict(stats=stats(x),days_under_water=float((((1+x).cumprod()/(1+x).cumprod().cummax())<1-1e-9).mean()),longest=max(z['down']+z['back'] for z in l),episodes=l)
# the rebound the rule misses: 90 days after each low of MINT's falls, rule minus MINT, and side income in the same 90 days
q=[]
for l in eps(M0[a:],.06): s=slice(pd.Timestamp(l['low'])+pd.Timedelta('1D'),pd.Timestamp(l['low'])+pd.Timedelta('90D')); w=slice(l['start'],l['low']); q.append(dict(low=l['low'],mint_fall=l['fall'],rule_in_fall=100*d[w].sum(),rule_in_rebound=100*d[s].sum(),crash_in_fall_raw=100*raw[w].sum(),crash_in_rebound_raw=100*raw[s].sum(),crash_in_both_cautious=100*(K[w].sum()+K[s].sum()),reserve_in_both=(90+l['down'])*.25*.5/365))
O['falls of MINT over 6%']=q; f=lambda x:json.loads(json.dumps(x,default=float),parse_float=lambda v:round(float(v),3)); json.dump(f(O),open('../out/b3.json','w'),indent=1)
for k,v in f(O).items(): print(k,v)
