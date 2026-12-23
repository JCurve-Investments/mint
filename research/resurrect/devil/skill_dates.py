"""Latest day in every raw or derived file; flags anything from 1 July 2025 on."""
import os,glob,json,re,pandas as pd,zipfile,numpy as np,io,gzip
C=pd.Timestamp('2025-07-01'); bad=[];n=0;unk=[]
def ep(x):
    x=pd.to_numeric(x,errors='coerce').dropna()
    if not len(x): return None
    m=float(x.max())
    for u,lo,hi in(('s',1.2e9,2e9),('ms',1.2e12,2e12),('us',1.2e15,2e15),('m',2e7,3.4e7)):
        if lo<m<hi: return pd.Timestamp(m,unit=u)
def mx(d):
    o=[]
    if isinstance(d.index,pd.DatetimeIndex): o.append(d.index.max())
    for c in d.columns:
        s=d[c]
        if str(s.dtype).startswith('datetime'): o.append(s.max())
        elif s.dtype==object or str(s.dtype) in('str','string'):
            v=s.dropna().astype(str); 
            if len(v) and re.match(r'(19|20)\d\d-\d\d-\d\d',v.iloc[0]): o.append(pd.to_datetime(v.str[:10],errors='coerce').max())
        elif str(c).lower() in('t','time','ts','timestamp','open_time','calc_time','date','0') : o.append(ep(s))
    o=[pd.Timestamp(x).tz_localize(None) if x is not None and not pd.isna(x) else None for x in o]; o=[x for x in o if x is not None]; return max(o) if o else None
for r in('/tmp/e8/raw','/tmp/work','/mnt/project-files/news_test'):
    for p,_,fs in os.walk(r):
        if '/docs' in p or 'nb' in p.split('/'): continue
        for f in fs:
            q=os.path.join(p,f); e=f.rsplit('.',1)[-1]; m=None
            try:
                if e=='parquet': m=mx(pd.read_parquet(q))
                elif e=='csv': d=pd.read_csv(q,low_memory=False); m=mx(d)
                elif e=='pkl' and 'devil2' not in q:
                    o=pd.read_pickle(q); m=mx(o.to_frame() if isinstance(o,pd.Series) else o) if hasattr(o,'index') else None
                elif e=='zip':
                    y=re.search(r'(\d{4}-\d{2})(-\d{2})?\.zip',f); m=pd.Timestamp(y[1]+'-01') if y else None
                elif e in('json','jsonl'):
                    s=open(q,errors='ignore').read()
                    if '"chart"' in s[:60]:
                        x=json.loads(s)['chart']['result'][0]; m=pd.Timestamp(max(x.get('timestamp') or [0]),unit='s'); n+=1; meta=globals().setdefault('META',[]); meta.append(x['meta'].get('regularMarketTime',0)>1751328000)
                        if m>=C: bad.append((q,str(m)))
                        continue
                    t=[int(x) for x in re.findall(r'(?<![\d.])(1[2-9]\d{8})(?:000)?(?![\d.])',s)]; dd=re.findall(r'20[12]\d-\d\d-\d\d',s); c=[pd.Timestamp(max(t),unit='s')] if t else []; c+=[pd.Timestamp(max(x for x in dd if x[5:7]<='12' and x[5:7]>'00' and '00'<x[8:]<='31'))] if dd else []; m=max(c) if c else None
                else: continue
            except Exception as x: unk.append((q,str(x)[:60])); continue
            n+=1
            if m is None: unk.append((q,'no date'))
            elif m>=C: bad.append((q,str(m)))
print('files',n,'with later dates',len(bad)); [print('  ',b) for b in bad[:60]]; print('no date/unreadable',len(unk)); [print('  ',u) for u in unk[:40]]

print('Yahoo files',len(META),'holding a live quote after June 2025 in their header',sum(META))
