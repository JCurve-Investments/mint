#!/usr/bin/env python3
"""FWD-CRASH: paper record of hypothetical crash orders on Coinbase. Reads public data only; places no order, needs no login.

Each run rebuilds, minute by minute, the orders that the frozen forms would have had since the last finished run, from public
1-minute bars, single trades and order books, and appends the result to a JSONL file whose lines are chained by SHA-256.
Running it twice adds nothing twice; a missed hour or day is caught up later (24 hours a run at most).

usage: record.py [--log FILE]                       normal run (cron, hourly or rarer)
       record.py --verify [--log FILE]              check the chain and print a short summary
       record.py --replay FROM TO --universe FILE --log FILE    test on past days (UTC, e.g. 2025-02-03T00:00); never mix with the live log
Standard library only.
"""
import sys,os,json,time,math,hashlib,urllib.request,urllib.error,threading,calendar,fcntl
from concurrent.futures import ThreadPoolExecutor
API='https://api.exchange.coinbase.com';HERE=os.path.dirname(os.path.abspath(__file__));VERSION='1.0'
# ---------------- frozen rule ----------------
NCOINS=100;SHARE=.25;DROP=-.02;WIN=15;SCREEN=-.40;HOLD=240;THR=.001;REL=5;CARRY=30;MINVALID=50
# form: legs of (depth, share of the fall that must be regained, order size, money of the leg), all as shares of the account
FORMS={'base':[(.08,.5,.001,.10)],'A':[(.08,.5,.005,.10)],'B':[(.12,.5,.01,.10)],'C':[(.08,1.,.005,.05),(.16,1.,.005,.05)]}
SIZES=(100,1000,10000);DELAYS=(0,1,5,60);QUEUES=(1,2,5)
FEES={'research':(.0010,.0025),'small_account':(.0040,.0060)}      # maker, taker
STABLE=set('USDC USDT DAI PAX USDP GUSD BUSD TUSD PYUSD EUR EURC GBP USDS FDUSD PAXG XAUT WBTC CBETH LSETH MSOL JITOSOL CBBTC WETH USD1 USDE USDG RLUSD XSGD ZUSD MUSD AUDD CADC SYRUPUSDC'.split())
MAXSPAN=1440;LAG=7                                                 # minutes a run at most; newest minutes left for the next run
# ---------------- web ----------------
_lk=threading.Lock();_nx=[0.];COUNT=[0,0]
def get(u,tries=5):
    for k in range(tries):
        with _lk: w=max(0,_nx[0]-time.time());_nx[0]=max(_nx[0],time.time())+.125
        time.sleep(w);COUNT[0]+=1
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(API+u,headers={'User-Agent':'python'}),timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code in(400,401,403,404): break      # refused or unknown: note it, do not press on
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
    if not x: return None
    t,i=secs(x[0]['time']),x[0]['trade_id'];ANCH.setdefault(s,{})[i]=t;return t,i
def trades(s,a,b,cap=40):
    """trades with a <= time < b seconds, oldest first: (time, price, size, taker sold). Finds the place by interpolation between known trade numbers, then bisection."""
    if s not in ANCH or max(ANCH[s].values())<b:
        r=get(f'/products/{s}/trades?limit=1')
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
        if not x: break
        R+=[(secs(y['time']),float(y['price']),float(y['size']),y['side']=='buy') for y in x];cur=x[-1]['trade_id']
        if R[-1][0]<a: break
    else: R.append(None)
    cut=R and R[-1] is None
    if cut: R.pop()
    R=sorted(x for x in R if a<=x[0]<b);return R,bool(cut)
def book(s):
    b=get(f'/products/{s}/book?level=2')
    if not b or not b.get('bids') or not b.get('asks'): return None
    bid,ask=float(b['bids'][0][0]),float(b['asks'][0][0]);mid=(bid+ask)/2;o={str(d):0. for d in(1,2,5,8,12,16)}
    for p,q,_ in b['bids']:
        p=float(p);z=100*(1-p/mid)
        for d in(1,2,5,8,12,16):
            if z<=d: o[str(d)]+=p*float(q)
        if z>16: break
    return dict(sym=s,at=iso(time.time()),spread_pct=round(100*(ask/bid-1),4),bids_usd_within_pct={k:round(v) for k,v in o.items()})
