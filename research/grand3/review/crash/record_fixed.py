#!/usr/bin/env python3
"""FWD-CRASH: paper record of hypothetical crash orders on Coinbase. Reads public data only; places no order, needs no login.

Each run rebuilds, minute by minute, the orders that the frozen forms would have had since the last finished run, from public
1-minute bars, single trades and order books, and appends the result to a JSONL file whose lines are chained by SHA-256.
Running it twice adds nothing twice; missed hours or days are caught up later, one hour a block, until BUDGET seconds are used.
Patched by the Round III reviewer (review/crash/REVIEW.md lists every change). Lines of a block become valid only with its run line.

usage: record.py [--log FILE]                       normal run (cron, hourly or rarer)
       record.py --verify [--log FILE]              check the chain and print a short summary
       record.py --verdict [--log FILE]             the frozen pass / stop rule, computed from the log
       record.py --replay FROM TO --universe FILE --log FILE    test on past days (UTC, e.g. 2025-02-03T00:00); never mix with the live log
Standard library only.
"""
import sys,os,json,time,math,hashlib,urllib.request,urllib.error,threading,calendar,fcntl
from concurrent.futures import ThreadPoolExecutor
API='https://api.exchange.coinbase.com';HERE=os.path.dirname(os.path.abspath(__file__));VERSION='1.1-reviewed'
# ---------------- frozen rule ----------------
NCOINS=100;SHARE=.25;DROP=-.02;WIN=15;SCREEN=-.40;HOLD=240;THR=.001;REL=5;CARRY=30;MINVALID=50
# form: legs of (depth, share of the fall that must be regained, order size, money of the leg), all as shares of the account
FORMS={'base':[(.08,.5,.001,.10)],'A':[(.08,.5,.005,.10)],'B':[(.12,.5,.01,.10)],'C':[(.08,1.,.005,.05),(.16,1.,.005,.05)]}
SIZES=(100,1000,10000);DELAYS=(0,1,5,60);QUEUES=(1,2,5)
FEES={'research':(.0010,.0025),'small_account':(.0040,.0060),'lowest_tier':(.0060,.0120)}      # maker, taker
STABLE=set('USDC USDT DAI PAX USDP GUSD BUSD TUSD PYUSD EUR EURC GBP USDS FDUSD PAXG XAUT WBTC CBETH LSETH MSOL JITOSOL CBBTC WETH USD1 USDE USDG RLUSD XSGD ZUSD MUSD AUDD CADC SYRUPUSDC'.split())
BLOCK=60;LAG=20;AHEAD=16;BUDGET=400                                # minutes a block; newest minutes left for the next run; bars after the block, only for the 'after' figures; seconds after which no new block starts
BANDS=('1','2','5','8','12','16');PATIENCE=1440;MAXBOOKAGE=60                                        # a coin or trade list that cannot be read stops the block; after this many minutes behind it is accepted and named. Queue figures only with a book at most this many minutes old
LOOKS=(20,40);Z1=2.326348;STOPAT=12;JOIN=3;MONTHS=24                # verdict: two looks at fixed numbers of episodes; fill days less than JOIN days apart are one episode
# ---------------- web ----------------
_lk=threading.Lock();_nx=[0.];COUNT=[0,0];GONE=set();OFF=[0.];now=lambda:time.time()+OFF[0]      # times in the log follow the exchange's clock
class Unread(Exception): pass
def get(u,tries=5):
    for k in range(tries):
        with _lk: w=max(0,_nx[0]-time.time());_nx[0]=max(_nx[0],time.time())+.125
        time.sleep(w);COUNT[0]+=1
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(API+u,headers={'User-Agent':'python'}),timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code==404:                           # the exchange does not know it: an answer, not a failure
                GONE.add(u.split('/')[2] if u.count('/')>1 else u);return []
            if e.code in(400,401,403): break          # refused: note it, do not press on
        except Exception: pass
        time.sleep(1+k)
    COUNT[1]+=1;return None
