"""Part 3a: falls inside the day; late fills; nights and weekends of the fund form."""
from base import *; import warnings; warnings.filterwarnings('ignore')
M=real(); m=mint(M); W0=M.books; l,W2,_,_=long200(M); G,C_,H,dly=mixes(); O={}
hh=hourly(); m1=pd.read_parquet(f'{RAW}/t3/btc1m.parquet'); t=pd.to_datetime(m1.t.values*60,unit='s'); m1=pd.Series(m1.c.values,t); m1=cutc(m1[~m1.index.duplicated()]); mi=pd.date_range('2019-12-31',END-pd.Timedelta('1min'),freq='min'); m1=m1.reindex(mi).ffill()
y=pd.read_parquet(f'{RAW}/tech1/yahoo.parquet',columns=['date','m','l','c']); y=y[y.m=='GC=F']; y.index=pd.to_datetime(y.date.values); y=cutc(y); gl=(y.l/y.c.shift(1)-1).clip(upper=0,lower=-.12)
def ev(rday,within,cl,start,gold_low):
    """within: DataFrame-free arrays by mark: day number i, profit since day start (without gold). rday closing returns. Returns falls at closes, at marks (gold at last close), gold low at the same moment, from highs inside the day"""
    e=np.r_[1.,np.cumprod(1+rday)]; i,x=within; pk=np.maximum.accumulate(e); a=1-e[1:]/pk[1:]; low=pd.Series(x).groupby(i).min().reindex(range(len(rday))).fillna(0).values; hi=pd.Series(x).groupby(i).max().reindex(range(len(rday))).fillna(0).values
    b=1-e[:-1]*(1+np.minimum(low,0))/pk[:-1]; g=1-e[:-1]*(1+np.minimum(low+gold_low,0))/pk[:-1]; ph=np.maximum.accumulate(np.r_[1.,np.maximum(e[:-1]*(1+np.maximum(hi,0)),e[1:])]); h=1-e[:-1]*(1+np.minimum(low+gold_low,0))/ph[:-1]
    q=int(np.argmax(np.maximum(a,g))); wd=int(np.argmin(low)); return dict(closes=100*a.max(),inside_day=100*max(b.max(),a.max()),gold_low_too=100*max(a.max(),g.max()),from_highs_inside_day=100*max(h.max(),a.max()),worst_day_close=-100*rday.min(),worst_moment_from_day_start=-100*low.min(),worst_moment_day=str(start[wd].date()))
