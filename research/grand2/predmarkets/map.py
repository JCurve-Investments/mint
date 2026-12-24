"""calibration map. usage: map.py design|late"""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from lib import *
which=sys.argv[1]; a,b=('2021-01-01','2024-06-30') if which=='design' else ('2024-06-24','2025-06-30')
t=cached(which).sort_values('ts',kind='stable'); print(len(t),'trades',t.ticker.nunique(),'contracts',t.event.nunique(),'events',t.day.nunique(),'days, $m paid',round((t.n*t.c).sum()/1e8,1))
t['band']=pd.cut(t.c,BANDS,labels=BN); t['hb']=pd.cut(t.hrs,[0,1,6,24,168,1e9],labels=['<1h','1-6h','6-24h','1-7d','>7d'])
t['f']=tfee(t.c); t['g']=t.win*100-t.c
R=[]
def rep(x,lab):
    # each contract-side-band once, at the FIRST trade in the band (amendment 1: the mean over later trades looks ahead)
    q=x.drop_duplicates(['ticker','yes','band'])
    for bd,y in q.groupby('band',observed=True):
        if len(y)<100: continue
        m,se,k=cl(y.g,np.ones(len(y)),y.event); m2,se2,kd=cl(y.g,np.ones(len(y)),y.day)
        z=x[x.band==bd]; mw,sw,_=cl(z.g,z.n,z.day)
        R.append(dict(split=lab,band=bd,contracts=len(y),events=k,days=kd,price=y.c.mean(),win=(y.g+y.c).mean(),taker_gross=m,se_event=se,se_day=se2,taker_net=m-y.f.mean(),maker_ret=-m/(100-y.c.mean())*100,vol_taker_gross=mw,vol_se=sw,usd_m=(z.n*z.c).sum()/1e8))
rep(t,'all')
for c,x in t.groupby('cat',observed=True): rep(x,'cat:'+c)
for c,x in t.groupby('hb',observed=True): rep(x,'time:'+str(c))
for c,x in t.groupby(t.close.dt.strftime('%Y')): rep(x,'year:'+c)
r=pd.DataFrame(R); r.to_csv(__file__.rsplit('/',1)[0]+f'/out/map_{which}.csv',index=False,float_format='%.3f')
pd.set_option('display.width',220,'display.max_rows',500); print(r[r.split.str.match('all|time|year')].drop(columns=['events']).round(2).to_string(index=False))
print(t.groupby('cat',observed=True).agg(events=('event','nunique'),tr=('c','size'),n=('n','sum')).sort_values('n'))
