import sys;sys.path[:0]=['/home/user/w/r/research/grand/review','/home/user/w/r/research/grand/frontier']
from inc import *; import income as I
D=load();F,N,P,C,b=D;Z=I.load();f0,p0,v0,s0,t0=Z
j=lambda r:{k:round(v,2) for k,v in I.stat(r,Z[4],'2020').items()}
R={};r0,i0,_=I.book(Z);R['theirs']=j(r0)
f=pd.read_parquet(R_+'income/funding.parquet') if 0 else pd.read_parquet('/tmp/e8/raw/income/funding.parquet');print('dup funding',f.duplicated(['s','t']).sum())
# 1 funding stamped at 00:00 credited to a pair opened at that very moment -> move to previous day
Fa=F.reindex(p0.index)[f0.columns]; r1,i1,_=I.book((Fa,p0,v0,s0,t0));R['stamp_fixed']=j(r1);R['stamp_fixed_years']=st(r1['2020':])['yr']
r2,_,_=I.book((Fa,p0,v0,s0,t0),cost=.003);R['stamp_fixed_cost2']=j(r2);R['stamp_fixed_cost2_years']=st(r2['2020':])['yr']
# 2 zeroed days while held
o,pt,n,tr=run(D,trace=True);h=tr[tr.date>='2020'].copy()
h['x']=.75*(np.nan_to_num(h.rs)-np.nan_to_num(h.rp));z=h[(h.x.abs()/.75*.75>.3)|h.miss];print('zeroed/missing held');print(z.groupby('s').agg(a=('date','min'),n=('date','size'),x=('x','min')))
# coins that leave the panel while held: last day either leg is quoted
print('gap>3%:');print(h[h.gap.abs()>.03][['date','s','w','rs','rp','gap']].round(3).to_string())
# 3 drift rebalancing
h['drift']=h.w*.75*h.rs.abs();dr=h.groupby('date').drift.sum();R['drift_turnover_a_year']=float(dr.sum()/5.5);R['drift_cost_pts_a_year']=100*.0015*R['drift_turnover_a_year']
R['drift_by_year']={int(k):round(100*.0015*v/(.5 if k==2025 else 1),2) for k,v in dr.groupby(dr.index.year).sum().items()}
# 4 intraday margin
def look(M,off=0): 
    a=M.stack();return a
pc=P['c'].shift(); sc=C['c'].shift()
up=(P['h']/pc-1).stack().rename('up');sh=(C['h']/sc-1).stack().rename('sh');sl=(C['l']/sc-1).stack().rename('sl');pl=(P['l']/pc-1).stack().rename('pl')
for u in (up,sh,sl,pl): u.index.names=['date','s']; h=h.join(u,on=['date','s'])
L=(.25-.75*.025)/(.75*1.025);h['liq']=h.up>L;R['liq_threshold']=L
R['liq_pair_days']=int(h.liq.sum());R['liq_by_year']={int(k):int(v) for k,v in h.liq.groupby(h.date.dt.year).sum().items()};R['up_over_50pct']=int((h.up>.5).sum());R['up_over_100pct']=int((h.up>1).sum())
ext=np.where(h.liq,h.w*(.75*h.rs-.25)-h.basis,0);e=pd.Series(ext,h.date).groupby(level=0).sum().reindex(o.index).fillna(0)
R['no_topup_liquidated']=st(o+e);R['no_topup_days_over_1pct_loss']=int(((o+e)<-.01).sum());print((o+e).nsmallest(6).round(4))
ln=(h.w*.75*h.up).groupby(h.date).sum()/(h.w*.25).groupby(h.date).sum();R['cross_margin_worst_use_of_margin']=float(ln.max());R['cross_margin_days_over_90pct']=int((ln>.9).sum());print(ln.nlargest(5).round(2))
# 5 worst intraday mark, highs with highs, lows with lows
a=(h.w*.75*(h.sh-h.up)).groupby(h.date).sum();c=(h.w*.75*(h.sl-h.pl)).groupby(h.date).sum();E=(1+o).cumprod();pk=np.maximum(E.cummax(),1).shift(fill_value=1);Ep=E.shift(fill_value=1)
mk=1-Ep*(1+np.minimum(a,c).reindex(o.index).fillna(0).clip(upper=0))/pk;R['intraday_fall_bound']=100*float(mk.max());print(mk.nlargest(6).round(4))
# 6 dead coins
for k in ('LUNAUSDT','FTTUSDT','SRMUSDT','BNXUSDT','ANCUSDT'):
    q=h[h.s==k];print(k,k in P['c'],k in C['c'],len(q),(q.date.min(),q.date.max()) if len(q) else '')
print(h[(h.s=='LUNAUSDT')&(h.date>='2022-04-25')][['date','w','rs','rp','fund','gap']].round(4).to_string())
pp=set(P['c']);cc=set(C['c']);md=P['qv'].rolling(30,min_periods=30).median().rank(axis=1,ascending=False)['2020':];t30=md<=30;R['top30_slots_without_spot_name']=float(t30[[x for x in pp if x not in cc]].sum().sum()/t30.sum().sum());R['perps_ending_before_2025_06']=int((P['c'].apply(lambda x:x.last_valid_index())<pd.Timestamp('2025-06-25')).sum());R['perps']=len(pp)
for g in (.02,.5): R[f'gap_filter_{g}']=st(run(D,gapmax=g))
big=['BTCUSDT','ETHUSDT'];R['share_extra_2021']=None
print(json.dumps(R,default=float,indent=0) if 0 else R)
import json;json.dump(R,open('/home/user/w/run/review/attack.json','w'),default=float);o.to_pickle('o.pkl');h.to_pickle('h.pkl');r1.to_pickle('r1.pkl')