iso=lambda s:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(s))
def secs(x): return calendar.timegm(time.strptime(x[:19],'%Y-%m-%dT%H:%M:%S'))+float('0'+x[19:].rstrip('Z') if '.' in x else 0)
def bars(s,a,b):
    """{minute: (open, high, low, close, dollars)} for minutes a..b-1; None when a page failed"""
    R={}
    for q in range(a,b,300):
        r=get(f'/products/{s}/candles?granularity=60&start={iso(q*60)}&end={iso((min(q+300,b)-1)*60)}')
        if r is None: return None
        for t,l,h,o,c,v in r:
            if a<=t//60<b: R[t//60]=(o,h,l,c,v*c)
    return R
ANCH={}
def tid(s,n):
    """time and number of the last trade with a number not above n"""
    x=get(f'/products/{s}/trades?limit=1&after={n+1}')
    if x is None: raise Unread(s)
    if not x: return None
    t,i=secs(x[0]['time']),x[0]['trade_id'];ANCH.setdefault(s,{})[i]=t;return t,i
def trades(s,a,b,cap=40):
    """trades with a <= time < b seconds, oldest first: (time, price, size, taker sold). Finds the place by interpolation between known trade numbers, then bisection."""
    if s not in ANCH or max(ANCH[s].values())<b:
        r=get(f'/products/{s}/trades?limit=1')
        if r is None: raise Unread(s)
        if not r: return None
        ANCH.setdefault(s,{})[r[0]['trade_id']]=secs(r[0]['time'])
    A=ANCH[s];hi=min((i for i,t in A.items() if t>=b),default=None);lo=max((i for i,t in A.items() if t<b),default=1)
    if hi is None: hi=max(A)
    else:
        for step in range(60):
            if hi-lo<=600: break
            th,tl=A[hi],A.get(lo);m=(lo+hi)//2
            if tl is not None and th>tl and step%3<2: m=min(max(int(lo+(hi-lo)*(b-tl)/(th-tl))+(150 if step%2 else 0),lo+1),hi-1)
            x=tid(s,m)
            if x is None: lo=m;A.setdefault(m,0.);continue      # no trade that old
            if x[0]>=b: hi=min(x[1],hi)
            else: lo=max(m,lo);A.setdefault(m,x[0])
    R=[];cur=hi+1
    for _ in range(cap):
        x=get(f'/products/{s}/trades?limit=1000&after={cur}')
        if x is None: raise Unread(s)                 # a missing page would silently shorten the list
        if not x: break
        R+=[(secs(y['time']),float(y['price']),float(y['size']),y['side']=='buy') for y in x];cur=x[-1]['trade_id']
        if R[-1][0]<a: break
    else: R.append(None)
    cut=R and R[-1] is None
    if cut: R.pop()
    R=sorted(x for x in R if a<=x[0]<b);return R,bool(cut)
def quiet(f,*a):
    try: return f(*a)
    except Unread: return 'unread'
def clock():
    x=get('/time');return float(x['epoch']) if x else None
def book(s):
    b=get(f'/products/{s}/book?level=2')
    if not b or not b.get('bids') or not b.get('asks'): return None
    bid,ask=float(b['bids'][0][0]),float(b['asks'][0][0]);mid=(bid+ask)/2;o={str(d):0. for d in(1,2,5,8,12,16)}
    for p,q,_ in b['bids']:
        p=float(p);z=100*(1-p/mid)
        for d in(1,2,5,8,12,16):
            if z<=d: o[str(d)]+=p*float(q)
        if z>16: break
    return dict(sym=s,at=iso(now()),spread_pct=round(100*(ask/bid-1),4),bids_usd_within_pct={k:float(f'{v:.3g}') for k,v in o.items()})
