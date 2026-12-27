"""CoinMetrics community daily reference prices. Selection by names and dates only (PLAN)."""
import json,re,time,urllib.request,pandas as pd,glob
O=json.load(open('/tmp/run/plan/o.json')); used=set(s[:-4].lower() for s in pd.read_parquet('/tmp/e8/raw/income/coins.parquet').s.unique()); used|={re.sub('^(1000+|1m)','',u) for u in used}
for n in pd.read_csv('/home/user/mint/research/refine/decide/out/unused_markets.csv').name: used.add(re.sub('^B:|-USD$','',n).lower())
alias={'miota':'iota','gnt':'glm','bcd':'x','rad':'rad','cat':'x','nas':'nas'}; bad=set('usdt usdc dai sai gusd husd tusd cusd frax lusd eurt tryb pax renbtc hbtc steth msol stsol weth wbtc xaut paxg usdd buidl ampl leo bsv_ eurc ageur mim ust usdk hedg avaxp avaxx avaxc'.split())
base=lambda a:a.split('_')[0]; T=pd.Timestamp
def days(a,b): return (min(T(b),T('2025-06-30'))-T(a)).days+1
U1=[a for a,s,e,_ in O if '_' not in a and '.' not in a and base(a) not in used and alias.get(a,a) not in used and a not in bad and days(s,e)>=1000]
U2=[a for a,s,e,_ in O if '_' not in a and a!='btc' and a not in bad and (T('2017-08-01')-T(s)).days>=700]
if __name__=='__main__':
    print(len(U1),U1); print(len(U2),U2); R=[]
    for a in sorted(set(U1)|set(U2)|{'btc','eth'}):
        u=f'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={a}&metrics=PriceUSD&frequency=1d&end_time=2025-06-30&page_size=10000'
        for k in range(4):
            try: d=json.load(urllib.request.urlopen(u,timeout=60))['data']; break
            except Exception as x: print(a,repr(x)[:120]); time.sleep(5); d=[]
        if d: R.append(pd.DataFrame(dict(s=a,d=[x['time'][:10] for x in d],p=[float(x['PriceUSD']) if x.get('PriceUSD') else None for x in d])))
        time.sleep(.65)
    R=pd.concat(R); R.d=pd.to_datetime(R.d); R=R[R.d<'2025-07-01']; assert R.d.max()<T('2025-07-01'); R.to_parquet('/tmp/e8/raw/r4_plan/cm.parquet'); print(R.groupby('s').p.count().describe())
