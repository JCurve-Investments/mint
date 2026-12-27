import glob,os,pandas as pd,json,re,warnings; warnings.filterwarnings('ignore')
B='/home/user/mint/research/round4/'; res=[]
cutm=pd.Timestamp('2025-07-01').timestamp()
def chk(f,d,src):
    m=None
    cols=[(c,d[c]) for c in d.columns]+[('index',pd.Series(d.index))]
    for c,s in cols:
        if s.dtype==object or str(s.dtype).startswith(('str','datetime')):
            q=s.dropna().astype(str); q=q[q.str.match(r'^20\d\d-\d\d(-\d\d)?')]
            if len(q)>0: m=max(m or '',q.max())
        elif s.dtype.kind in 'if' and len(s):
            x=float(pd.to_numeric(s).max())
            for u,k in((1,'s'),(1e3,'ms'),(1e6,'us'),(1e9,'ns')):
                if 1.4e9*u<x<1.9e9*u: m=max(m or '',str(pd.Timestamp(x/u,unit='s')))
            if str(c).lower() in('d','day','t','h') and 15000<x<22000: m=max(m or '',str(pd.Timestamp(x*86400,unit='s')))
    return m
n=0;w=0
for f in sorted(glob.glob(B+'*/out/**/*.csv',recursive=True)):
    if '/final_audit/' in f: continue
    try: d=pd.read_csv(f)
    except Exception as e: print('ERR',f,e); continue
    n+=1; m=chk(f,d,'out')
    if m: w+=1; res.append((f[len(B):],m)); 
print(n,'csv',w,'with dates'); print('LATE',[r for r in res if r[1][:10]>='2025-07-01' or r[1]>='2025-07-01']); print('latest',sorted(res,key=lambda r:r[1])[-6:])
r2=[]
for f in sorted(glob.glob('/tmp/e8/raw/r4_*/**/*',recursive=True)):
    if os.path.isdir(f) or 'HOLDOUT' in f or os.path.getsize(f)>2e8: continue
    try:
        if f.endswith('.parquet'):
            d=pd.read_parquet(f)
        elif f.endswith('.csv'): d=pd.read_csv(f)
        else: r2.append((f,'?')); continue
        r2.append((f,chk(f,d,'raw')))
    except Exception as e: r2.append((f,'ERR '+str(e)[:50]))
from collections import Counter
print(len(r2)); L=[r for r in r2 if r[1] and r[1][0]=='2' and r[1][:10]>='2025-07-01']; print('raw late',len(L),L[:20]); print(Counter(os.path.dirname(r[0])+' '+os.path.splitext(r[0])[1] for r in r2 if r[1] is None or r[1][0] in '?E').most_common(20))