# ---------------- chained log ----------------
canon=lambda d:json.dumps(d,sort_keys=True,separators=(',',':'))
class Log:
    def __init__(s,f):
        s.f=f;s.rows=[];s.last='0'*64;s.bad=[];os.makedirs(os.path.dirname(os.path.abspath(f)),exist_ok=True);s.fd=open(f,'a+');fcntl.flock(s.fd,fcntl.LOCK_EX|fcntl.LOCK_NB);s.fd.seek(0);raw=s.fd.read();s.cut=bool(raw) and not raw.endswith('\n');s.torn=0
        for i,l in enumerate(raw.split('\n')):
            if not l: continue
            try: d=json.loads(l)
            except Exception: s.torn+=1;continue      # half a line of a broken run: harmless, for the next line must still fit the last whole one
            try: h=d.pop('hash');good=d['prev']==s.last and hashlib.sha256(canon(d).encode()).hexdigest()==h
            except Exception: s.bad.append(i+1);continue
            s.last=h                      # the chain goes on from what the line itself states, so one altered line is named once
            if good: s.rows.append(d)
            else: s.bad.append(i+1)
        s.n=s.rows[-1]['n'] if s.rows else 0;last=max([i for i,r in enumerate(s.rows) if r['type']=='run'],default=-1);void={x for r in s.rows if r['type']=='void' for x in r['lines']}
        s.orphans=[r['n'] for r in s.rows[last+1:] if r['type'] in('fill','exit') and r['n'] not in void];s.rows=[r for r in s.rows if r['n'] not in void and r['n'] not in s.orphans]
    def line(s,kind,d):
        d=json.loads(canon(dict(d,type=kind,prev=s.last,n=s.n+1)));h=hashlib.sha256(canon(d).encode()).hexdigest();s.last=h;s.n+=1;s.rows.append(d);return canon(dict(d,hash=h))+'\n'
    def block(s,L):
        """several lines in one write; a block without its run line is void"""
        t=('\n' if s.cut else '')+''.join(s.line(k,d) for k,d in L);s.cut=False;s.fd.write(t);s.fd.flush();os.fsync(s.fd.fileno())
    def add(s,kind,**d): s.block([(kind,d)])
def sha(): return hashlib.sha256(open(os.path.abspath(__file__),'rb').read()).hexdigest()
# ---------------- universe ----------------
def universe(log,month):
    """a list made now holds only for minutes after now: the block that follows it"""
    P=get('/products');S=get('/products/stats')
    if not P or not S: return None
    ok={p['id'] for p in P if p['quote_currency']=='USD' and p['status']=='online' and not p.get('trading_disabled') and p['base_currency'] not in STABLE}
    V=[]
    for s in ok:
        x=S.get(s,{});x=x.get('stats_24hour',x) if isinstance(x,dict) else {};v30=S.get(s,{}).get('stats_30day',{})
        try: V.append((float(v30.get('volume',x.get('volume_30day',0)))*float(x['last']),s))
        except Exception: pass
    V=sorted(V,reverse=True)[:NCOINS]
    if len(V)<MINVALID: return None
    log.add('universe',month=month,effective='minutes after the last run line above',coins=[s for _,s in V],usd30=[round(v) for v,_ in V],at=iso(now()));return [s for _,s in V]
