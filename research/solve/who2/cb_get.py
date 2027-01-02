"""Coinbase BTC-USD tape, sampled: one page of 1,000 prints in each 4-hour cell. The price of a print is thrown away on arrival. Nothing from 1 July 2025 on is asked for."""
import requests,json,sys,time,threading,os,numpy as np,datetime as dt,bisect
from concurrent.futures import ThreadPoolExecutor
U=sys.argv[1] if len(sys.argv)>1 else 'BTC-USD';out=f'/tmp/who2/cb_{U}';os.makedirs(out,exist_ok=True);T=threading.local();LK=threading.Lock();last=[0.];NR=[0];BAD=[0]
def ts(s): return dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
END=ts('2025-06-30T00:00:00Z')
def page(i):
    if not hasattr(T,'s'): T.s=requests.Session()
    for k in range(8):
        with LK:
            w=last[0]+.14-time.time(); last[0]=max(time.time(),last[0]+.14)
        if w>0: time.sleep(w)
        try:
            r=T.s.get(f'https://api.exchange.coinbase.com/products/{U}/trades?limit=1000&after={int(i)}',timeout=30);NR[0]+=1
            if r.status_code==200:
                j=r.json()
                if not j: return None
                j=j[::-1];t=np.array([ts(x['time']) for x in j]);m=t<END+86400
                return np.array([x['trade_id'] for x in j])[m],t[m],np.array([float(x['size']) for x in j],'f4')[m],np.array([1 if x['side']=='sell' else -1 for x in j],'i1')[m] # side = resting side: sell = a buyer came
        except Exception as e: pass
        BAD[0]+=1;time.sleep(1+2**k/2)
    raise IOError(i)
def amap():
    f=out+'/map.json'
    if os.path.exists(f): return json.load(open(f))
    M=[];i=2000;pace=None
    while True:
        q=page(i)
        if q is None or len(q[0])==0: i+=5000;continue
        M.append([int(q[0][-1]),float(q[1][-1])]);h=M[-1]
        if h[1]>END-2*86400: break
        if len(M)>1 and h[1]>M[-2][1]: pace=(h[0]-M[-2][0])/(h[1]-M[-2][1])
        if len(M)%50==0: print('map',len(M),dt.datetime.fromtimestamp(h[1],dt.timezone.utc),NR[0],round(time.time()-t0),flush=True)
        left=END-h[1]; st=(pace or .01)*min(12*86400,left*.5) if pace else 3000
        i=h[0]+max(1500,min(st,(h[0]-M[-2][0])*3 if len(M)>1 else 3000))
    json.dump(M,open(f,'w'));return M
if __name__=='__main__':
    t0=time.time();M=amap();print('map',len(M),round(time.time()-t0),'s',dt.datetime.fromtimestamp(M[-1][1],dt.timezone.utc),M[-1][0],flush=True)
    I=[m[0] for m in M];Y=[m[1] for m in M]
    c0=int(max(ts('2015-01-20T00:00:00Z'),Y[0])//14400);c1=int(Y[-1]//14400);S=int(sys.argv[2]) if len(sys.argv)>2 else 1
    order=[c for s in range(int(sys.argv[3]) if len(sys.argv)>3 else S) for c in range(c0+s,c1,S)]
    def one(c):
        y=c//(6*365) ;f=f'{out}/c{c}.npz'
        if os.path.exists(f): return 0
        tg=c*14400+3600+7200*((c*2654435761)%1000)/1000;LK.acquire();lo=bisect.bisect_right(Y,tg)-1;hi=min(lo+1,len(Y)-1);a=(Y[lo],I[lo]);b=(Y[hi],I[hi]);LK.release();q=None
        for k in range(6):
            g=a[1]+(b[1]-a[1])*(tg-a[0])/max(b[0]-a[0],1);g=min(max(g,a[1]+1),b[1]);q=page(g)
            if q is None or len(q[0])==0: break
            e=q[1][-1]
            with LK:
                j=bisect.bisect_right(Y,e)
                if (j==0 or I[j-1]<q[0][-1]) and (j==len(Y) or I[j]>q[0][-1]): Y.insert(j,float(e));I.insert(j,int(q[0][-1]))
            if ((q[1]>=c*14400)&(q[1]<(c+1)*14400)).sum()>=min(600,len(q[1])): break
            if e>tg: b=(e,q[0][-1])
            else: a=(e,q[0][-1])
        if q is None: return 0
        m=(q[1]>=c*14400)&(q[1]<(c+1)*14400);np.savez(f,t=q[1][m],v=q[2][m],s=q[3][m]);return 1
    def safe(c):
        try: return one(c)
        except Exception as e: print("skipped",c,e,flush=True);return 0
    with ThreadPoolExecutor(6) as P:
        for n,_ in enumerate(P.map(safe,order)):
            if n%250==0: print(n,len(order),NR[0],'refused',BAD[0],round(time.time()-t0),'s',flush=True)
    print('done',NR[0],time.time()-t0)
