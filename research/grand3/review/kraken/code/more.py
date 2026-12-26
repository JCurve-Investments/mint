"""Second look: the 4% filter, the order of days, the gate and lists rebuilt, false-pass rate, missed winners, planning figure."""
import sys;sys.dont_write_bytecode=True
import numpy as np,pandas as pd,json,calendar
from scipy import stats
from mine import *
from ana import bucket,ep,dd
print('\n======== more');O={}
r=pd.read_parquet('/home/user/w/run/r3/rev_kraken/fills.parquet');y=r[(r['var']=='plan')&(r.form=='C')].copy();y['net']=100*y.w*(y.raw-.012);BK=pd.read_parquet(D+'fills_bin.parquet')
print('32 days are the first 32 of the drawn order',set(J['order'][:32])==set(DAYS))
# filter
q=BL[BL.day.isin(DAYS)];y['dip']=[(lambda z:z.dip.iloc[0] if len(z) else np.nan)(q[(q.k==k)&(q.a<=t)&(q.b+7>=t)]) for k,t in zip(y.k,y['at'])]
z=y.assign(b=pd.cut(y.dip,[-1,-.12,-.08,-.06,-.05,-.04]));n=q.assign(b=pd.cut(q.dip,[-1,-.12,-.08,-.06,-.05,-.04])).groupby('b',observed=False).size();print(pd.DataFrame(dict(pair_blocks=n,fills=z.groupby('b',observed=False).size(),raw=(100*z.raw).groupby(z.b,observed=False).mean().round(1),net=z.groupby('b',observed=False).net.sum().round(2))),'no Binance',int(y.dip.isna().sum()))
# gate and list again
for m in('2021-05','2022-05','2024-08'):
    X=np.load(F2+f'b_{m}.npy',mmap_mode='r');c=pd.DataFrame(np.asarray(X[:,:,3],float).T);a=c.ffill(limit=30);dn=(a/a.shift(15)-1<-.02).sum(axis=1)/a.notna().sum(axis=1);t0=calendar.timegm((*map(int,m.split('-')),1,0,0,0))//60;g=set((np.flatnonzero(dn.values>=.25)+2+t0).tolist());w=set(t for d in J['gate'] if d[:7]==m for t in J['gate'][d]);days={t//1440 for t in w};g={t for t in g if t//1440 in days};print('gate',m,'theirs',len(w),'mine',len(g),'both',len(w&g))
# false passes: real fills with their mean taken out, episodes drawn again
s=np.bincount(bucket(y.tf),weights=y.net,minlength=len(dd));e=np.bincount(ep,weights=s)[1:];cn=np.bincount(ep,weights=np.bincount(bucket(y.tf),minlength=len(dd)))[1:];e0=e-cn*e.sum()/cn.sum();g=np.random.default_rng(1);h=g.integers(0,18,(40000,18));t=e0[h].mean(1)/e0[h].std(1,ddof=1)*18**.5;O['false pass rate at .025']=float((stats.t.sf(t,17)<.025).mean());print('false pass rate',O['false pass rate at .025'],'demeaned episodes',e0.round(2))
# recentred bootstrap p
O['bootstrap p']=float(((e-e.mean())[h].sum(1)>=e.sum()).mean());print('recentred bootstrap p',O['bootstrap p'],'plain bootstrap 95%',np.percentile(e[h].sum(1),[2.5,97.5]).round(2))
# winners missed
for miss in(.3,.5,.7): v=y.net.where(y.net<0,y.net*(1-miss)).sum();print('winners missed',miss,'sum',round(v,2));O[f'missed {miss}']=v
# ratio away from the best
b=BK[BK.form=='C'];bn=100*b.w*(b.raw-.012);bd=pd.to_datetime(b.t*60,unit='s').dt.strftime('%Y-%m-%d');bi=np.array([bn[bd==d].sum() for d in DAYS]);o=np.argsort(-bi);
for k in(0,3,5,8,12): print('ratio without Binance\'s best',k,'days',round(s[o[k:]].sum()/bi[o[k:]].sum(),2),'Binance sum left',round(bi[o[k:]].sum(),2))
since=b.t*60>=1640995200;ds=bn[since].groupby(bd[since]).sum().sort_values(ascending=False);print('since 2022, Binance same coins, a year',round(ds.sum()/3.5,2),'best days',ds.head(5).round(2).to_dict(),'without best 1, 3',round(ds[1:].sum()/3.5,2),round(ds[3:].sum()/3.5,2),'days',len(ds));gg=np.random.default_rng(2)
dt=pd.to_datetime(ds.sort_index().index);ek=np.cumsum(np.r_[True,np.diff(dt)>=np.timedelta64(3,'D')]);ev=np.bincount(ek,weights=ds.sort_index().values)[1:];se=ev.std(ddof=1)*len(ev)**.5/3.5;print('error since 2022',round(se,2),'episodes',len(ev))
t=pd.to_numeric(pd.read_csv('/home/user/w/data/p226/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce');a,b2=t['2020-08':'2025-06'].mean(),t['2022':'2025-06'].mean();hard=r[(r['var']=='hard')&(r.form=='C')];hs=(hard.w*(hard.raw-.012)).sum()*100/y.net.sum();inc=ds.sum()/3.5
print('T-bill',round(a,2),round(b2,2),'hard share',round(hs,2));P=dict(theirs=inc/2-.27,right_interest=inc/2-.1*b2,and_hard=inc*hs/2-.1*b2,low=(inc-1.96*se)*hs/2-.1*b2,high=(inc+1.96*se)/2-.1*b2,no_idle=inc*hs/2);P={k:round(float(v),2) for k,v in P.items()};print('planning',P);O['planning']=P;O['since2022']=[inc,se]
# all twenty orders in one falling market
y=y.sort_values('tf');op=[(((y.tf<=t))&(y.tf>t-14400)).sum() for t in y.tf];print('most C orders within four hours',max(op),'account at work %',.5*max(op))
json.dump(O,open('../out/more.json','w'),indent=1,default=float)
