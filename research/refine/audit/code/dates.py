"""Any date from 1 July 2025 on in an out file, by content (strings, and unix seconds, milliseconds in columns named like a time)."""
import re,glob,os,json,collections
R='/home/user/mint/research/refine/'; hit={}; n=0
pat=re.compile(r'(?<!\d)(20\d\d)-(\d\d)(?:-(\d\d))?(?!\d)'); un=re.compile(r'(?<![\d.])(1[67]\d{8})(\d{3})?(?![\d.])')
for f in glob.glob(R+'**/*',recursive=True):
    q=os.path.relpath(f,R)
    if q.startswith(('safe2','audit')) or not q.endswith(('.csv','.json','.md','.txt','.svg','.parquet','.py')): continue
    n+=1; s=open(f,errors='replace').read(); late=[m[0] for m in pat.finditer(s) if (int(m[1]),int(m[2]))>=(2025,7) and int(m[2])<=12]; late+=['unix '+m[0] for m in un.finditer(s) if int(m[1])>=1751328000]
    if late: hit[q]=dict(collections.Counter(late).most_common(6))
json.dump(dict(files=n,hits=hit),open(R+'audit/out/dates.json','w'),indent=1); print(n); [print(k,v) for k,v in hit.items()]
