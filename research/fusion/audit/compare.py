"""What explains the gap between the own account and the engine, and how much hangs on the choice of hour and of day count. Run after rebuild.py."""
import sys,os; OUT=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,OUT)
import engine_audit as A,rebuild as R
from engine_audit import *
from rules2 import _in3
O=[]
for z,n in((0,'Full Trend'),(1,'Full Trend gentler')):
    I=_in3(REAL,X0,VER['6']|V[n][1],{}); r,c,wb,wg=R.account(z); p=R.price('spliced'); print(n,'prices equal',np.abs(p/REAL.p[::6]-1).max(),'| Bitcoin sizes: largest difference',np.abs(wb[:len(I.wb)]-I.wb).max(),'gold',np.abs(wg-I.wg).max())
    e=lambda **k:go(n,REAL,**k)[0]; f=lambda x:(cagr(x[W1]),fall(x[W1]))
    for t,x,y in(('as published, crash income in',e(),R.account(z,crash=R.pd.read_csv('/home/user/mint/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True)['crash orders cautious'].reindex(R.DAY).fillna(0).values)[0].values),
        ('no crash orders',e(sw=dict(crash=0.)),r.values),('no crash orders, no trading costs or fees',e(sw=dict(crash=0.),x=dict(X0,mult=0.)),R.account(z,cost_b=0.,cost_g=0.,fee=0.,coinfee=0.)[0].values)):
        a,b=f(x),f(y); O.append(dict(version=n,comparison=t,engine=a[0],own=b[0],gap=b[0]-a[0],engine_fall=a[1],own_fall=b[1],daily_corr=np.corrcoef(x[W1],y[W1])[0,1],largest_day_gap=100*np.abs(x[W1]-y[W1]).max()))
O=pd.DataFrame(O); O.to_csv(OUT+'gap.csv',index=False,float_format='%.4f'); print(O.round(3).to_string())
# the four hours moved by 0 to 5 hours: same rules, own account, no crash income
H=[]; s0=R.SIX
for k in range(6):
    s=R.pd.concat([R.CB[R.CB.index<R.BN.index[0]],R.BN]); s=s[~s.index.duplicated(keep='last')]; s.index=s.index+pd.Timedelta('1h'); q=s.reindex(s0+pd.Timedelta(f'{k}h'),method='ffill').values; old=R.price; R.price=lambda kind,q=q:q
    for z in(0,1): x=R.account(z)[0]; a=R.m(x,'2020-01-01'); b=R.m(x,'2015-10-01'); H.append(dict(moved_hours=k,version='gentler' if z else 'Full Trend',ret=a[0],fall=a[1],ret15=b[0],fall15=b[1]))
    R.price=old
H=pd.DataFrame(H); H.to_csv(OUT+'hours.csv',index=False,float_format='%.3f'); print(H.pivot(index='moved_hours',columns='version').round(2).to_string())
# gold averages: calendar days against sessions, engine-free
for n_,k in(('calendar',True),('sessions',False)): w,g=R.gold(.2,k); x=pd.Series(np.r_[0,w[1:]*(g[1:]/g[:-1]-1)],R.DAY); print(n_,'gold half points a year since 2020',round(50*x['2020':'2025-06-26'].mean()*365,2),'since Oct 2015',round(50*x['2015-10-01':'2025-06-26'].mean()*365,2),'years',(50*x.groupby(x.index.year).sum()).round(1).to_dict())
