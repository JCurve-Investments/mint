import json,subprocess,pandas as pd,time
S='PHYS CEF SGOL IAU GLDM GLD BAR PSLV SIVR SLV SPPP PPLT PALL GBTC ETHE ETCG LTCN BCHG GC=F SI=F GCZ25.CMX GCZ26.CMX GCZ27.CMX GCZ28.CMX SIZ25.CMX SIZ26.CMX'.split(); R=[]
for s in S:
    p=f'/tmp/payers/yh/{s}.json'; subprocess.run(['curl','-s','-A','Mozilla/5.0',f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1230768000&period2=1751328000&interval=1d&events=div,split','-o',p]); r=json.load(open(p))['chart']['result'][0]; q=r['indicators']['quote'][0]
    d=pd.DataFrame(dict(o=q['open'],h=q['high'],l=q['low'],c=q['close'],v=q['volume'],a=r['indicators']['adjclose'][0]['adjclose']),index=pd.to_datetime(r['timestamp'],unit='s').tz_localize('UTC').tz_convert('America/New_York').normalize().tz_localize(None)); d=d[(d.index<'2025-07-01')&d.c.notna()]; d=d[~d.index.duplicated()]; d['s']=s; R.append(d); print(s,len(d),r.get('events',{}).get('dividends',{}).__len__())
pd.concat(R).to_parquet('/tmp/payers/yh.parquet')
