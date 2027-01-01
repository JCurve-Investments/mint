"""Bitfinex liquidation records, all markets, walked backwards from 30 June 2025."""
import subprocess,json,time,pandas as pd
import os
end=1751327999000; O=[]; n=0
if os.path.exists('/tmp/binfo/liq_p0.pkl'): d0=pd.read_pickle('/tmp/binfo/liq_p0.pkl'); O=list(d0.itertuples(index=False,name=None)); end=int(d0[1].min())   # resume
while True:
    for k in range(10):
        try: j=json.loads(subprocess.run(['curl','-s','-m','60',f'https://api-pub.bitfinex.com/v2/liquidations/hist?limit=500&end={end}'],capture_output=True).stdout)
        except Exception: j=['error']
        if not(j and j[0]=='error'): break
        time.sleep(30)
    if not j or j[0]=='error': print('stop',end,j[:3]); break
    d=[(x[0][1],x[0][2],x[0][4],x[0][5],x[0][6],x[0][8],x[0][9],x[0][11]) for x in j]; O+=d; e=min(x[1] for x in d); end=e-1 if e==end or len(set(x[1] for x in d))==1 else e; n+=1
    if n%50==0: print(n,pd.Timestamp(end,unit='ms'),flush=True); pd.DataFrame(O).to_pickle('/tmp/binfo/liq_part.pkl')
    time.sleep(.7)
x=pd.DataFrame(O,columns=['id','t','s','amt','base','match','sold','px']).drop_duplicates(); x.to_parquet('/tmp/binfo/liq.parquet'); print(len(x),pd.Timestamp(x.t.min(),unit='ms'))
