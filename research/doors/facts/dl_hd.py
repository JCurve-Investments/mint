"""HistData minutes (Hugging Face copy) -> opening price of every 5th minute, file clock (repaired later as six/c2/hd.py). Raw file deleted."""
import subprocess,sys,os,pyarrow.parquet as q,pyarrow as pa,pyarrow.compute as c,pandas as pd,numpy as np
B='https://huggingface.co/datasets/elthariel/histdata_fx_1m/resolve/main/'
for s in sys.argv[1:]:
    o=f'/tmp/facts/hd/{s}.parquet'
    if os.path.exists(o): continue
    f='/tmp/facts/misc/raw.parquet'; own={'xauusd':1,'xagusd':1}.get(s)
    if own: f=f'/tmp/binfo/hd/{s}.parquet'
    else:
        r=subprocess.run(['curl','-sfL','-m','300','-o',f,B+s+'/ticks.parquet'])
        if r.returncode: print(s,'FAIL',r.returncode,flush=True); continue
    P=q.ParquetFile(f); L=[]
    for g in range(P.num_row_groups):
        t=P.read_row_group(g,columns=['ts','open']).to_pandas(); t.ts=t.ts.dt.tz_localize(None); t=t[(t.ts<'2025-06-30')&(t.open>0)&(t.ts.dt.minute%5==0)]; t['open']=t.open.astype('float64'); L.append(t)
    d=pd.concat(L).sort_values('ts'); d.to_parquet(o); print(s,len(d),d.ts.iloc[0],d.ts.iloc[-1],flush=True)
    if not own: os.remove(f)
