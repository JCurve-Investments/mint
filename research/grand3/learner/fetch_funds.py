"""Fidelity sector funds (daily, dividends inside) from the Yahoo chart API; stands in for French's industry portfolios, whose host the network refuses. Slow on purpose; stops on 429."""
import subprocess,json,time,os,pandas as pd,numpy as np
D='/home/user/w/data/r3/learner/y/'
T="FSELX FSPTX FSCSX FDCPX FSDCX FBIOX FSPHX FSMEX FSHCX FPHAX FSENX FSESX FNARX FSUTX FSRFX FSAIX FSAVX FSRPX FSLEX FSVLX FIDSX FSPCX FSRBX FSLBX FDFAX FBMPX FSTCX FWRLX FSCPX FSHOX FSDPX FSCHX FCYIX FSDAX FSAGX".split()
for t in T:
    p=D+t+'.csv'
    if os.path.exists(p): continue
    r=subprocess.run(['curl','-sS','-m','40','-A','Mozilla/5.0','-w','\n%{http_code}',f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=315532800&period2=1751241600&interval=1d&events=div%2Csplit'],capture_output=True,text=True).stdout
    b,c=r.rsplit('\n',1)
    if c=='429': print('429, stop',t); break
    try:
        j=json.loads(b)['chart']['result'][0];ix=pd.to_datetime(j['timestamp'],unit='s').normalize();s=pd.Series(j['indicators']['adjclose'][0]['adjclose'],ix,dtype=float).dropna();s=s[s.index<'2025-07-01'];s=s[~s.index.duplicated()];s.to_csv(p,header=['adj']);print(t,j['meta'].get('longName'),str(s.index[0])[:10],len(s),flush=True)
    except Exception as e: print(t,c,'failed',repr(e)[:80],flush=True)
    time.sleep(4)
