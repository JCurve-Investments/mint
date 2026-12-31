"""PAXGUSD or USDTUSD trades from Kraken's public endpoint. Resumable; stops at 1 July 2025 or after 225 s."""
import urllib.request,json,time,sys,os,datetime as dt
pair=sys.argv[1]; D='/tmp/bk/review/kr_'+pair; os.makedirs(D,exist_ok=True); END=int(dt.datetime(2025,7,1,tzinfo=dt.timezone.utc).timestamp()*1e9)
cur=D+'/cursor'; s=int(open(cur).read()) if os.path.exists(cur) else int(dt.datetime(2020,8,1,tzinfo=dt.timezone.utc).timestamp()*1e9)
t0=time.time(); out=open(D+'/t.csv','a'); wait=1.0
while s<END and time.time()-t0<225:
    try: j=json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.kraken.com/0/public/Trades?pair={pair}&since={s}&count=1000',headers={'User-Agent':'python-client'}),timeout=20))
    except Exception as e: print(e); time.sleep(5); continue
    if j['error']: wait=min(wait*1.3,4); time.sleep(6); continue
    r=j['result']; k=[x for x in r if x!='last'][0]; n=0
    for x in r[k]:
        if x[2]*1e9<END: out.write(f'{x[2]:.4f},{x[0]},{x[1]},{x[3]},{x[6]}\n'); n+=1
    out.flush(); l=int(r['last']); 
    if l<=s or n<len(r[k]): s=END
    else: s=l
    open(cur,'w').write(str(s)); time.sleep(wait)
print('at',dt.datetime.fromtimestamp(s/1e9,dt.timezone.utc),'wait',wait)
