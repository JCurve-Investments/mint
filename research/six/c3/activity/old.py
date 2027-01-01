import json,pandas as pd,numpy as np
R=[]
for l in open('/tmp/g7/old/x.jsonl'):
    d=json.loads(l)
    if d['Date']>='2025.07.01': continue
    R.append((d['Date'],d['Open'],d['High'],d['Low'],d['Close'],d['Volume']))
x=pd.DataFrame(R,columns=['ts','o','h','l','c','n']); x.ts=pd.to_datetime(x.ts,format='%Y.%m.%d %H:%M'); x.to_parquet('/tmp/g7/tk/old.parquet'); print(len(x))