# ---------------- chained log ----------------
canon=lambda d:json.dumps(d,sort_keys=True,separators=(',',':'))
class Log:
    def __init__(s,f):
        s.f=f;s.rows=[];s.last='0'*64;s.bad=[];os.makedirs(os.path.dirname(os.path.abspath(f)),exist_ok=True);s.fd=open(f,'a+');fcntl.flock(s.fd,fcntl.LOCK_EX|fcntl.LOCK_NB);s.fd.seek(0);raw=s.fd.read();s.cut=bool(raw) and not raw.endswith('\n')
        for i,l in enumerate(raw.split('\n')):
            if not l: continue
            try: d=json.loads(l);h=d.pop('hash');good=d['prev']==s.last and hashlib.sha256(canon(d).encode()).hexdigest()==h
            except Exception: s.bad.append(i+1);continue
            s.last=h                      # the chain goes on from what the line itself states, so one altered line is named once
            if good: s.rows.append(d)
            else: s.bad.append(i+1)
    def add(s,kind,**d):
        d.update(type=kind,prev=s.last,n=len(s.rows)+1);d=json.loads(canon(d));h=hashlib.sha256(canon(d).encode()).hexdigest()
        s.fd.write(('\n' if s.cut else '')+canon(dict(d,hash=h))+'\n');s.cut=False;s.fd.flush();os.fsync(s.fd.fileno());s.last=h;s.rows.append(d)
def sha(): return hashlib.sha256(open(os.path.abspath(__file__),'rb').read()).hexdigest()
# ---------------- universe ----------------
def universe(log,month):
    for r in reversed(log.rows):
        if r['type']=='universe' and r['month']==month: return r['coins']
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
    log.add('universe',month=month,coins=[s for _,s in V],usd30=[round(v) for v,_ in V],at=iso(time.time()));return [s for _,s in V]
# ---------------- fill study on single trades ----------------
def study(T,P,placed,minute,fresh_taker,q0):
    """T trades from placement on. Returns for each size and delay the share filled at our price by price priority, and for the queue models."""
    end=(minute+REL)*60;out={}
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
    if not r: return None
    u=v=0.
    for t,p,q,sell in r[0]:
        if sell: u+=p*q;v+=q
        if u>=1000: break
    return round(u/v,10) if v else None
