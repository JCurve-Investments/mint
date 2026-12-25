#!/usr/bin/env python3
"""FWD-THIN: paper record of hypothetical bids in thin dollar pairs of Binance, value read from the busy pair. Public files only; no order, no login.

Binance publishes every trade of a day some hours after midnight UTC (data.binance.vision). Each run looks for finished days it has not recorded yet,
rebuilds the orders the frozen rule would have had, and appends the day in ONE write to a JSONL file whose lines are chained by SHA-256.
Run every 4 hours: most runs find nothing new and write nothing. Running twice adds nothing twice; missed days are caught up in order.

usage: record_thin.py [--log FILE]                   normal run
       record_thin.py --verify | --verdict [--log F] check the chain / the frozen pass and stop rule
       record_thin.py --replay FROM TO --log FILE    test on past days (YYYY-MM-DD, TO not included); never mix with the live log
Standard library only. This is the reviewed copy (research/grand3/review/thinpairs); the changes are listed in REVIEW.md there."""
import sys,os,io,csv,json,time,math,zipfile,hashlib,calendar,fcntl,re,urllib.request,urllib.error,urllib.parse
from collections import deque
from concurrent.futures import ThreadPoolExecutor
WEB="https://data.binance.vision/data/spot/daily/";LIST="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/spot/daily/klines/";HERE=os.path.dirname(os.path.abspath(__file__));VERSION="2.0-reviewed"
# ---------------- frozen rule ----------------
MAIN=("USDC","FDUSD","TUSD","BUSD");SIDE=("USD1",)                    # quotes; the side quote is recorded but never counts in the verdict
DEEP=.05;DELAYS=(2,10,60);SHARE=.03;AGE=7;TICK=.005;NPAIRS=20;COOL=300;PART=.5;COST=.40;COST2=.80;SIZES={"1000":50.,"10000":500.}
GATE=.25;PATIENCE=5;BUDGET=1500;MAXLOST=.02;SETTLE=6*3600                           # days to wait for a missing file; seconds after which no new day starts; share of unreadable files at which a day is refused
MONTHS=(6,12);NEEDT=(2.6,2.2);HURDLE=.35;STOP=-3.                    # verdict: looks after 6 and 12 full months; % a month a T-bill would bring; % lost in one month that stops it
STABLE=set("USDC BUSD TUSD PAX USDP DAI FDUSD USDS UST USTC SUSD EUR GBP AUD USD1 USDE XUSD AEUR EURI WBTC WBETH BETH BNSOL PAXG USDSB BFUSD USDT RLUSD U XAUT".split());BAD=re.compile(r"(UP|DOWN|BULL|BEAR)$");MOVE=.10;STALE=60          # MOVE: % paid when a place among the 20 changes its quote coin; STALE: seconds without a trade in the busy pair after which no order may stand
leveraged=lambda b,S:bool(BAD.search(b)) and BAD.sub("",b)+"USDT" in S      # BTCUP is one, JUP is a coin
# ---------------- web ----------------
COUNT=[0,0];LOST=[]
def raw(u,tries=4):
    """bytes; None = the archive does not have it; raises after repeated failures"""
    for k in range(tries):
        COUNT[0]+=1
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"python"}),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            if e.code in(401,403,451): break
        except Exception: pass
        time.sleep(1+2*k)
    COUNT[1]+=1;LOST.append(u.rsplit("/",1)[-1]);raise IOError(u)
def table(kind,sym,day,cols):
    sym=urllib.parse.quote(sym);b=raw(WEB+f"{kind}/{sym}/{sym}-{'aggTrades' if kind=='aggTrades' else kind.split('/')[-1]}-{day}.zip" if kind=="aggTrades" else WEB+f"klines/{sym}/{kind}/{sym}-{kind}-{day}.zip")
    if b is None: return None
    try:
        z=zipfile.ZipFile(io.BytesIO(b));R=[]
        for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if r and r[0][:1].isdigit(): R.append([r[c] for c in cols])
        return R
    except Exception: COUNT[1]+=1;LOST.append(f"broken {sym} {kind} {day}");raise IOError(sym)      # half or damaged file: the check sum inside the zip fails
def soft(f,*a):
    try: return f(*a)
    except IOError: return "lost"
