"""Join Polymarket fills to markets settled on chain before 1 July 2025 (settlement rows of the day files only; later outcomes never read)."""
import pandas as pd,numpy as np,glob,pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow as pa,sys
D='/home/user/w/data/r3/bids/poly/';RUN='/home/user/w/run/r3/bids/'
s=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D+'s_*.parquet'))]).drop_duplicates('asset_id',keep='last')
assert s.block_timestamp.max()<pd.Timestamp('2025-07-01');s['condition_id']=s.condition_id.str.replace('^0x','',regex=True)
print('settled tokens',len(s),'conditions',s.condition_id.nunique())
P=pq.ParquetFile(RUN+'raw/markets.parquet');print(P.schema_arrow.names,P.metadata.num_rows)
want=set(s.condition_id);out=[]
for b in P.iter_batches(200000,columns=['condition_id','question','slug','event_slug','event_title','outcomes','token_ids','end_date','neg_risk','created_at']):
    d=b.to_pandas();d['condition_id']=d.condition_id.str.replace('^0x','',regex=True);out.append(d[d.condition_id.isin(want)])
m=pd.concat(out).drop_duplicates('condition_id');print('markets matched',len(m));m['nout']=m.outcomes.map(lambda x:len(x) if x is not None else 0);print(m.nout.value_counts().to_dict())
m=m[m.nout==2].copy();m['tok0']=m.token_ids.map(lambda x:str(x[0]));m['tok1']=m.token_ids.map(lambda x:str(x[1]));m['o0']=m.outcomes.map(lambda x:x[0]);m['o1']=m.outcomes.map(lambda x:x[1])
pay=s.set_index('asset_id').payout_rate;m['v']=m.tok0.map(pay);m['v1']=m.tok1.map(pay);print('payout known',m.v.notna().sum(),'sum to one',((m.v+m.v1-1).abs()<1e-6).mean());m['settled']=m.tok0.map(s.set_index('asset_id').block_timestamp)
m=m[m.v.notna()].reset_index(drop=True).drop(columns=['outcomes','token_ids','v1']);m.to_parquet(D+'markets.parquet');print(m.o0.value_counts().head(8).to_dict());print(m.sample(25,random_state=1)[['question','slug','end_date','o0']].to_string())
