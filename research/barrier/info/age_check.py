"""Independent rebuild of 'coins at least 365 days old spent' from the raw AWS chain for early days (the chain before them is small)."""
import subprocess,re,pyarrow.parquet as q,pandas as pd,os
from concurrent.futures import ThreadPoolExecutor
B='https://aws-public-blockchain.s3.us-east-2.amazonaws.com/'; o=pd.read_csv('/tmp/binfo/obm/spent_value_ge365d_btc.csv').set_index('date').value
def keys(d): return re.findall('<Key>([^<]+)',subprocess.run(['curl','-s',B+f'?prefix=v1.0/btc/transactions/date={d}/'],capture_output=True,text=True).stdout)
def get(d,cols):
    r=[]
    for i,x in enumerate(keys(d)): f=f'/tmp/binfo/aws/{d}_{i}.pq'; subprocess.run(['curl','-s','-m','100','-o',f,B+x.replace('=','%3D')]); r.append(q.read_table(f,columns=cols).to_pandas()); os.remove(f)
    return pd.concat(r) if r else pd.DataFrame(columns=cols)
T=['2011-01-20','2011-03-10','2011-05-05']; last=pd.Timestamp(max(T))-pd.Timedelta(days=364)
with ThreadPoolExecutor(6) as ex: A=pd.concat(ex.map(lambda d:get(d,['txid','block_timestamp']),[str(d.date()) for d in pd.date_range('2009-01-03',last)]))
born=pd.Series(pd.to_datetime(A.block_timestamp.values),A.txid.values); born=born[~born.index.duplicated()]; print('old transactions',len(born))
for d in T:
    z=get(d,['is_coinbase','inputs','block_timestamp']); t=0
    for ts,i in zip(pd.to_datetime(z.block_timestamp),z.inputs):
        if i is None: continue
        for k in i:
            b=born.get(k.get('spent_transaction_hash'))
            if b is not None and (ts-b)>=pd.Timedelta(days=365): t+=k['value'] or 0
    print(d,'raw chain',round(t,4),'OBM',o[d])