sec=lambda t:float(t)/(1e6 if float(t)>1e14 else 1e3)
def symbols():
    S=[];m=""
    while True:
        b=raw(LIST+("&marker="+urllib.parse.quote(m,safe="/") if m else "")).decode();S+=re.findall(r"<Prefix>data/spot/daily/klines/([^/<]+)/</Prefix>",b)
        if "<IsTruncated>true" not in b: return sorted(set(S))
        m=re.findall(r"<NextMarker>([^<]+)</NextMarker>",b)[-1]
# ---------------- chained log (pattern of review/crash/record_fixed.py) ----------------
canon=lambda d:json.dumps(d,sort_keys=True,separators=(",",":"))
class Log:
    def __init__(s,f):
        s.f=f;s.rows=[];s.last="0"*64;s.bad=[];s.torn=0;os.makedirs(os.path.dirname(os.path.abspath(f)),exist_ok=True);s.fd=open(f,"a+");fcntl.flock(s.fd,fcntl.LOCK_EX|fcntl.LOCK_NB);s.fd.seek(0);t=s.fd.read();s.cut=bool(t) and not t.endswith("\n")
        for i,l in enumerate(t.split("\n")):
            if not l: continue
            try: d=json.loads(l)
            except Exception: s.torn+=1;continue      # half a line of a run that broke off
            try: h=d.pop("hash");good=d["prev"]==s.last and hashlib.sha256(canon(d).encode()).hexdigest()==h
            except Exception: s.bad.append(i+1);continue
            s.last=h
            if good: s.rows.append(d)
            else: s.bad.append(i+1)
        s.n=s.rows[-1]["n"] if s.rows else 0
        s.void=set();open_=[]      # a fill counts only if it stands in the unbroken run of lines closed by its own day line; leftovers of a broken run never count, also not after the day is repeated
        for r in s.rows:
            if r["type"]=="fill": open_.append(r)
            else:
                k=r.get("lines",len(open_)) if r["type"]=="day" else 0;good=open_[len(open_)-k:] if 0<k<=len(open_) else [];good=[x for x in good if x["day"]==r["day"]];s.void|={x["n"] for x in open_}-{x["n"] for x in good};open_=[]
        s.void|={x["n"] for x in open_}
    def block(s,L):
        t="\n" if s.cut else "";s.cut=False
        for k,d in L:
            d=json.loads(canon(dict(d,type=k,prev=s.last,n=s.n+1)));h=hashlib.sha256(canon(d).encode()).hexdigest();s.last=h;s.n+=1;s.rows.append(d);t+=canon(dict(d,hash=h))+"\n"
        s.fd.write(t);s.fd.flush();os.fsync(s.fd.fileno())
def sha(): return hashlib.sha256(open(os.path.abspath(__file__),"rb").read()).hexdigest()
# ---------------- one day ----------------
dn=lambda d:calendar.timegm(time.strptime(d,"%Y-%m-%d"))//86400
ds=lambda n:time.strftime("%Y-%m-%d",time.gmtime(n*86400))
def roll(x,n,best):
    """best of the last n values (None = no value)"""
    q=deque();o=[]
    for i,v in enumerate(x):
        if v is not None:
            while q and best(v,q[-1][1])==v: q.pop()
            q.append((i,v))
        while q and q[0][0]<=i-n: q.popleft()
        o.append(q[0][1] if q else None)
    return o
def ff(x):
    l=None;o=[]
    for v in x: l=v if v is not None else l;o.append(l)
    return o
def minutes(sym,n):
    """two days of 1-minute bars: open minute index 0..2879 -> (high, low, close, dollars); also the number of decimals"""
    A=[None]*2880;dec=0;ok=False
    for k,d in enumerate((n-1,n)):
        R=table("1m",sym,ds(d),(0,2,3,4,7))
        if R is None: continue
        for r in R:
            i=int(round((sec(r[0])-d*86400)/60))+1440*k
            if 1440*k<=i<1440*(k+1): A[i]=(float(r[1]),float(r[2]),float(r[3]),float(r[4]))
            for w in r[1:4]:
                if "." in w: dec=max(dec,len(w.split(".")[1].rstrip("0")))
        ok=ok or k==1
    return (A,10.**-dec) if ok else None