# ---------------- fill study on single trades ----------------
def study(T,P,placed,minute,end,q0):
    """T trades from placement on. Returns for each size and delay the share filled at our price by price priority, and for the queue models."""
    end*=60;out={}
    for dl in DELAYS:
        a=placed*60+dl;x=[t for t in T if a<=t[0]<end];below=sum(p*q for t,p,q,sell in x if p<P)
        out[f'delay{dl}']={str(z):round(min(1,below/z),4) for z in SIZES};out[f'delay{dl}']['first_below_s']=next((round(t-a,2) for t,p,q,s in x if p<P),None)
    if q0:
        for k in QUEUES:
            cum=got=0.
            for t,p,q,sell in T:
                if t>=end: break
                if sell:
                    if p<=P and cum>=k*q0: got+=p*q
                    cum+=p*q
            out[f'queue{k}']={str(z):round(min(1,got/z),4) for z in SIZES}
    x=[t for t in T if minute*60<=t[0]<minute*60+60];sec=0.
    for i,(t,p,q,s) in enumerate(x): sec+=((x[i+1][0] if i+1<len(x) else minute*60+60)-t)*(p<=P)
    out.update(usd_below=round(sum(p*q for t,p,q,s in x if p<P)),usd_minute=round(sum(p*q for t,p,q,s in x)),taker_sell_share=round(sum(p*q*s for t,p,q,s in x)/max(1e-9,sum(p*q for t,p,q,s in x)),3),seconds_at_or_below=round(sec,1),lowest=min((p for t,p,q,s in x),default=None));return out
def sale(s,minute):
    """price really paid by buyers for 1,000 dollars, from one second after the exit minute opens"""
    r=trades(s,minute*60+1,minute*60+121)
    if not r or not r[0]: return None
    u=v=0.
    for t,p,q,sell in r[0]:
        if sell: u+=p*q;v+=q
        if u>=1000: break
    return round(u/v,10) if v else None
