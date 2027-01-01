"""Weekly readings (last minute of each Sunday, UTC) of Bitfinex margin longs and shorts for other coins; 6 Nov 2016 to 29 June 2025."""
import subprocess,json,time,pandas as pd,sys
W=pd.date_range('2016-11-06','2025-06-29',freq='7D')+pd.Timedelta(days=1)
for c in sys.argv[1:]:
    for side in('long','short'):
        o=[]
        for w in W:
            e=w.value//10**6-1000; u=f'https://api-pub.bitfinex.com/v2/stats1/pos.size:1m:t{c}USD:{side}/hist?limit=1&end={e}'
            for k in range(8):
                try: j=json.loads(subprocess.run(['curl','-s','-m','30',u],capture_output=True).stdout)
                except Exception: j=['error']
                if not(j and j[0]=='error'): break
                time.sleep(15)
            if j and j[0]!='error' and e-j[0][0]<2*864e5: o.append((w,j[0][0],j[0][1]))
            time.sleep(.45)
        pd.DataFrame(o,columns=['w','t','v']).to_parquet(f'/tmp/binfo/bfx/wk_{c}_{side}.parquet'); print(c,side,len(o),o[:1],flush=True)
