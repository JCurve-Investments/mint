"""Own rebuild of H1 and H2 from their words, from Binance's public files. usage: rebuild.py MONTH...
Eligibility from daily bars, ranking from 1-minute bars, fills and sales from EVERY PUBLIC TRADE of the thin pair and of the busy pair with exact time stamps
(theirs: whole seconds of 1s bars). Shares no code with thinpairs/code."""
import sys,json,re,io,os,time,zipfile,urllib.request,urllib.error,urllib.parse,numpy as np,pandas as pd,pyarrow as pa,pyarrow.csv as pc
from concurrent.futures import ThreadPoolExecutor
OUT="/home/user/w/data/r3/rev_thin/";ROOT="https://data.binance.vision/data/spot/";Q=["USDC","FDUSD","TUSD","BUSD"]
ALL=set(json.load(open("/home/user/w/data/r3/principle/list_spot.json")))          # names only
STB=set("USDC BUSD TUSD PAX USDP DAI FDUSD USDS UST USTC SUSD EUR GBP AUD USD1 USDE XUSD AEUR EURI WBTC WBETH BETH BNSOL PAXG USDSB BFUSD USDT".split())
lev=lambda b:any(b.endswith(e) and b[:-len(e)]+"USDT" in ALL for e in("UP","DOWN","BULL","BEAR"))
LOST=[]
def get(u,cols):
    for k in range(5):
        try:
            z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(ROOT+urllib.parse.quote(u),timeout=90).read()));b=z.read(z.namelist()[0])
            if b[:1].isalpha(): b=b[b.index(b"\n")+1:]
            T=pc.read_csv(pa.py_buffer(b),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=[f"f{i}" for i in cols]));return [T[f"f{i}"].to_numpy(zero_copy_only=False) for i in cols],b[:400000]
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
        time.sleep(1+k)
    LOST.append(u);print("LOST",u,flush=True);return None
