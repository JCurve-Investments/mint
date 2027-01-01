import warnings;warnings.filterwarnings('ignore')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import analyse as A, events as E
import numpy as np,pandas as pd
P=E.P;D=P.diff()
T=pd.read_csv('/home/user/solve/out/event_days.csv');print(T.round(2).to_string())
for a,s in(('GOLD','2008-06-03'),('BTC','2020-01-02')):
  for x in('y2','real10'):
    d=D.loc[D.index.isin(E.FO),[a,x]].loc[s:].dropna(); b=np.polyfit(d[x],d[a],1)[0]; print(a,x,'FOMC days: perfect foresight of the yield move, % per year unlevered',round((abs(b*(d[x]-d[x].mean()))).mean()*8*100,2))
for a in('BTC','GOLD'):
    s=A.S[a]; W=P.loc[s['start']:,[a]+s['dr']].ffill(limit=2).resample('W-WED').last().diff().dropna()
    for x in s['dr'][:7] if a=='BTC' else ['dollar','real10','y2']:
        print(a,x,'weekly link by year',W.groupby(W.index.year).apply(lambda g:round(g[a].corr(g[x]),2)).to_dict())
W=P.loc['2020':].resample('W-WED').last().diff(); w=W[(W.index<'2020-02-20')|(W.index>'2020-04-15')]; print('BTC infl10 ex Mar20',round(w.BTC.corr(w.infl10),2),'real10',round(w.BTC.corr(w.real10),2),'nq',round(w.BTC.corr(w.shares_nq),2))
for a in A.res:
    t=A.res[a]
    for _,r in t.iterrows():
        f=lambda v,n=2:'n/a' if pd.isna(v) else f'{v:+.{n}f}'
        print(f"| {r.driver} | {f(r['day_move_per_sd_%'],1)} / {f(r['week_move_per_sd_%'],1)} ({r.wk_lo:+.1f} to {r.wk_hi:+.1f}) / {f(r['month_move_per_sd_%'],1)} | {r['alone_R2_week_%']:.0f} | {r['LMG_week_%']:.1f} ({r.LMG_lo:.0f}-{r.LMG_hi:.0f}) | {r['added_last_week_%']:.1f} | {r.beta_year_min:+.2f} to {r.beta_year_max:+.2f}; {r.years_opposite_sign}/{r.years} | {r.grade} | {f(r.same_day_link)} | {f(r.next_day_link)} ({r.next_day_se:.2f}) | {f(r.next_5d_link)} ({r.next_5d_se:.2f}) | {f(r.price_leads_driver_5d)} |")
