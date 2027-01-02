"""Only counts and dates are printed, never prices."""
import json,subprocess,datetime as D
def get(u):
    r=subprocess.run(['curl','-s','-m','40','-w','\n%{http_code}',u],capture_output=True,text=True).stdout; b,c=r.rsplit('\n',1)
    try: return c,json.loads(b)
    except Exception: return c,b[:150]
ts=lambda s:int(D.datetime.fromisoformat(s).replace(tzinfo=D.timezone.utc).timestamp())
d=lambda t:D.datetime.fromtimestamp(t,D.timezone.utc).strftime('%Y-%m-%d %H')
def deri(n,a,b,res='1D'):
    c,j=get(f'https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name={n}&start_timestamp={ts(a)*1000}&end_timestamp={ts(b)*1000}&resolution={res}')
    if not isinstance(j,dict) or 'result' not in j: return print(n,c,str(j)[:150])
    t=j['result'].get('ticks',[]); v=j['result'].get('volume',[]); print('deribit',n,len(t),d(t[0]/1000) if t else '',d(t[-1]/1000) if t else '','days with trades',sum(x>0 for x in v))
def kra(n,a,b,k='trade',res='1d'):
    c,j=get(f'https://futures.kraken.com/api/charts/v1/{k}/{n}/{res}?from={ts(a)}&to={ts(b)}')
    if not isinstance(j,dict) or 'candles' not in j: return print(n,k,c,str(j)[:150])
    t=[x['time']/1000 for x in j['candles']]; print('kraken',k,n,len(t),d(t[0]) if t else '',d(t[-1]) if t else '','with trades',sum(float(x['volume'])>0 for x in j['candles']))
if __name__=='__main__':
    for n,a,b in(('ETH-27DEC19','2019-03-01','2019-12-28'),('ETH-25SEP20','2020-01-01','2020-09-26'),('ETH-29DEC23','2023-01-01','2023-12-30'),('ETH-27JUN25','2024-06-25','2025-06-28'),('BTC-29MAR19','2018-06-01','2019-03-30'),('BTC-28DEC18','2018-01-01','2018-12-29'),('SOL_USDC-27JUN25','2024-06-25','2025-06-28'),('XRP_USDC-27JUN25','2024-06-25','2025-06-28')): deri(n,a,b)
    for n,a,b in(('FI_XBTUSD_190329','2018-09-01','2019-03-30'),('FI_ETHUSD_190329','2018-09-01','2019-03-30'),('FI_ETHUSD_210326','2020-09-01','2021-03-27'),('FI_LTCUSD_210326','2020-09-01','2021-03-27'),('FI_XRPUSD_210326','2020-09-01','2021-03-27'),('FI_BCHUSD_210326','2020-09-01','2021-03-27'),('FI_ETHUSD_240628','2023-12-01','2024-06-29'),('FI_SOLUSD_240628','2023-12-01','2024-06-29'),('FF_ETHUSD_240628','2023-12-01','2024-06-29')):
        for k in('trade','mark'): kra(n,a,b,k)
