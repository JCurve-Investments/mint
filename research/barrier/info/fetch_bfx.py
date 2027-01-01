"""Bitfinex margin longs/shorts, minute archive walked backwards from 30 June 2025, kept hourly (last minute reading of the hour)."""
import subprocess,json,time,pandas as pd,sys
for side in sys.argv[1:]:
    end=1751327999000; out=[]
    while True:
        u=f'https://api-pub.bitfinex.com/v2/stats1/pos.size:1m:tBTCUSD:{side}/hist?limit=10000&end={end}'
        for k in range(8):
            try: j=json.loads(subprocess.run(['curl','-s','-m','60',u],capture_output=True).stdout)
            except Exception: j=['error']
            if not(j and j[0]=='error'): break
            time.sleep(20)
        if not j or j[0]=='error': print('stop',side,end,j[:3]); break
        d=pd.DataFrame(j,columns=['t','v']); d['h']=d.t//3600000; out.append(d.sort_values('t').groupby('h').last().reset_index()); end=int(d.t.min())-1
        if len(out)%40==0: print(side,pd.Timestamp(end,unit='ms'),flush=True)
        time.sleep(1.2)
    x=pd.concat(out).sort_values('t').drop_duplicates('h',keep='last'); x.to_parquet(f'/tmp/binfo/bfx/{side}.parquet'); print(side,len(x),pd.Timestamp(x.t.min(),unit='ms'),pd.Timestamp(x.t.max(),unit='ms'),flush=True)
