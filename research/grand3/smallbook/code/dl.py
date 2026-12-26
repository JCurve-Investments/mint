"""Minutes of the dollar pairs while the crash gate is open (one minute before to five after). Bars only, no fill, no return. usage: dl.py QUOTE FROM TO"""
import sys,os,io,json,time,zipfile,subprocess,calendar,re,numpy as np
import pyarrow as pa,pyarrow.csv as pc
from concurrent.futures import ThreadPoolExecutor
pa.set_cpu_count(1);D='/home/user/w/data/r3/smallbook/';W='/home/user/w/run/r3/rev_crash/work/';F2='/home/user/w/data/r2/forced2/'
S=set(json.load(open('/home/user/w/data/r3/principle/list_spot.json')));U3=json.load(open('/home/user/w/data/r3/crash/uni3.json'))['c']
def get(sym,m):
    u=f'https://data.binance.vision/data/spot/monthly/klines/{sym}/1m/{sym}-1m-{m}.zip'
    for k in range(5):
        r=subprocess.run(['curl','-s','-m','90','-w','%{http_code}',u],capture_output=True).stdout
        if r[-3:]==b'404': return None
        if r[-3:]==b'200':
            try: z=zipfile.ZipFile(io.BytesIO(r[:-3]));return z.read(z.namelist()[0])
            except Exception: pass
        time.sleep(1+k)
    print('LOST',sym,m,flush=True);return None
def month(q,m):
    f=f'{D}{q}_{m}.npz'
    if os.path.exists(f): return
    y,a=map(int,m.split('-'));t0=calendar.timegm((y,a,1,0,0,0))//60;T=calendar.monthrange(y,a)[1]*1440;b=np.load(W+f'br_b_{m}.npy')[2880:2880+T]>=.25
    k=np.zeros(T,bool)
    for i in np.flatnonzero(b): k[max(0,i-1):i+6]=True
    mi=np.flatnonzero(k)+t0;C=[s for s in json.load(open(F2+f'b_{m}.json'))['syms']]+[u[0] for u in U3.get(m,[])];C=[s for s in C if s[:-4]+q in S]
    def one(s):
        o=np.full((len(mi),5),np.nan,'f8');r=get(s[:-4]+q,m)
        if r is None: return o,np.nan
        t=pc.read_csv(pa.py_buffer(r),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=['f0','f1','f2','f3','f4','f7']));x=np.column_stack([t[c].to_numpy().astype('f8') for c in('f0','f1','f2','f3','f4','f7')]);ts=x[:,0];ts=(ts/6e7 if ts[0]>1e14 else ts/6e4).round().astype('i8')
        j=np.searchsorted(ts,mi);j[j>=len(ts)]=0;h=ts[j]==mi;v=x[j,1:];o[h]=v[h];o[~h|(o[:,4]<=0)]=np.nan;return o,x[:,5].sum()
    with ThreadPoolExecutor(12) as ex: R=list(ex.map(one,C))
    np.savez_compressed(f+'.tmp.npz',A=np.stack([r[0] for r in R]).astype('f8') if R else np.zeros((0,len(mi),5)),mi=mi,syms=np.array(C),usd=np.array([r[1] for r in R]));os.rename(f+'.tmp.npz',f);print(q,m,'minutes',len(mi),'coins',len(C),'with bars',int(sum(np.isfinite(r[1]) for r in R)),time.strftime('%X'),flush=True)
if __name__=='__main__':
    q,a,z=sys.argv[1:4]
    for m in sorted(U3):
        if a<=m<=z: month(q,m)