def seconds(sym,n):
    R=table("1s",sym,ds(n),(0,3,4,5,7))
    if R is None: return None
    c=[None]*86400;l=[None]*86400;u=[0.]*86400
    for r in R:
        i=int(round(sec(r[0])-n*86400))
        if 0<=i<86400: c[i]=float(r[2]);l[i]=float(r[1]) if float(r[3])>0 else float(r[2]);u[i]=float(r[4])
    c=ff(c);p=[];k=-10**9
    for i,x in enumerate(u): k=i if x>0 else k;p.append(k)      # second of the last trade so far
    return c,[a if a is not None else b for a,b in zip(l,c)],u,p
def trades(sym,n):
    R=table("aggTrades",sym,ds(n),(1,2,5,6));return None if R is None else sorted((sec(r[2])-n*86400,float(r[0]),float(r[1]),r[3].lower()=="true") for r in R)
def fills_of(T,uc,ul,wc,mins,step,delay,uu,lastt):
    """T trades (second of the day, price, size, seller took). Same rule as sim.py: bid 5% under the value read `delay` seconds before, never above the last trade known then."""
    o=[];last=-1e9;k=0;times=[t for t,_,_,_ in T];import bisect
    for t,p,q,sell in T:
        s=int(t)
        if not sell or t<=70 or t>=86395 or s//60 not in mins or t-last<COOL: continue
        i=s-1-delay if delay<60 else s//60*60-1;b=uc[i];w=wc[i]
        if b is None or w is None or i-lastt[i]>STALE: continue      # the busy pair stands still: its price is no value, no order
        j=bisect.bisect_left(times,t-delay if delay<60 else s//60*60)-1
        if j<0: continue
        fair=b/w;bid=math.floor(min(fair*(1-DEEP),T[j][1])/step+1e-6)*step
        if bid<=0 or not p<min(bid-.99*step,bid*(1-.0002)): continue
        if last>-1e9 and int(t)-int(last)<COOL: continue
        a=bisect.bisect_left(times,s);under=sum(x[1]*x[2] for x in T[a:bisect.bisect_left(times,s+1)] if x[3] and x[1]<min(bid-.99*step,bid*(1-.0002)))*wc[s];e=min(s+delay,86399);f=e
        while f<86399 and uu[f]<=0: f+=1      # sold only in a second in which the busy pair really traded
        sale=min(ul[e],ul[min(e+1,86399)],ul[f],ul[min(f+1,86399)])/wc[f]
        c60=uc[min(s+60,86399)]/wc[min(s+60,86399)];last=t;o.append(dict(second=round(t,3),bid=bid,fair=round(fair,10),print=p,under=round(under,2),sale=round(sale,10),exit_wait=f-e,busy_usd=round((uu[f]+uu[min(f+1,86399)])*1.,2),net=round(100*(sale/bid-1)-COST,4),after60=round(100*(c60/bid-1)-COST,4)))
    return o
def day(n,S,vol,ex,fresh=False):      # fresh: the newest day; many files not there then means "not all published yet"; a day later it means coins taken off the exchange
    """returns the fields of the day line and the fill lines, or None if the files are not published yet"""
    LOST.clear();d=ds(n)
    if raw(WEB+f"klines/BTCUSDT/1m/BTCUSDT-1m-{d}.zip") is None or raw(WEB+f"aggTrades/BTCUSDC/BTCUSDC-aggTrades-{d}.zip") is None and raw(WEB+f"aggTrades/BTCFDUSD/BTCFDUSD-aggTrades-{d}.zip") is None: return None
    Q=MAIN+SIDE;P=[(s[:-len(q)],q) for q in Q for s in S if s.endswith(q) and s[:-len(q)]+"USDT" in S and s[:-len(q)] not in STABLE and not leveraged(s[:-len(q)],S)];absent=[]
    def one(a):
        s,k=a
        if (s,k) not in vol: r=soft(table,"1d",s,ds(k),(7,));vol[s,k]=r if r=="lost" else (float(r[0][0]) if r else None)
    T=sorted({b+q for b,q in P});list(ex.map(one,[(s,n-7) for s in T]));T=[(b,q) for b,q in P if vol[b+q,n-7] not in(None,"lost")]      # listed seven days ago
    names=sorted({b+q for b,q in T}|{b+"USDT" for b,_ in T});list(ex.map(one,[(s,k) for s in names for k in range(n-7,n)]))
    v=lambda s:[vol.get((s,k)) for k in range(n-7,n)];num=lambda x:sum(y for y in x if isinstance(y,float))
    E=[]
    for b,q in T:
        a=v(b+q);u=num(v(b+"USDT"))
        if a[0] is None or a[0]=="lost" or not num(a) or not u: continue      # not there seven days ago
        if num(a)/u<=SHARE: E.append((b,q,num(a)/u))
    bars={};list(ex.map(lambda s:bars.__setitem__(s,soft(minutes,s,n)),sorted({b+q for b,q,_ in E}|{b+"USDT" for b,_,_ in E}|{q+"USDT" for _,q,_ in E}|{"BTCUSDT"})))
    def fine(s): return bars.get(s) not in(None,"lost")
    absent+=[s for s in bars if bars[s] is None and (s=="BTCUSDT" or s[:-4] in Q or isinstance(vol.get((s,n-1)),float) and vol[s,n-1]>0)]
    W={};Sc={};G=[None]*1440
    for q in {q for _,q,_ in E}:
        if fine(q+"USDT"): A=bars[q+"USDT"][0];c=ff([x and x[2] for x in A]);W[q]=(c,[x and x[1] for x in A])
    U={}
    for b in {b for b,_,_ in E}:
        if fine(b+"USDT"): A=bars[b+"USDT"][0];U[b]=([x and x[0] for x in A],[x and x[1] for x in A],ff([x and x[2] for x in A]),sum(x[3] for x in A[:1440] if x))      # dollars of the day before
    top=sorted(U,key=lambda b:-U[b][3])[:100]
    for i in range(1440):
        z=[U[b][2][1440+i]/U[b][2][1425+i]-1<-.02 for b in top if U[b][2][1440+i] and U[b][2][1425+i]];G[i]=sum(z)/len(z) if z else 0.
    cand={};n_el=0;R=[[] for _ in range(1440)]
    for b,q,r in sorted(E):
        if b not in U or q not in W or not fine(b+q): continue
        A,step=bars[b+q];uh,ul,uc,_=U[b];wc,wl=W[q];cl=[x and x[2] for x in A];o=sorted(x for x in cl[:1440] if x)      # price of the day before
        if not o or step/o[len(o)//2]>TICK: continue
        n_el+=1;F=[a/w if a and w else None for a,w in zip(uc,wc)];hi=roll([(h if h else f)/w if (h or f) and w else None for h,f,w in zip(uh,uc,wc)],60,max);lo=roll([(h if h else f)/w if (h or f) and w else None for h,f,w in zip(ul,uc,wc)],60,min);dev=roll([abs(c/f-1) if c and f else 0. for c,f in zip(cl,F)],1440,max)
        for i in range(1440):      # judged at the end of the minute before
            j=1439+i
            if hi[j] and lo[j] and dev[j]: R[i].append((-(hi[j]/lo[j]-1)*dev[j],b+q))
            x=A[1440+i]
            if x:
                j=1440+i;gu=max(z for z in (uh[j] or uc[j],uh[j-1] or uc[j-1],0) if z is not None);gw=[z for z in (wl[j] or wc[j],wl[j-1] or wc[j-1]) if z]
                if gw and gu and x[1]<.95*gu/min(gw): cand.setdefault((b,q),set()).add(i)
    TOP=[{p for _,p in sorted((x for x in r if x[1][-4:]!="USD1"),key=lambda x:x[0])[:NPAIRS]} for r in R];TOPU=[{p for _,p in sorted((x for x in r if x[1][-4:]=="USDC"),key=lambda x:x[0])[:NPAIRS]} for r in R];L=[];need=sorted(cand);sq={}      # TOPU: the 20 best USDC pairs only, for a person who holds one quote coin
    for q in {q for _,q in need}: sq[q]=soft(seconds,q+"USDT",n)
    su=dict(zip({b for b,_ in need},ex.map(lambda b:soft(seconds,b+"USDT",n),{b for b,_ in need})));tr=dict(zip(need,ex.map(lambda x:soft(trades,x[0]+x[1],n),need)))
    absent+=[b+q+" trades" for b,q in need if tr[b,q] is None]+[b+"USDT 1s" for b in su if su[b] is None]+[q+"USDT 1s" for q in sq if sq[q] is None]
    for b,q in need:
        if any(x in(None,"lost") for x in(sq[q],su[b],tr[b,q])): continue
        for dl in DELAYS:
            for f in fills_of(tr[b,q],su[b][0],su[b][1],sq[q][0],cand[b,q],bars[b+q][1],dl,su[b][2],su[b][3]):
                i=int(f["second"])//60;a={k:round(min(u,PART*f["under"])*f["net"]/100,4) for k,u in SIZES.items()};L.append(dict(f,day=d,pair=b+q,quote=q,delay=dl,in_top=b+q in TOP[i],in_top_usdc=b+q in TOPU[i],gate=G[i-1]>=GATE if i else False,main=q in MAIN,dollars=a))
    tot=len(names)*7+len(bars)+len(need)*2+len(sq)
    lim=max(MAXLOST*(len(bars)+len(need)*2+len(sq)),2)
    if len(LOST)>lim or fresh and len(absent)>lim or any(not fine(q+"USDT") for _,q,_ in E if q in MAIN): return dict(ok=False,lost=len(LOST),lost_names=LOST[:10],absent=len(absent),absent_names=absent[:10]),[]
    where=[[sum(p.endswith(q) and not (q=="TUSD" and p.endswith("FDUSD")) for p in t) for q in MAIN] for t in TOP];moves=sum(sum(abs(a-b) for a,b in zip(x,y))/2 for x,y in zip(where,where[1:]))      # how often a place among the 20 changes its quote coin: each time its dollars must be changed
    m=[x for x in L if x["delay"]==2 and x["main"]];t=[x for x in m if x["in_top"]]
    return dict(ok=True,day=d,eligible=n_el,symbols=len(S),candidates=sum(map(len,cand.values())),fills=len(m),fills_top=len(t),gate_minutes=sum(g>=GATE for g in G),income={k:round(sum(x["dollars"][k] for x in t),4) for k in SIZES},eligible_usdc=sum(p[-4:]=="USDC" for p in {x[1] for r in R for x in r}),quote_moves=moves,absent=len(absent),absent_names=absent[:20],income_usdc_only={k:round(sum(x["dollars"][k] for x in m if x["in_top_usdc"]),4) for k in SIZES},lost=len(LOST),lost_names=LOST[:20],lines=len(L)),L
# ---------------- verdict ----------------
def months(log):
    M={}
    for r in log.rows:
        if r["type"]=="day": M.setdefault(r["day"][:7],[]).append(r)
    return M
def verdict(log):
    """one observation = one closed calendar month: % on $1,000 waiting in 20 orders of $50, at DOUBLE cost, less the T-bill rate.
    Main form: the 20 best USDC pairs, so the waiting money never changes its coin. Beside it, never decisive: the 20 best of all four coins, charged MOVE for every place that changes its coin."""
    F=[r for r in log.rows if r["type"]=="fill" and r["n"] not in log.void and r["main"] and r["delay"]==2];M=months(log);seen=sorted(r["day"] for r in log.rows if r["type"] in("day","gap"));now=seen[-1] if seen else ""
    closed=lambda m:now>=f"{m}-{calendar.monthrange(int(m[:4]),int(m[5:]))[1]}"      # only when its last day is written or given up
    size=lambda m:calendar.monthrange(int(m[:4]),int(m[5:]))[1];full=[m for m in sorted(M) if closed(m) and len(M[m])>=size(m)-2];x={};y={}
    for m in sorted(M):
        G=[r for r in F if r["day"][:7]==m];pay=lambda r:min(SIZES["1000"],PART*r["under"])*(r["net"]-(COST2-COST))/100
        x[m]=sum(pay(r) for r in G if r["in_top_usdc"])/10;y[m]=(sum(pay(r) for r in G if r["in_top"])-sum(r.get("quote_moves",0) for r in M[m])*SIZES["1000"]*MOVE/100)/10
    D={}
    for r in F: D.setdefault(r["day"],[]).append(r["net"]-(COST2-COST))
    o=dict(full_months=len(full),left_out=[m for m in sorted(M) if closed(m) and m not in full],fills=len(F),usdc_pct_by_month={m:round(v,3) for m,v in x.items()},all_coins_pct_by_month_after_moves={m:round(v,3) for m,v in y.items()});v=None
    if len(D)>2:      # the effect itself: net a fill at double cost, all eligible pairs, error by day
        k=sum(map(len,D.values()));a=sum(map(sum,D.values()))/k;e=sum((sum(d)-a*len(d))**2 for d in D.values())**.5/k;o["effect_per_fill"]=dict(net_double_cost=round(a,2),error=round(e,2),t=round(a/e,1) if e else 0.,days=len(D))
    if x and min(x.values())<STOP: v="STOP: over 3% of the waiting money lost in a month"
    for n,t in zip(MONTHS,NEEDT):
        if v or len(full)<n: break
        w=[x[m]-HURDLE for m in full[:n]];a=sum(w)/n;q=(sum((z-a)**2 for z in w)/(n-1))**.5;o[f"first_{n}"]=dict(mean_above_tbill=round(a,3),median=round(sorted(w)[n//2],3),t=round(a/q*n**.5,2) if q else 0.)
        if q and a/q*n**.5>t: v=f"PASS at {n} months"
        elif a<0 and n==MONTHS[0]: v="STOP: no better than T-bills after 6 months"
        elif n==MONTHS[-1]: v="NOT PASSED at the last look"
    o["verdict"]=v or "running";return o
def main(a):
    f=a[a.index("--log")+1] if "--log" in a else os.path.join(HERE,"thin_record.jsonl")
    if ("--verify" in a or "--verdict" in a) and not os.path.exists(f): print("no such log");return 1
    try: log=Log(f)
    except BlockingIOError: print("another run holds the log");return 0
    if "--verify" in a: print("lines",log.n,"bad",log.bad,"half lines",log.torn,"void",len(log.void),"days",sum(r["type"]=="day" for r in log.rows));return 1 if log.bad else 0
    if "--verdict" in a: print(json.dumps(verdict(log),indent=1));return 1 if log.bad else 0
    if log.bad: print("altered or missing lines",log.bad,"- nothing written; put back the last committed log");return 3
    replay="--replay" in a;code=sha();D=[r for r in log.rows if r["type"] in("day","start","gap")]
    if D and (D[-1]["code"]!=code or D[-1]["replay"]!=replay): print("other program or other kind of log - nothing written");return 4
    if replay: i=a.index("--replay");A,E=dn(a[i+1]),dn(a[i+2])
    else: A=int(time.time())//86400;E=int(time.time()-SETTLE)//86400                     # the record begins with the day of its first run: no past day is looked at; a day is read not before 06:00 UTC of the next, when all its files are there
    if not D: log.block([("start",dict(day=ds(A-1),first_day=ds(A),code=code,replay=replay,version=VERSION))])
    else: A=max(dn(r["day"]) for r in D)+1
    t0=time.time();vol={}
    with ThreadPoolExecutor(8) as ex:
        S=None
        for n in range(A,E):
            if time.time()-t0>BUDGET: print("time used up, run again");return 2
            c0=list(COUNT);t1=time.time()
            try: S=S or set(symbols());r=day(n,S,vol,ex,not replay and E-n<=1);why="files not published"
            except Exception as e: r="lost";why=f"{type(e).__name__} {str(e)[:80]}"
            if isinstance(r,tuple) and not r[0]["ok"]: why="refused: "+canon(r[0]);r="lost"
            for k in [k for k,v in vol.items() if v=="lost"]: del vol[k]      # ask again next time
            if r is None or r=="lost":
                if E-n<=PATIENCE or replay: print(ds(n),"not written yet:",why);return 2
                log.block([("gap",dict(day=ds(n),code=code,replay=replay,why=why[:400]))]);continue
            x,L=r
            log.block([("fill",y) for y in L]+[("day",dict(x,code=code,replay=replay,version=VERSION,calls=COUNT[0]-c0[0],calls_failed=COUNT[1]-c0[1],seconds=round(time.time()-t1,1),at=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())))]);print(canon({k:v for k,v in log.rows[-1].items() if k not in("prev","code","lost_names")}),flush=True)
    return 0
if __name__=="__main__": sys.exit(main(sys.argv[1:]))
