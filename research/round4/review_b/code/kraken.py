# venue not used by the team: Kraken Futures linear contracts still listed (dead ones are not served)
import sys; sys.path.insert(0,'/home/user/mint/research/round4/review_b/code')
from launch import *
import urllib.request
from concurrent.futures import ThreadPoolExecutor
G=lambda u: json.load(urllib.request.urlopen(u,timeout=60))
I=[x for x in G('https://futures.kraken.com/derivatives/api/v3/instruments')['instruments'] if x['symbol'].startswith('PF_')]
def k(x):
    s=x['symbol']
    try: c=G(f'https://futures.kraken.com/api/charts/v1/trade/{s}/1d?from=1640995200&to=1751241600').get('candles',[])
    except Exception as e: return s,None
    z=pd.DataFrame(c); 
    if not len(z): return s,None
    z['t']=pd.to_datetime(z.time,unit='ms'); z=z[z.t<CUT].set_index('t')[['close','volume','high']].astype(float); return s,z[z.volume>0] if len(z) else None
with ThreadPoolExecutor(4) as p: K=dict(p.map(k,I))
K={s:z for s,z in K.items() if z is not None and len(z)>31}; print('contracts with candles',len(K)); out=[]
btc=K['PF_XBTUSD'].close
for s,z in K.items():
    if s=='PF_XBTUSD': continue
    d0=z.index[0]; i=d0+2*DAY; x=d0+30*DAY; b=s[3:-3]; b={'XBT':'BTC'}.get(b,b)
    bn=[D0.get(q+b+'USDT') for q in ('','1000','1000000')]; bn=min([q for q in bn if q is not None],default=pd.NaT)
    c=z.close.reindex(pd.date_range(d0,x)).ffill()
    if x>=CUT or not i in btc.index: continue
    p=1-c[x]/c[i]; mean=lambda q:(1+q[i+DAY:x].fillna(0)).prod()-1
    out.append(dict(s=s,d0=d0,p=p,btc=p+btc[x]/btc[i]-1-.004,alt=p+mean(BK)-.006,lead=(d0-bn).days if bn is not pd.NaT else np.nan,mx=z.high[i+DAY:x].max()/c[i]-1))
T=pd.DataFrame(out); T['m']=T.d0.dt.to_period('M'); T.to_csv(R+'kraken_ev.csv'); print(T.groupby('m').size().to_dict())
for nm,w in (('all',T.p.notna()),('all since 2023',T.d0>='2023'),('new: no Binance contract or Binance not older than 45 days',(T.lead.isna())|(T.lead<45)),('Binance contract older than 45 days, since 2023',(T.lead>=45)&(T.d0>='2023')),('older than 365, since 2023',(T.lead>365)&(T.d0>='2023')),('new, since 2023',((T.lead.isna())|(T.lead<45))&(T.d0>='2023'))): print(nm,'| vs BTC',sh(cl(T.btc[w],T.m)),'| vs old coins',sh(cl(T.alt[w],T.m)),'months',T.m[w].nunique())
print('no funding included on Kraken'); 
E2=pd.read_parquet(R+'ev.parquet').set_index('s'); T['b']=[next((q+s[3:-3]+'USDT' for q in ('','1000','1000000') if q+s[3:-3]+'USDT' in E2.index),None) for s in T.s]; J=T[T.b.notna()].copy(); J['bn']=E2.btc.reindex(J.b).values
w=J.lead.abs()<=45; print('same coins, first day within 45 days of Binance: Kraken',sh(cl(J.btc[w],J.m)),'Binance own window',sh(cl(J.bn[w],J.m)),'link',J.btc[w].corr(J.bn[w]).round(2),'median lead days',J.lead[w].median()); w=J.lead.abs()<=5; print('within 5 days: Kraken',sh(cl(J.btc[w],J.m)),'Binance',sh(cl(J.bn[w],J.m)))
on=E2.index.isin(J.b); e=E2[E2.p.notna()&(E2.d0>='2023')]; on=e.index.isin(J.b); print('Binance since 2023: coins also on Kraken',sh(cl(e.btc[on],e.m)),'coins not on Kraken',sh(cl(e.btc[~on],e.m)))
