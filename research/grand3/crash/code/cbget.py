"""Set e: Coinbase 1-minute bars on the 60 days ranked 41 to 100 by gate minutes on Binance pairs. Bars only; no fill or return here."""
from base import *
import glob,threading
from concurrent.futures import ThreadPoolExecutor
CB=json.load(open(RUN+'cb.json'));lk=threading.Lock();nx=[0.];os.makedirs(D3+'cb',exist_ok=True)
def req(u):
    for k in range(6):
        with lk: w=max(0,nx[0]-time.time());nx[0]=max(nx[0],time.time())+.12
        time.sleep(w)
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python'}),timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code in(400,404): return []
        except Exception: pass
        time.sleep(1+k)
    return None
if __name__=='__main__':
    X={}
    for f in glob.glob(R3+'gate/b_*.npz'):
        z=np.load(f);t=int(z['t0'])+np.flatnonzero(np.r_[False,False,z['br'][:-2]>=.25])*60000
        for d,n in zip(*np.unique(t//86400000,return_counts=True)): X[str(pd.Timestamp(d,unit='D').date())]=X.get(str(pd.Timestamp(d,unit='D').date()),0)+int(n)
    old40=set(json.load(open(RUN+'gate_days.json')));rk=sorted((d for d in X if d not in old40 and d<'2025-06-30'),key=lambda d:(-X[d],d))[:60];json.dump({d:X[d] for d in rk},open(D3+'cb_days.json','w'));print(len(old40),sorted((d,X[d]) for d in rk),flush=True)
    for d in sorted(rk):
        f=D3+f'cb/{d}.parquet'
        if os.path.exists(f): continue
        S=[u[0] for u in UB['b'][d[:7]] if u[0][:-4] in CB];d0=pd.Timestamp(d).value//10**6;g=np.zeros(1440,bool)
        z=np.load(R3+f'gate/b_{d[:7]}.npz');t=int(z['t0'])+(np.flatnonzero(z['br']>=.25)+2)*60000;t=(t[(t>=d0)&(t<d0+86400000)]-d0)//60000;need=np.zeros(1440+400,bool)
        for x in t: need[max(x-80,0) if x>80 else 0:x+246]=True
        w=[];ix=np.flatnonzero(need)
        while len(ix): s=ix[0];w.append(int(s));ix=ix[ix>=s+300]
        iso=lambda q:pd.to_datetime(d0+int(q)*60000,unit='ms').strftime('%Y-%m-%dT%H:%M:%SZ')
        def one(q):
            s,a=q;r=req(f'https://api.exchange.coinbase.com/products/{s[:-4]}-USD/candles?granularity=60&start={iso(a)}&end={iso(a+299)}');return [(s,*y[:6]) for y in (r or [])],r is None
        with ThreadPoolExecutor(8) as ex:
            A=list(ex.map(one,[(s,w[0]) for s in S]));al=[s for s,y in zip(S,A) if y[0]];B=list(ex.map(one,[(s,a) for s in al for a in w[1:]]))
        pd.DataFrame([z for y in A+B for z in y[0]],columns=['sym','ts','l','h','o','c','v']).to_parquet(f);print(d,'coins',len(al),'windows',len(w),'failed',sum(y[1] for y in A+B),time.strftime('%X'),flush=True)
