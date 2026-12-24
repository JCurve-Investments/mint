"""Second exchange (amendment 1): the frozen rule on Coinbase USD pairs, 40 days with most gate minutes on Binance spot. usage: coinbase.py get | test"""
from report import *
from concurrent.futures import ThreadPoolExecutor
import threading
CB=json.load(open(RUN+'cb.json'));os.makedirs(DD+'cb',exist_ok=True);lk=threading.Lock();nx=[0.]
def req(u):
    for k in range(6):
        with lk: w=max(0,nx[0]-time.time());nx[0]=max(nx[0],time.time())+.115
        time.sleep(w)
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python'}),timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code in(400,404): return []
        except Exception: pass
        time.sleep(1+k)
    return None
def days():
    f=RUN+'gate_days.json'
    if os.path.exists(f): return json.load(open(f))
    X={}
    for m in sorted(UU['b']):
        S,Z,t0,a,b=load('b',m);br=breadth(Z[:,:,3]);t=np.arange(a,b);g=t[br[t-2]>=.25]
        for d,n in day(pd.Series(t0+g*60000)).value_counts().items(): X[str(d.date())]=int(n)
    X=dict(sorted(X.items(),key=lambda q:-q[1])[:40]);json.dump(X,open(f,'w'));return X
if __name__=='__main__':
    D=days();print(len(D),sorted(D.items()),flush=True);R=[];n0=0
    for d in sorted(D):
        m=d[:7];S,Z,t0,a,b=load('b',m);br=breadth(Z[:,:,3]);lo=int((pd.Timestamp(d).value//10**6-t0)//60000);t=np.arange(lo,lo+1440);t=t[t<b];g=t[br[t-2]>=.25];need=np.zeros(Z.shape[1]+300,bool)
        for x in g: need[x-20:x+245]=True
        w=[];x=0;idx=np.flatnonzero(need)
        while len(idx): s=idx[0];w.append(s);idx=idx[idx>=s+300]
        C=[i for i,s in enumerate(S) if s[:-4] in CB]
        f=DD+f'cb/{d}.parquet'
        if not os.path.exists(f):
            iso=lambda q:pd.to_datetime(t0+int(q)*60000,unit='ms').strftime('%Y-%m-%dT%H:%M:%SZ')
            w=[s for s in w if t0+(s+299)*60000<=pd.Timestamp('2025-06-30 23:59').value//10**6]
            def one(q):
                i,s=q;r=req(f'https://api.exchange.coinbase.com/products/{S[i][:-4]}-USD/candles?granularity=60&start={iso(s)}&end={iso(s+299)}');return [(S[i],*y[:6]) for y in (r or [])],r is None
            # a coin with no first window did not trade there then
            with ThreadPoolExecutor(8) as ex:
                A=list(ex.map(one,[(i,w[0]) for i in C]));al=[i for i,y in zip(C,A) if y[0]];B_=list(ex.map(one,[(i,s) for i in al for s in w[1:]]))
            pd.DataFrame([z for y in A+B_ for z in y[0]],columns=['sym','ts','l','h','o','c','v']).to_parquet(f);print(d,'coins',len(al),'windows',len(w),'failed',sum(y[1] for y in A+B_),time.strftime('%X'),flush=True)
        q=pd.read_parquet(f);so=ff(Z[S.index('BTCUSDT'),:,0])
        for s,y in q.groupby('sym'):
            i=S.index(s);z=np.full((Z.shape[1],6),np.nan);k=((y.ts*1000-t0)//60000).astype(int).values;z[k]=np.c_[y.o,y.h,y.l,y.c,y.v*y.c,y.v>0]
            cc=pd.Series(z[:,3]).ffill(limit=30).values;z[:,3]=cc
            P,ref,fr=order(z,br,1,dead=-9.);cf=ff(Z[i,:,3]);tt=np.arange(len(cf));kk=np.maximum(tt-2,0);bad=cf[kk]/cf[np.maximum(kk-1440,0)]-1<-.4;P=np.where(bad,np.nan,P)
            r=run(*z[:,:4].T.astype('f8'),P,ref,fr,t[0],t[-1]+1,240,True,.001)
            for u in r: R.append((d,s,t0+int(u[0])*60000,t0+int(u[3])*60000,u[1],u[2],u[4]/u[1]-1,so[int(u[3])]/so[min(int(u[0])+1,len(so)-1)]-1,z[int(u[0]),4]))
    r=pd.DataFrame(R,columns=['d','sym','ts','tx','e','g','raw','btc','usd']);r['net']=r.raw-np.where(r.g>0,.0025,.001)-.0025;r['small']=r.raw-np.where(r.g>0,.0075,.004)-.0075;B=get('b');B=B[B.lag==1];B['net']=net(B,'b');B['d']=B.d.dt.strftime('%Y-%m-%d')
    r.to_csv(OUT+'coinbase_fills.csv',index=False,float_format='%.6g')
    def by(x,c): z=x.groupby('d')[c].mean();s=x.groupby('d')[c].sum();return f'{100*x[c].mean():.2f}% a fill, by day {100*z.mean():.2f} (se {100*z.std()/len(z)**.5:.2f}), days {len(z)}, days positive {(s>0).mean():.2f}, sum at .1% each {.1*x[c].sum()*100/100*1:.3f}% of the account'
    syms={(d,s) for d,s in zip(r.d,r.sym)};al=set()
    for d in D: al|={(d,s) for s in pd.read_parquet(DD+f'cb/{d}.parquet').sym.unique()}
    b=B[[(d,s) in al for d,s in zip(B.d,B.sym)]]
    print('Coinbase fills',len(r),by(r,'net'));print('  small-account fees',by(r,'small'));print('  less Bitcoin',by(r.assign(x=r.net-r.btc+.0025),'x'));print('  fill minute over $1,000',by(r[r.usd>1000],'net'),len(r[r.usd>1000]));print('Binance, same coins and days',len(b),by(b,'net'));print('  dollars in the fill minute, quantiles',r.usd.quantile([.1,.25,.5]).round().tolist())
    for y,x in r.groupby(r.d.str[:4]): print(y,len(x),round(100*x.net.mean(),2),'days',x.d.nunique())
