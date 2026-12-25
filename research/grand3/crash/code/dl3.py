"""Minute bars of the fresh sets for days near any market-wide fall (breadth over 15% in either old gate) with the day before and after. Stores bars only; computes no fill and no return. usage: dl3.py c|d FROM TO"""
from base import *
import glob
from concurrent.futures import ThreadPoolExecutor
import pyarrow.csv as pc,pyarrow as pa
pa.set_cpu_count(1)
U3=json.load(open(D3+'uni3.json'))
def days():
    X=set()
    for f in glob.glob(R3+'gate/*.npz'):
        z=np.load(f);t=z['t0']+np.flatnonzero(z['br']>=.15)*60000;X|=set((t//86400000).tolist())
    return X
def parse(b,k,s):
    t=pc.read_csv(pa.BufferReader(rows(b)),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=['f0','f1','f2','f3','f4','f5','f7','f8','f9','f10']))
    ts=t['f0'].to_numpy();ts=ts//1000 if len(ts) and ts[0]>10**14 else ts;g=lambda c:t[c].to_numpy().astype('f4');mul=100. if s.startswith('BTCUSD') else 10.
    return ts,np.stack([g('f1'),g('f2'),g('f3'),g('f4'),g('f5')*mul if k=='d' else g('f7'),g('f8'),g('f9')*mul if k=='d' else g('f10')],1)
if __name__=='__main__':
    k,a,z=sys.argv[1:4];fam='futures/cm' if k=='d' else 'spot';G=days();os.makedirs(D3+'bars',exist_ok=True)
    for m in sorted(U3[k]):
        f=D3+f'bars/{k}_{m}.npz'
        if not a<=m<=z or os.path.exists(f): continue
        S=[u[0] for u in U3[k][m]];t0,T=month_t0(m);d0=t0//86400000;nd=T//1440;g=[d for d in G if d0<=d<d0+nd]
        if not g or not S: continue
        last=pd.Timestamp('2025-06-30').value//10**6//86400000;D=sorted({x for d in g for x in(d-1,d,d+1) if x<=last});pos={d:i for i,d in enumerate(D)};lut=np.full(D[-1]-D[0]+2,-1);lut[[d-D[0] for d in D]]=range(len(D))
        def one(s):
            o=np.full((len(D)*1440,7),np.nan,'f4');J=[f"{BASE}{fam}/monthly/klines/{s}/1m/{s}-1m-{m}.zip"]+[f"{BASE}{fam}/daily/klines/{s}/1m/{s}-1m-{pd.Timestamp(d,unit='D').date()}.zip" for d in D if not d0<=d<d0+nd]
            for u in J:
                b=fetch(u)
                if b is None: continue
                ts,x=parse(b,k,s);d=ts//86400000;ok=(d>=D[0])&(d<=D[-1]);ts,x,d=ts[ok],x[ok],d[ok];p=lut[d-D[0]];q=p>=0;o[p[q]*1440+(ts[q]//60000)%1440]=x[q]
            return o
        with ThreadPoolExecutor(6) as ex: A=np.stack(list(ex.map(one,S)))
        np.savez_compressed(f+'.tmp.npz',A=A,days=np.array(D),syms=np.array(S));os.rename(f+'.tmp.npz',f);print(k,m,len(S),'days',len(D),'gate',len(g),'empty',int(np.isnan(A[:,:,3]).all(1).sum()),round(os.path.getsize(f)/1e6),'MB',time.strftime('%X'),flush=True)