# ---------------- one span of minutes ----------------
def span(log,coins,A,B,patient):
    """one block of minutes A..B-1, A = 1 minute after a renewal grid point, so that every order starts inside the block. Returns the run fields and the lines to write."""
    openp={};OUT=[]
    for r in log.rows:
        if r['type']=='fill': openp[r['id']]=r
        elif r['type']=='exit': openp.pop(r['id'],None)
    need=sorted(set(coins)|{p['sym'] for p in openp.values()});a0=min([A]+[p['minute'] for p in openp.values()])-90
    with ThreadPoolExecutor(6) as ex: R=dict(zip(need,ex.map(lambda s:bars(s,a0,B+AHEAD),need)));failed=[s for s in need if R[s] is None];R.update(zip(failed,ex.map(lambda s:bars(s,a0,B+AHEAD),failed)))
    failed=[s for s in need if R[s] is None]
    if len(failed)>(0 if patient else .1*len(need)): return dict(ok=False,failed=len(failed),failed_coins=failed[:10]),[]
    n=B-a0;N=n+AHEAD;C={};Bar={};V={}
    for s in need:
        z=R[s] or {};c=[None]*N;last=None;age=999;cv=[0.]*(N+1)
        for i in range(N):
            b=z.get(a0+i)
            if b: last=b[3];age=0
            else: age+=1
            c[i]=last if age<=CARRY else None;cv[i+1]=cv[i]+(b[4] if b else 0)
        C[s]=c;Bar[s]=z;V[s]=cv
    br=[None]*n
    for i in range(WIN,n):
        k=m=0
        for s in coins:
            x,y=C[s][i],C[s][i-WIN]
            if x and y: k+=1;m+=x/y-1<DROP
        br[i]=m/k if k>=MINVALID else None
    S=lambda s,i:C[s][i] if 0<=i<N else None
    hourly={}
    def screen(s,i):
        """not down over 40% in 24 hours; hourly closes, finished hours only"""
        if s not in hourly:
            r=get(f'/products/{s}/candles?granularity=3600&start={iso((a0-1600)*60)}&end={iso(B*60)}')
            if r is None and patient: raise Unread(s)
            hourly[s]={t//3600:c for t,l,h,o,c,v in (r or [])}
        h=((a0+i)-1440)//60-1;p=next((hourly[s][q] for q in range(h,h-6,-1) if q in hourly[s]),None);return p is None or C[s][i]/p-1>=SCREEN
    use={(f,j):[p for p in openp.values() if p['form']==f and p['leg']==j] for f in FORMS for j in range(len(FORMS[f]))};free={k:{} for k in use}      # free: money of an exit in this minute, usable from the next
    gate=[];msgs=dict(new=0,cancel=0);prev={};since={};touch=0;exits=[];fills=[]
    def try_exit(p,now):
        """exit decided from finished closes after the fill minute; needs the next bar"""
        if R[p['sym']] is None: return None      # bars not readable now: decided in a later block
        i0=p['minute']-a0;goal=p['price']+p['regain']*(p['ref']-p['price']);hit=False
        for i in range(max(i0+1,0),min(now,n)):
            b=Bar[p['sym']].get(a0+i)
            if b and (hit or i-i0-1>=HOLD): return i,b[0],('goal' if hit else 'time')
            if b and b[3]>=goal: hit=True
        if now-i0>HOLD+720: z=[q for q in Bar[p['sym']] if q<a0+now];return now-1,Bar[p['sym']][max(z)][3] if z else 0.,'no trading for 12 hours'      # last real trade, never our own price
        return None
    for t in range(A-a0,n):
        for k in use:
            for p in list(use[k]):
                x=try_exit(p,t+1)
                if x and x[0]<=t:
                    use[k].remove(p);free[k][t]=free[k].get(t,0)+p['w'];exits.append((p,x))
        g=br[t-2] if t>=2 else None
        if g is None or g<SHARE:
            if prev: msgs['cancel']+=len(prev);prev={}
            since={};continue
        gate.append(t);j=((a0+t-1)//REL)*REL-1-a0;now={};E={}
        for s in coins:
            ref,q,q1=S(s,j),S(s,t-2),S(s,t-1)
            if not(ref and q and q1) or V[s][t-1]-V[s][max(t-16,0)]<=0: continue
            lr=[math.log(C[s][i]/C[s][i-1]) for i in range(max(t-61,1),t-1) if C[s][i] and C[s][i-1]]
            if len(lr)<30 or not screen(s,t-2): continue
            sd=math.sqrt(sum(x*x for x in lr)/len(lr))+1e-5;E[s]=(ref,q,sd)
        for f,legs in FORMS.items():
            for l,(dep,reg,w,cap) in enumerate(legs):
                k=(f,l);held={p['sym'] for p in use[k]};money=cap-sum(p['w'] for p in use[k])-free[k].get(t,0);slots=int(math.floor(money/w+1e-6))
                rank=sorted((-( (ref*(1-dep)/q-1)/sd),s) for s,(ref,q,sd) in E.items() if s not in held)
                for pos,(nr,s) in enumerate(rank[:max(slots,0)]):
                    ref,q,sd=E[s];P=ref*(1-dep);now[f,l,s]=P;since[f,l,s]=since[f,l,s] if prev.get((f,l,s))==P and (f,l,s) in since else a0+t;b=Bar[s].get(a0+t)
                    if not b: continue
                    if b[2]<=P: touch+=1
                    if not b[2]<P*(1-THR): continue
                    age=0
                    while age<60 and br[t-3-age] is not None and br[t-3-age]>=SHARE: age+=1
                    placed=since[f,l,s];fresh=placed==a0+t;e,tk=(b[0],1) if fresh and b[0]<P else (P,0);i=f"{f}|{l}|{s}|{a0+t}"
                    p=dict(id=i,form=f,leg=l,sym=s,minute=a0+t,time=iso((a0+t)*60),price=e,limit=P,ref=ref,taker=tk,w=w,regain=reg,depth=dep,rank=pos+1,orders=len(rank[:slots]),breadth=round(g,3),placed=placed,until=((a0+t-1)//REL)*REL+1+REL,gate_age=age,through=round(b[2]/P-1,5),dollars_minute=round(b[4]),impact=round((q/S(s,t-17)-1),5) if S(s,t-17) else None)
                    use[k].append(p);fills.append(p)
        msgs['new']+=sum(prev.get(x)!=y for x,y in now.items());msgs['cancel']+=sum(now.get(x)!=y for x,y in prev.items());prev=now
    # single trades of each filled order (one download per coin and minute)
    shots=[r for r in log.rows if r['type']=='books'];by={}
    for p in fills: by.setdefault(p['sym'],set()).add(('f',p['placed']*60,p['until']*60))
    for p,(i,x,why) in exits: by.setdefault(p['sym'],set()).add(('x',a0+i,0))
    def work(s): return {(s,)+j:(quiet(trades,s,j[1],j[2]) if j[0]=='f' else quiet(sale,s,j[1])) for j in sorted(by[s],key=str)}      # one coin after the other, coins side by side
    cache={}
    with ThreadPoolExecutor(5) as ex:
        for d in ex.map(work,list(by)): cache.update(d)
    lost=sorted({k[0] for k,v in cache.items() if v=='unread'})
    if lost and patient: return dict(ok=False,failed=len(lost),failed_coins=lost[:10],why='single trades not readable'),[]
    cache={k:(None if v=='unread' else v) for k,v in cache.items()}
    for p in fills:
        T=cache[p['sym'],'f',p['placed']*60,p['until']*60];q0=None;r=next((r for r in reversed(shots) if secs(r['at'])<=p['placed']*60),None);bk=r and r['books'].get(p['sym']);snap=secs(r['at']) if r else 0      # never a book from after the order was placed
        if bk and p['placed']*60-snap<=MAXBOOKAGE*60: z=dict(zip(BANDS,bk[2:]));p['book_age_h']=round((p['placed']*60-snap)/3600,2);near=str(min((1,2,5,8,12,16),key=lambda d:abs(d-100*p['depth'])));q0=z[near]
        p['queue_usd']=q0;p['trades']=dict(study(T[0],p['limit'],p['placed'],p['minute'],p['until'],q0),cut=T[1]) if T else None
        i=p['minute']-a0;p['after']={str(h):round(S(p['sym'],i+h)/p['price']-1,5) for h in(1,5,15) if S(p['sym'],i+h)};OUT.append(('fill',p))
    for p,(i,x,why) in exits:
        real=cache[p['sym'],'x',a0+i,0];path=[Bar[p['sym']][a0+q][2] for q in range(max(p['minute']-a0,0),i) if a0+q in Bar[p['sym']]];o=dict(id=p['id'],form=p['form'],minute=a0+i,time=iso((a0+i)*60),price=x,why=why,real_sale_price=real,held_min=a0+i-p['minute'],lowest_pct=round(100*(min(path)/p['price']-1),2) if path else None,weight=p['w'])
        for nm,(mk,tk) in FEES.items(): o['net_'+nm]=round((real or x)/p['price']-1-(tk if p['taker'] else mk)-tk-(0 if real else .0015),6)
        o['fill_time']=p['time'];OUT.append(('exit',o))
    G=[a0+t for t in gate];top=max([x for x in br[A-a0:n] if x is not None],default=None)
    return dict(ok=True,failed=len(failed),failed_coins=failed[:10],gate_minutes=len(G),gate_first=iso(G[0]*60) if G else None,gate_last=iso(G[-1]*60) if G else None,max_breadth=round(top,3) if top is not None else None,touched=touch,fills=len(fills),exits=len(exits),open=sum(map(len,use.values())),orders_new=msgs['new'],orders_cancelled=msgs['cancel'],minutes_without_breadth=sum(x is None for x in br[A-a0:n]),lines=len(OUT),unread_trades=lost),OUT
def summary(log):
    F={r['id']:r for r in log.rows if r['type']=='fill'};X={r['id']:r for r in log.rows if r['type']=='exit'};print('lines',log.n,'void',len(log.orphans),'half lines',log.torn,'bad lines',log.bad,'runs',sum(r['type']=='run' for r in log.rows),'last',next((r['to'] for r in reversed(log.rows) if r['type']=='run'),None))
    for f in FORMS:
        x=[X[i] for i in F if F[i]['form']==f and i in X];d={}
        for r in x: d.setdefault(r['fill_time'][:10],[]).append(r['net_research'])
        full=[F[i]['trades']['delay0']['1000'] for i in F if F[i]['form']==f and F[i].get('trades')]
        print(f, 'fills',sum(F[i]['form']==f for i in F),'closed',len(x),'days',len(d),'mean net %',round(100*sum(r['net_research'] for r in x)/len(x),2) if x else None,'account %',round(100*sum(r['net_research']*r['weight'] for r in x),3),'share of $1,000 really tradable',round(sum(full)/len(full),2) if full else None)
def verdict(log):
    """main form C. One observation = one episode (fill days less than JOIN days apart), equal weight; an order counts with the share of $1,000 really tradable 5 seconds late"""
    F={r['id']:r for r in log.rows if r['type']=='fill' and r['form']=='C'};X={r['id']:r for r in log.rows if r['type']=='exit' and r['form']=='C'};D={};runs=[r for r in log.rows if r['type']=='run' and r['ok']]
    if not runs: return dict(verdict='no run yet')
    day=lambda m:m//1440
    for i,f in F.items(): D.setdefault(day(f['minute']),[]).append(i)
    E=[]
    for d in sorted(D):
        if E and d-E[-1][-1]<JOIN: E[-1].append(d)
        else: E.append([d])
    now=day(runs[-1]['to_minute']);first=day(runs[0]['from_minute']);E=[e for e in E if now-e[-1]>JOIN and all(i in X for d in e for i in D[d])]      # finished episodes only
    ids=lambda e:[i for d in e for i in D[d]]
    def m(e,k):
        n=u=0.
        for i in ids(e):
            t=F[i].get('trades');s=t['delay5']['1000'] if t else 0.;u+=s;n+=s*X[i][k]
        return n/u if u>0 else 0.
    def shares(es): v=[(F[i]['trades']['delay5']['1000'] if F[i].get('trades') else 0.) for e in es for i in ids(e)];return sum(v)/len(v) if v else None
    def t(v): a=sum(v)/len(v);s=(sum((x-a)**2 for x in v)/(len(v)-1))**.5;return a/s*len(v)**.5 if s>0 else 0.
    def crit(n): z=Z1;d=n-1;return z+(z**3+z)/(4*d)+(5*z**5+16*z**3+3*z)/(96*d*d)      # Student, one-sided 1% a look; the results are skewed, so that both looks together give about 6% false alarms (attack2.py)
    o=dict(episodes=len(E),months=round((now-first)/30.44,1),filled=shares(E));mon={}
    for i in X: mon[X[i]['time'][:7]]=mon.get(X[i]['time'][:7],0)+X[i]['weight']*X[i]['net_research']
    o['worst_month_pct']=round(100*min(mon.values(),default=0),3);v=None
    if o['worst_month_pct']<-2: v='STOP: 2% lost in a month'
    for n in (STOPAT,)+LOOKS:
        if v or len(E)<n: break
        e=E[:n];a=[m(x,'net_research') for x in e];b=[m(x,'net_lowest_tier') for x in e];o[f'first_{n}']=dict(mean=round(100*sum(a)/n,3),t=round(t(a),2),need=round(crit(n),2),mean_lowest_tier=round(100*sum(b)/n,3),filled=round(shares(e),3))
        if n==STOPAT: v='STOP: below zero after 12' if sum(a)<0 else 'STOP: under half of the orders fill' if shares(e)<.5 else None
        elif t(a)>crit(n) and shares(e)>=.8 and sum(b)>0: v=f'PASS at {n}'
        elif n==LOOKS[-1]: v='NOT PASSED at the last look'
    if not v and o['months']>=MONTHS: v='NO VERDICT: 24 months over, report as it is'
    o['verdict']=v or 'running';return o
def main(a):
    f=a[a.index('--log')+1] if '--log' in a else os.path.join(HERE,'crash_record.jsonl')
    if ('--verify' in a or '--verdict' in a) and not os.path.exists(f): print('no such log');return 1
    try: log=Log(f)
    except BlockingIOError: print('another run holds the log');return 0
    if '--verify' in a: summary(log);return 1 if log.bad else 0
    if '--verdict' in a: print(json.dumps(verdict(log),indent=1));return 1 if log.bad else 0
    if log.bad: print('altered or missing lines',log.bad,'- nothing written; put back the last committed log');return 3
    replay='--replay' in a;runs=[r for r in log.rows if r['type']=='run'];code=sha()
    if runs and (runs[-1]['code']!=code or runs[-1]['replay']!=replay): print('other program or other kind of log - nothing written');return 4
    if log.orphans: log.add('void',lines=log.orphans,what='lines of a block that broke off before its run line')
    good=[r for r in runs if r['ok']];t0=time.time();grid=lambda m:(m-1)//REL*REL+1
    if replay:
        i=a.index('--replay');A,E=[grid(calendar.timegm(time.strptime(x,'%Y-%m-%dT%H:%M'))//60) for x in a[i+1:i+3]];month=None
        if not any(r['type']=='universe' for r in log.rows): log.add('universe',month='replay',coins=json.load(open(a[a.index('--universe')+1])))
        if good: A=max(A,good[-1]['to_minute'])
    else:
        c=clock()                                      # the exchange's clock rules, not the machine's
        if c is None: print('exchange clock not readable');return 2
        OFF[0]=c-time.time();E=grid(int(c//60)-LAG);month=iso(c)[:7];A=good[-1]['to_minute'] if good else E
        if not good:                                   # the record begins now: list first, no past minutes
            if universe(log,month) is None: print('no universe');return 2
            log.add('run',version=VERSION,code=code,at=iso(c),ok=True,start=True,replay=False,**{'from':iso(E*60),'to':iso(E*60)},from_minute=E,to_minute=E,clock_off_s=round(-OFF[0],1))
    rc=0
    while E-A>=REL and time.time()-t0<BUDGET:
        B=min(A+BLOCK,E);c0=list(COUNT);t1=time.time();coins=[r for r in log.rows if r['type']=='universe'][-1]['coins'];patient=E-A<PATIENCE or replay
        try: r,L=span(log,coins,A,B,patient)
        except Unread as e: r,L=dict(ok=False,failed=1,failed_coins=[str(e)],why='not readable'),[]
        d=dict(version=VERSION,code=code,at=iso(now()),**{'from':iso(A*60),'to':iso(B*60)},from_minute=A,to_minute=B,calls=COUNT[0]-c0[0],calls_failed=COUNT[1]-c0[1],seconds=round(time.time()-t1,1),gone=sorted(GONE),replay=replay,**r);log.block(L+[('run',d)]);print(canon({k:v for k,v in log.rows[-1].items() if k not in('prev','code')}),flush=True)
        if not r['ok']: rc=2;break
        A=B
    if E-A>=REL and not rc: print('behind by',E-A,'minutes, run again')
    if not replay:
        U=[r for r in log.rows if r['type']=='universe'][-1]
        if not rc and E-A<REL and U['month']!=month: universe(log,month)      # new month: holds for minutes after this point only
        coins=[r for r in log.rows if r['type']=='universe'][-1]['coins']
        with ThreadPoolExecutor(5) as ex: Z={b['sym']:[b['at'][11:19],b['spread_pct']]+[round(b['bids_usd_within_pct'][k]) for k in BANDS] for b in ex.map(book,coins) if b}
        log.add('books',at=iso(now()),fields=['time','spread_pct']+['bids_usd_within_'+k for k in BANDS],books=Z)      # 'at' is the time of the last one: a book counts only for orders placed later
    return rc
if __name__=='__main__': sys.exit(main(sys.argv[1:]))