# ---------------- one span of minutes ----------------
def span(log,coins,A,B,live,books=True):
    openp={};cut=max([i for i,r in enumerate(log.rows) if r['type']=='run' and r['ok']],default=-1)
    for r in log.rows[:cut+1]:
        if r['type']=='fill': openp[r['id']]=r
        elif r['type']=='exit': openp.pop(r['id'],None)
    done={(r['type'],r['id']) for r in log.rows[cut+1:] if r['type'] in('fill','exit')}      # lines of a run that broke off: rebuilt, not written twice
    need=sorted(set(coins)|{p['sym'] for p in openp.values()});a0=min([A]+[p['minute'] for p in openp.values()])-90
    with ThreadPoolExecutor(6) as ex: R=dict(zip(need,ex.map(lambda s:bars(s,a0,B),need)))
    failed=[s for s in need if R[s] is None]
    if len(failed)>.1*len(need): return dict(ok=False,failed=len(failed))
    n=B-a0;C={};Bar={};V={}
    for s in need:
        z=R[s] or {};c=[None]*n;last=None;age=999;cv=[0.]*(n+1)
        for i in range(n):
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
    S=lambda s,i:C[s][i] if 0<=i<n else None
    hourly={}
    def screen(s,i):
        """not down over 40% in 24 hours; hourly closes, finished hours only"""
        if s not in hourly: r=get(f'/products/{s}/candles?granularity=3600&start={iso((a0-1600)*60)}&end={iso(B*60)}');hourly[s]={t//3600:c for t,l,h,o,c,v in (r or [])}
        h=((a0+i)-1440)//60-1;p=next((hourly[s][q] for q in range(h,h-6,-1) if q in hourly[s]),None);return p is None or C[s][i]/p-1>=SCREEN
    use={(f,j):[p for p in openp.values() if p['form']==f and p['leg']==j] for f in FORMS for j in range(len(FORMS[f]))};free={k:{} for k in use}      # free: money of an exit in this minute, usable from the next
    gate=[];msgs=dict(new=0,cancel=0);prev={};touch=0;exits=[];fills=[]
    def try_exit(p,now):
        """exit decided from finished closes after the fill minute; needs the next bar"""
        i0=p['minute']-a0;goal=p['price']+p['regain']*(p['ref']-p['price']);hit=False
        for i in range(max(i0+1,0),min(now,n)):
            b=Bar[p['sym']].get(a0+i)
            if b and (hit or i-i0-1>=HOLD): return i,b[0],('goal' if hit else 'time')
            if b and b[3]>=goal: hit=True
        if now-i0>HOLD+720: return now-1,S(p['sym'],now-1) or p['price'],'no trading for 12 hours'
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
            continue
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
                    ref,q,sd=E[s];P=ref*(1-dep);now[f,l,s]=P;b=Bar[s].get(a0+t)
                    if not b: continue
                    if b[2]<=P: touch+=1
                    if not b[2]<P*(1-THR): continue
                    age=0
                    while age<t and br[t-3-age] is not None and t-3-age>=0 and br[t-3-age]>=SHARE: age+=1
                    placed=max(a0+t-((a0+t-1)%REL),a0+t-age);fresh=placed==a0+t;e,tk=(b[0],1) if fresh and b[0]<P else (P,0);i=f"{f}|{l}|{s}|{a0+t}"
                    p=dict(id=i,form=f,leg=l,sym=s,minute=a0+t,time=iso((a0+t)*60),price=e,limit=P,ref=ref,taker=tk,w=w,regain=reg,depth=dep,rank=pos+1,orders=len(rank[:slots]),breadth=round(g,3),placed=placed,gate_age=age,through=round(b[2]/P-1,5),dollars_minute=round(b[4]),impact=round((q/S(s,t-17)-1),5) if S(s,t-17) else None)
                    use[k].append(p);fills.append(p)
        msgs['new']+=sum(prev.get(x)!=y for x,y in now.items());msgs['cancel']+=sum(now.get(x)!=y for x,y in prev.items());prev=now
    # single trades of each filled order (one download per coin and minute)
    lastbook={r['sym']:r for r in log.rows if r['type']=='book'};by={}
    for p in fills: by.setdefault(p['sym'],set()).add(('f',p['placed']*60,(p['minute']+REL)*60))
    for p,(i,x,why) in exits: by.setdefault(p['sym'],set()).add(('x',a0+i,0))
    def work(s): return {(s,)+j:(trades(s,j[1],j[2]) if j[0]=='f' else sale(s,j[1])) for j in sorted(by[s],key=str)}      # one coin after the other, coins side by side
    cache={}
    with ThreadPoolExecutor(5) as ex:
        for d in ex.map(work,list(by)): cache.update(d)
    for p in fills:
        if ('fill',p['id']) in done: continue
        T=cache[p['sym'],'f',p['placed']*60,(p['minute']+REL)*60];bk=lastbook.get(p['sym']);q0=None
        if bk: z=bk['bids_usd_within_pct'];near=str(min((1,2,5,8,12,16),key=lambda d:abs(d-100*p['depth'])));q0=z[near];p['book_age_h']=round((p['minute']*60-secs(bk['at']))/3600,1)
        p['queue_usd']=q0;p['trades']=dict(study(T[0],p['limit'],p['placed'],p['minute'],p['taker'],q0),cut=T[1]) if T else None
        i=p['minute']-a0;p['after']={str(h):round(S(p['sym'],i+h)/p['price']-1,5) for h in(1,5,15) if S(p['sym'],i+h)};log.add('fill',**p)
    for p,(i,x,why) in exits:
        if ('exit',p['id']) in done: continue
        real=cache[p['sym'],'x',a0+i,0];path=[Bar[p['sym']][a0+q][2] for q in range(max(p['minute']-a0,0),i) if a0+q in Bar[p['sym']]];o=dict(id=p['id'],form=p['form'],minute=a0+i,time=iso((a0+i)*60),price=x,why=why,real_sale_price=real,held_min=a0+i-p['minute'],lowest_pct=round(100*(min(path)/p['price']-1),2) if path else None,weight=p['w'])
        for nm,(mk,tk) in FEES.items(): o['net_'+nm]=round((real or x)/p['price']-1-(tk if p['taker'] else mk)-tk-(0 if real else .0015),6)
        log.add('exit',**o)
    if live and books:
        hot=[s for s in coins if gate and gate[-1]>=n-10 and s in {x[2] for x in prev}][:30];h=int(time.time()//3600);rot=[coins[(h*10+i)%len(coins)] for i in range(10)]
        for s in dict.fromkeys(hot+rot):
            b=book(s)
            if b: log.add('book',gate_open=bool(hot),**b)
    G=[a0+t for t in gate];top=max([x for x in br[A-a0:] if x is not None],default=None)
    return dict(ok=True,failed=len(failed),failed_coins=failed[:10],gate_minutes=len(G),gate_first=iso(G[0]*60) if G else None,gate_last=iso(G[-1]*60) if G else None,max_breadth=round(top,3) if top is not None else None,touched=touch,fills=len(fills),exits=len(exits),open=sum(map(len,use.values())),orders_new=msgs['new'],orders_cancelled=msgs['cancel'],minutes_without_breadth=sum(x is None for x in br[A-a0:]))
def summary(log):
    F={r['id']:r for r in log.rows if r['type']=='fill'};X={r['id']:r for r in log.rows if r['type']=='exit'};print('lines',len(log.rows),'bad lines',log.bad,'runs',sum(r['type']=='run' for r in log.rows),'last',next((r['to'] for r in reversed(log.rows) if r['type']=='run'),None))
    for f in FORMS:
        x=[X[i] for i in F if F[i]['form']==f and i in X];d={}
        for r in x: d.setdefault(r['id'].split('|')[3] and r['time'][:10],[]).append(r['net_research'])
        full=[F[i]['trades']['delay0']['1000'] for i in F if F[i]['form']==f and F[i].get('trades')]
        print(f, 'fills',sum(F[i]['form']==f for i in F),'closed',len(x),'days',len(d),'mean net %',round(100*sum(r['net_research'] for r in x)/len(x),2) if x else None,'account %',round(100*sum(r['net_research']*r['weight'] for r in x),3),'share of $1,000 really tradable',round(sum(full)/len(full),2) if full else None)
def main(a):
    f=a[a.index('--log')+1] if '--log' in a else os.path.join(HERE,'crash_record.jsonl')
    try: log=Log(f)
    except BlockingIOError: print('another run holds the log');return 0
    if '--verify' in a: summary(log);return 1 if log.bad else 0
    if log.bad and not any(r['type']=='fault' and r.get('lines')==log.bad for r in log.rows): log.add('fault',what='unreadable or altered lines, skipped',lines=log.bad)
    replay='--replay' in a;runs=[r for r in log.rows if r['type']=='run' and r['ok']]
    if replay:
        i=a.index('--replay');A,B=[calendar.timegm(time.strptime(x,'%Y-%m-%dT%H:%M'))//60 for x in a[i+1:i+3]];coins=json.load(open(a[a.index('--universe')+1]))
        if runs: A=max(A,runs[-1]['to_minute'])
    else:
        B=int(time.time()//60)-LAG;A=runs[-1]['to_minute'] if runs else B-60
        if B-A>MAXSPAN: B=A+MAXSPAN
        coins=universe(log,iso(B*60)[:7])
    if B-A<5: print('nothing new');return 0
    t0=time.time();r=span(log,coins,A,B,not replay) if coins else dict(ok=False,failed='no universe')
    log.add('run',version=VERSION,code=sha(),at=iso(time.time()),**{'from':iso(A*60),'to':iso(B*60)},from_minute=A,to_minute=B,calls=COUNT[0],calls_failed=COUNT[1],seconds=round(time.time()-t0,1),replay=replay,**r);print(canon({k:v for k,v in log.rows[-1].items() if k not in('prev','code')}));return 0 if r['ok'] else 2
if __name__=='__main__': sys.exit(main(sys.argv[1:]))