def secs(t): t=t.astype(np.int64);return t/1e6 if t[0]>10**14 else t/1e3
def d1(s,m): r=get(f"monthly/klines/{s}/1d/{s}-1d-{m}.zip",(0,7));return {} if r is None else dict(zip((secs(r[0][0])//86400).astype(int),r[0][1].astype(float)))
def m1(s,m,t0,n):
    r=get(f"monthly/klines/{s}/1m/{s}-1m-{m}.zip",(0,2,3,4,5))
    if r is None: return None
    (t,h,l,c,v),b=r;i=np.rint((secs(t)-t0)/60).astype(int);k=(i>=0)&(i<n);A=np.full((4,n),np.nan,np.float32)
    for j,x in enumerate((h,l,c,v)): A[j,i[k]]=x[k]
    dec=0
    for L in b.decode().splitlines()[:-1]:
        for w in L.split(",")[1:5]: dec=max(dec,len(w.rstrip("0").split(".")[1]) if "." in w else 0)
    return A,10.**-dec
def tr(s,d):
    r=get(f"daily/aggTrades/{s}/{s}-aggTrades-{d}.zip",(1,2,5,6))
    if r is None: return None
    p,q,t,mk=r[0];unit="us" if t[0]>10**14 else "ms";t=secs(t);o=np.argsort(t,kind="stable");mk=mk if mk.dtype==bool else np.array([str(x).lower()=="true" for x in mk]);return t[o],p[o].astype(float),q[o].astype(float),mk[o],unit
def s1(s,d,T0):
    r=get(f"daily/klines/{s}/1s/{s}-1s-{d}.zip",(0,4))
    if r is None: return None
    a=np.full(86400,np.nan);i=np.rint(secs(r[0][0])-T0).astype(int);k=(i>=0)&(i<86400);a[i[k]]=r[0][1][k];return pd.Series(a).ffill().values
ff=lambda a:pd.Series(a).ffill().values
def rm(a,n,f): return getattr(pd.Series(a).rolling(n,min_periods=1),f)().values
def month(m,ex):
    if os.path.exists(f"{OUT}fills_{m}.parquet"): return
    a0=time.time();ts=pd.Timestamp(m+"-01");t0=int(ts.timestamp());nd=ts.days_in_month;n=nd*1440;D0=t0//86400;pv=(ts-pd.Timedelta(days=1)).strftime("%Y-%m")
    P=[(s[:-len(q)],q) for q in Q for s in sorted(ALL) if s.endswith(q) and s[:-len(q)]+"USDT" in ALL and s[:-len(q)] not in STB and not lev(s[:-len(q)])]
    now=dict(zip(P,ex.map(lambda x:d1(x[0]+x[1],m),P)));P=[p for p in P if now[p]];old=dict(zip(P,ex.map(lambda x:d1(x[0]+x[1],pv),P)));B=sorted({b for b,_ in P})
    bu=dict(zip(B,ex.map(lambda b:{**d1(b+"USDT",pv),**d1(b+"USDT",m)},B)))
    first0=D0-(ts-pd.Timedelta(days=1)).days_in_month;EL={}
    for p in P:
        v={**old[p],**now[p]};f=min(k for k in v if v[k]>0) if any(x>0 for x in v.values()) else 10**9
        ok=np.zeros(nd,bool)
        for i in range(nd):
            d=D0+i;a=sum(v.get(k,0) for k in range(d-7,d));u=sum(bu[p[0]].get(k,0) for k in range(d-7,d));ok[i]=a>0 and u>0 and a<=.03*u and (f==first0 or d-f>=7)
        if ok.any(): EL[p]=ok
    qq={q:m1(q+"USDT",m,t0,n) for q in Q};names=[];SC=[];C=[];zero=[]
    def busy(b): return m1(b+"USDT",m,t0,n)
    bs=sorted({b for b,_ in EL});br_c=[];br_v=[]
    for k in range(0,len(bs),16):
        g=bs[k:k+16];U=dict(zip(g,ex.map(busy,g)));pp=[p for p in EL if p[0] in g and qq[p[1]] and U[p[0]]];X=list(ex.map(lambda p:m1(p[0]+p[1],m,t0,n),pp))
        for b in g:
            if U[b]: br_c.append(ff(U[b][0][2]));br_v.append(np.nansum(U[b][0][3]*U[b][0][2]))
        for p,x in zip(pp,X):
            if x is None: continue
            x,step=x;tick=step/np.nanmedian(x[2])
            if tick>.005: continue
            u=U[p[0]][0];w=qq[p[1]][0];uc=ff(u[2]);wc=ff(w[2]);uh=np.where(np.isfinite(u[0]),u[0],uc);ul=np.where(np.isfinite(u[1]),u[1],uc);wl=np.where(np.isfinite(w[1]),w[1],wc);fair=uc/wc
            tr_=x[3]>0;zero.append((~tr_&np.isfinite(x[2])).mean());gap=np.where(np.isfinite(x[2]),np.abs(x[2]/fair-1),0);el=np.repeat(EL[p],1440)
            rg=rm(uh/wc,60,"max")/rm(ul/wc,60,"min")-1;s=np.nan_to_num(rg*rm(gap,1440,"max")).astype(np.float32);live=el&(rm(np.isfinite(x[2]).astype(float),1440,"sum")>0);s[~live]=-1
            names.append(p);SC.append(s);hi=np.fmax(uh,np.r_[np.nan,uh[:-1]]);lo=np.fmin(wl,np.r_[np.nan,wl[:-1]]);j=np.flatnonzero(el&(x[1]<.95*hi/lo))
            for i in j: C.append((p,i,step))
    S=np.array(SC);N=20;npairs=float((S[:,1440:]>=0).sum(0).mean());top=np.zeros(S.shape,bool);TU=np.zeros(S.shape,bool);qn=np.array([q for _,q in names]);sh=np.vstack([np.r_[-1.,0] ]) if 0 else None
    # the score known at the end of minute i ranks the orders of minute i+1
    def pick(S):
        o=np.zeros(S.shape,bool);k=min(N,S.shape[0]);ix=np.argpartition(-S,k-1,axis=0)[:k];o[ix,np.arange(S.shape[1])]=True;return o&(S>0)
    top=pick(S);usdc=qn=="USDC"
    TU=np.zeros_like(top)
    if usdc.any(): TU[usdc]=pick(S[usdc])
    cnt=np.array([top[qn==q].sum(0) for q in Q]);flow=np.abs(np.diff(cnt[:,1440:],axis=1)).sum(0)/2;turn=(np.abs(np.diff(top[:,1440:].astype(int),axis=1)).sum(0)/2)
    st=dict(m=m,pairs=npairs,days=nd-1,usdc_pairs=float((S[usdc][:,1440:]>=0).sum(0).mean()) if usdc.any() else 0,places_changed_a_day=float(turn.mean()*1440),places_changing_quote_a_day=float(flow.mean()*1440),cand=len(C),zero_volume_minutes_in_file=float(np.mean(zero)) if zero else 0.)
    Z=np.array(br_c)[np.argsort(br_v)[::-1][:100]];dn=np.zeros(n);dn[15:]=np.nanmean(Z[:,15:]/Z[:,:-15]-1<-.02,0);ixn={p:i for i,p in enumerate(names)}
    G={}
    for p,i,step in C: G.setdefault((p,i//1440),(step,set()))[1].add(i%1440)
    W={};units=set()
    def one(a):
        (p,di),(step,mins)=a;T0=t0+di*86400;d=time.strftime("%Y-%m-%d",time.gmtime(T0));X=tr(p[0]+p[1],d)
        if X is None: return []
        t,px,qy,mk,ut=X;t=t-T0;k=np.flatnonzero(mk&np.isin((t//60).astype(int),list(mins)))
        if not len(k): return []
        Y=tr(p[0]+"USDT",d)
        if Y is None: return []
        bt,bp,bq,bm,ub=Y;bt=bt-T0;w=W[p[1],di]
        if w is None: return []
        units.add((ut,ub));R=[]
        for delay in (2,10,60):
            last=-1e9
            for i in k:
                x=t[i]
                if x-last<300 or x<delay+3: continue
                a=np.searchsorted(bt,x-delay)-1;o=np.searchsorted(t,x-delay)-1      # last trade strictly before x-delay
                if a<0 or o<0: continue
                wr=w[max(int(x-delay)-1,0)];f=bp[a]/wr;bid=np.floor(min(f*.95,px[o])/step+1e-6)*step
                if not px[i]<=bid-step*.99 or bid<=0: continue
                last=x;j=np.searchsorted(t,x+1);e=slice(i,j);un=mk[e]&(px[e]<=bid-.99*step);usd=(px[e]*qy[e])[un].sum();sw=mk[e];first=t[np.searchsorted(t,x-1):i];z=slice(np.searchsorted(t,np.floor(x)),j)
                # sale: (a) lowest busy trade from +2 to +4 s; (b) into buyers: a quarter of what sellers got there after +2 s, until the order is gone
                b0=np.searchsorted(bt,x+2);b1=np.searchsorted(bt,x+4);wx=w[min(int(x)+2,86399)];low=bp[b0:b1].min() if b1>b0 else bp[max(b0-1,0)];vol4=(bp[b0:b1]*bq[b0:b1]).sum();r=dict(b=p[0],q=p[1],delay=delay,t=T0+x,bid=bid,step=step,fair=f,p=px[i],under=usd*wx,net=100*(low/wx/bid-1)-.4,age=x-bt[a],busy_dollars_2to4s=vol4,n_busy=int(b1-b0))
                for D in (50,500,5000):
                    A=min(D,.5*r["under"]);c=0.;g=0.;e=b0
                    while e<len(bt) and g<A and bt[e]<x+120:
                        if bm[e]: y=min(A-g,.25*bp[e]*bq[e]);g+=y;c+=y*bp[e]
                        e+=1
                    r[f"sale{D}"]=100*(c/g/wx/bid-1)-.4 if g>0 else np.nan;r[f"sale{D}_s"]=bt[min(e,len(bt)-1)]-x-2;r[f"sale{D}_done"]=g/A if A>0 else np.nan
                # who else rested there: dollars of this sweep (1 s) by depth under fair at that moment
                zz=slice(np.searchsorted(t,x-1),j);sm=mk[zz];dp=1-px[zz]/f;us=px[zz]*qy[zz]*sm
                for a1,a2 in ((-.01,.01),(.01,.02),(.02,.03),(.03,.04),(.04,.05),(.05,.06),(.06,.08),(.08,.5)): r[f"dep{int(a1*100)}_{int(a2*100)}"]=us[(dp>=a1)&(dp<a2)].sum()
                r["lowest"]=dp[sm].max();r["still"]=bp[max(np.searchsorted(bt,x)-1,0)]/bp[a]-1;af=np.searchsorted(t,x+1);r["thin_next_buy_s"]=t[af]-x if af<len(t) else np.nan
                i0=di*1440+int(x)//60-1;ok=i0>=0;r["top"]=bool(ok and i0>=1440 and top[ixn[p],i0]);r["topu"]=bool(ok and i0>=1440 and TU[ixn[p],i0]);r["gate"]=bool(ok and dn[max(i0,0)]>=.25);R.append(r)
        return R
    days=sorted({(p[1],di) for p,di in G});W=dict(zip(days,ex.map(lambda a:s1(a[0]+"USDT",time.strftime("%Y-%m-%d",time.gmtime(t0+a[1]*86400)),t0+a[1]*86400),days)))
    R=[r for x in ex.map(one,list(G.items())) for r in x];st.update(pairdays=len(G),units=sorted(map(list,units)),lost=len(LOST),seconds=round(time.time()-a0));json.dump(st,open(f"{OUT}state_{m}.json","w"));pd.DataFrame(R).assign(m=m).to_parquet(f"{OUT}fills_{m}.parquet") if R else pd.DataFrame(dict(m=[])).to_parquet(f"{OUT}fills_{m}.parquet")
    z=pd.DataFrame(R);print(json.dumps(st),"fills",0 if not len(z) else z.groupby("delay").net.agg(["size","mean"]).round(2).to_dict(),flush=True)
if __name__=="__main__":
    with ThreadPoolExecutor(16) as ex:
        for m in sys.argv[1:]: month(m,ex)
