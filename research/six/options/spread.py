"""What takers really paid against the exchange's fair price, Bitcoin options, sampled hours December 2024 to June 2025 (side-marked prints)."""
from lib import *; import urllib.request,time
L=[]
for d in pd.date_range('2024-12-03','2025-06-24',freq='7D'):
    for hh in(8,15):
        t=int((d+pd.Timedelta(hours=hh)).timestamp()*1000)
        try: r=json.loads(urllib.request.urlopen(f'https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time?currency=BTC&kind=option&start_timestamp={t}&end_timestamp={t+7200000}&count=1000&sorting=asc',timeout=40).read())['result']['trades']
        except Exception as e: print(repr(e)); continue
        L+=[x for x in r if x['timestamp']<1751328000000]; time.sleep(.2)
T=pd.DataFrame(L); T=T[T.get('block_trade_id',pd.Series(index=T.index,dtype=object)).isna()]; p=T.instrument_name.str.split('-',expand=True); T['K']=p[2].astype(float); T['cp']=p[3]; T['exp']=pd.to_datetime(p[1],format='%d%b%y')+pd.Timedelta(hours=8); T['tau']=(T.exp-pd.to_datetime(T.timestamp,unit='ms')).dt.total_seconds()/864e2/365; S=T.index_price; m=T.K/S-1
def miv(r):
    try: return brentq(lambda s:bs(r.index_price,r.K,s,r.tau,r.cp)-r.mark_price*r.index_price,.02,5)
    except Exception: return np.nan
G={'30d at price':m.abs().lt(.05)&T.tau.between(20/365,45/365),'30d +10%':(T.cp=='C')&m.between(.06,.15)&T.tau.between(20/365,45/365),'90d':m.between(-.05,.15)&T.tau.between(60/365,130/365)}
for n,g in G.items():
    q=T[g].copy(); q['v']=[vega(a,b,.5,c) for a,b,c in zip(q.index_price,q.K,q.tau)]; q['half']=(q.price-q.mark_price)*q.index_price/q.v*np.where(q.direction=='buy',1,-1)*100
    print(n,'trades',len(q),'paid over fair value, volatility points: median %.2f mean %.2f, 90th %.2f; weighted by size %.2f'%(q.half.median(),q.half.mean(),q.half.quantile(.9),np.average(q.half,weights=q.amount)))
