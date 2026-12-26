"""The 30 USD pairs with most dollars in the last two finished 15-day bars before each month."""
import json,calendar,pandas as pd
O=json.load(open('/home/user/w/data/r3/kraken/rank_raw.json'));NO=set('EUR GBP AUD CAD CHF JPY USDT USDC DAI PYUSD EURC USD1 EURCV EUROP EURQ EURR EURT FIDD AUSD RLUSD USDQ USDR USDD PAXG XAUT TBTC WBTC USDG USDS TUSD UST USDE USTC USDUC KRL LUSD SUSD EURA STETH WSTETH WETH CBBTC CBETH RETH XAUM MIM FRAX GUSD BUSD FDUSD'.split())
U={}
for p in pd.period_range('2020-08','2025-06',freq='M'):
    s=calendar.timegm((p.year,p.month,1,0,0,0));v={}
    for k,o in O.items():
        if o['ws'].split('/')[0] in NO or not o['bars']: continue
        b=[x for x in o['bars'] if x[0]+1296000<=s and x[0]+3*1296000>s]
        if len(b)==2 and min(x[2] for x in b)>0: v[k]=sum(x[1] for x in b)
    U[str(p)]=sorted(v,key=lambda k:-v[k])[:30]
    if p.month in(2,8) or str(p)=='2021-05': print(p,len(v),[O[k]['ws'][:-4] for k in U[str(p)]],round(v[U[str(p)][0]]/1e6),round(v[U[str(p)][-1]]/1e6,2))
json.dump(U,open('../out/universe.json','w'));json.dump({k:O[k]['ws'] for q in U.values() for k in q},open('../out/names.json','w'));print('no answer',[o['ws'] for o in O.values() if not o['bars']][:50],len(O))