def marks6(w6,share,p6,P,day0):
    """profit since the day's start at every mark of price series P (index), positions w6 on the 6-hour grid starting day0 00:00"""
    k=((P.index-day0)//pd.Timedelta('6h')).values; g=share*w6*np.r_[np.diff(p6)/p6[:-1]][:len(w6)]; cs=np.cumsum(g.reshape(-1,4),1); prior=np.c_[np.zeros(len(cs)),cs[:,:3]].ravel(); return k//4,prior[k]+share*w6[k]*(P.values/p6[k]-1)
def run(name,rs,w6,share,p6,day0,goldw,src,a):
    P=(m1 if src=='minutes' else hh.l)[a:]; d=pd.date_range(a,'2025-06-30'); i,x=marks6(w6,share,p6,P,day0); off=(T(a)-day0).days; gs=.5 if name.startswith('MINT') else .45; g=(goldw.reindex(d).values*gl.reindex(d).fillna(0).values)*gs; O[f'{name}, {src} from {a}']=ev(rs[a:].values,(i-off,x),None,d,g)
d0=M.days[0]; r1,r2=account(M,m,start=None),account(M,l,start=None); pg=lambda c:pd.Series(np.r_[0,c['wg'][:-1]],M.days)
for a,src in((START,'hourly lows'),(A20,'hourly lows'),(A20,'minutes')): run('MINT',r1,m['wb'],.5,M.p6,d0,pg(m),src,a); run('MINT + 200-day',r2,l['wb'],.5,M.p6,d0,pg(l),src,a)
pX=np.r_[H.X.btc().values,M.p6[-1]]
for src in('hourly lows','minutes'): run('GROWTH',G.sum(axis=1),H.wb6_g,.45,pX,d0,H.wg_g.shift(1).fillna(0),src,A20)
# CORE: day d runs from 16:00 New York on d-1 to 16:00 on d
cut=pd.DatetimeIndex(H.R.CAL+pd.Timedelta(hours=16)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None); px=H.px16; hp=H.w_c_full.shift(1).fillna(0)
for src in('hourly lows','minutes'):
    P=(m1 if src=='minutes' else hh.l)[A20:]; j=np.searchsorted(cut.values,P.index.values,side='right'); ok=j<len(cut); j=j[ok]; x=.3*hp.values[j]*(P.values[ok]/px.values[j-1]-1); off=(T(A20)-H.R.CAL[0]).days; k=j>=off; d=pd.date_range(A20,'2025-06-30'); O[f'CORE, {src} from {A20}']=ev(C_.sum(axis=1).values,(j[k]-off,x[k]),None,d,.3*H.wg_c.values*gl.reindex(d).fillna(0).values)
for k,v in O.items(): print(k,clean(v))
# ---------- late fills, MINT + bench rule, minutes from 2020
Z={}; w=m['wb']; tr=np.diff(w,prepend=0.); k0=int((T(A20)-d0)/pd.Timedelta('6h')); idx=np.flatnonzero(tr!=0); idx=idx[(idx>=k0)&(idx<len(w)-1)]; at=M.t6[:-1][idx]; p0=m1.reindex(at-pd.Timedelta('1min')).values; pm=M.p6[idx]; print('minute close against 6-hour mark, median gap %',100*np.median(np.abs(p0/pm-1)))
yrs=(END-T(A20)).days/365
for q in(1,5,15,60,360): z=m1.reindex(at+pd.Timedelta(minutes=q-1),method='ffill').values/pm-1; g=-.5*tr[idx]*z*100; Z[f'{q} minutes late']=dict(points_a_year=g.sum()/yrs,se=g.std()*len(g)**.5/yrs,buys=g[tr[idx]>0].sum()/yrs,sells=g[tr[idx]<0].sum()/yrs,worst_single=g.min())
roll=np.array([[m1[a:a+pd.Timedelta('59min')].max(),m1[a:a+pd.Timedelta('59min')].min()] for a in at]); z=np.where(tr[idx]>0,roll[:,0],roll[:,1])/pm-1; g=-.5*np.abs(tr[idx])*np.abs(z)*100; Z['worst price of the next hour']=dict(points_a_year=g.sum()/yrs,worst_single=g.min()); Z['orders a year']=len(idx)/yrs
O['late fills']=Z; [print(k,clean(v)) for k,v in Z.items()]
# ---------- fund form (CORE): holding over nights, weekends, holidays
R=H.R; ses=[d for d in R.SES if d>=T('2020-01-01')]; f=lambda h,mm=0:pd.DatetimeIndex([d+pd.Timedelta(hours=h,minutes=mm) for d in ses]).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None); c=m1.reindex(f(16),method='ffill').values; o=m1.reindex(f(9,30),method='ffill').values; gap=o[1:]/c[:-1]-1; dd=np.array([(b-a).days for a,b in zip(ses[:-1],ses[1:])]); ww=H.w_c_full.reindex(pd.DatetimeIndex(ses)).values[:-1]; L={}
lo=np.array([m1[a:b].min() for a,b in zip(f(16)[:-1],f(9,30)[1:])])/c[:-1]-1
for nm,k in(('one night',dd==1),('weekend and holiday',dd>1)): z=30*ww*gap; L[nm]=dict(n=int(k.sum()),bitcoin_worst_gap=100*gap[k].min(),bitcoin_1pct=100*np.quantile(gap[k],.01),worst_loss_core_pts=z[k].min(),when=str(ses[int(np.flatnonzero(k)[np.argmin(z[k])])].date()),sum_of_losses_a_year=z[k][z[k]<0].sum()/yrs,net_a_year=z[k].sum()/yrs,worst_low_while_shut_pts=(30*ww*lo)[k].min())
day=30*np.r_[ww]*(c[1:]/o[1:]-1); L['share market open (6.5 hours)']=dict(sum_of_losses_a_year=day[day<0].sum()/yrs,net_a_year=day.sum()/yrs,worst_loss_core_pts=day.min()); L['share of time shut']=float(1-6.5*len(ses)/(24*(END-T(A20)).days))
O['nights and weekends of the fund form']=L; [print(k,clean(v)) for k,v in L.items()]
json.dump(clean(O),open(OUT+'inside.json','w'),indent=1)
