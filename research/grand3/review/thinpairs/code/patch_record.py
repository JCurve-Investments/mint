"""Makes record_fixed.py from the team's record_thin.py; every edit must match exactly once."""
import os
H=os.path.dirname(os.path.abspath(__file__));s=open(H+"/../../../thinpairs/live/record_thin.py").read()
def ed(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
ed('Standard library only."""','Standard library only. This is the reviewed copy (research/grand3/review/thinpairs); the changes are listed in REVIEW.md there."""')
ed('VERSION="1.0"','VERSION="2.0-reviewed"')
ed('BAD=re.compile(r"(UP|DOWN|BULL|BEAR)$")','BAD=re.compile(r"(UP|DOWN|BULL|BEAR)$");MOVE=.10;STALE=60          # MOVE: % paid when a place among the 20 changes its quote coin; STALE: seconds without a trade in the busy pair after which no order may stand\nleveraged=lambda b,S:bool(BAD.search(b)) and BAD.sub("",b)+"USDT" in S      # BTCUP is one, JUP is a coin')
# --- broken files count as unreadable, not as a crash
ed('''    if b is None: return None
    z=zipfile.ZipFile(io.BytesIO(b));R=[]
    for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
        if r and r[0][0].isdigit(): R.append([r[c] for c in cols])
    return R''','''    if b is None: return None
    try:
        z=zipfile.ZipFile(io.BytesIO(b));R=[]
        for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if r and r[0][:1].isdigit(): R.append([r[c] for c in cols])
        return R
    except Exception: COUNT[1]+=1;LOST.append(f"broken {sym} {kind} {day}");raise IOError(sym)      # half or damaged file: the check sum inside the zip fails''')
ed('("&marker="+m if m else "")','("&marker="+urllib.parse.quote(m,safe="/") if m else "")')
# --- fills belong to the day line that closes them
ed('''        done={r["day"] for r in s.rows if r["type"]=="day"};s.void=[r["n"] for r in s.rows if r["type"]=="fill" and r["day"] not in done]      # fills of a day without its day line do not count''','''        s.void=set();open_=[]      # a fill counts only if it stands in the unbroken run of lines closed by its own day line; leftovers of a broken run never count, also not after the day is repeated
        for r in s.rows:
            if r["type"]=="fill": open_.append(r)
            else:
                k=r.get("lines",len(open_)) if r["type"]=="day" else 0;good=open_[len(open_)-k:] if 0<k<=len(open_) else [];good=[x for x in good if x["day"]==r["day"]];s.void|={x["n"] for x in open_}-{x["n"] for x in good};open_=[]
        s.void|={x["n"] for x in open_}''')
# --- seconds: also dollars traded and time of the last trade
ed('R=table("1s",sym,ds(n),(0,3,4,5))','R=table("1s",sym,ds(n),(0,3,4,5,7))')
ed('''    c=[None]*86400;l=[None]*86400
''','''    c=[None]*86400;l=[None]*86400;u=[0.]*86400
''')
ed('l[i]=float(r[1]) if float(r[3])>0 else float(r[2])','l[i]=float(r[1]) if float(r[3])>0 else float(r[2]);u[i]=float(r[4])')
ed('c=ff(c);return c,[a if a is not None else b for a,b in zip(l,c)]','''c=ff(c);p=[];k=-10**9
    for i,x in enumerate(u): k=i if x>0 else k;p.append(k)      # second of the last trade so far
    return c,[a if a is not None else b for a,b in zip(l,c)],u,p''')
ed('def fills_of(T,uc,ul,wc,mins,step,delay):','def fills_of(T,uc,ul,wc,mins,step,delay,uu,lastt):')
ed('if not sell or t<=70 or s//60','if not sell or t<=70 or t>=86395 or s//60')
ed('''        if b is None or w is None: continue
''','''        if b is None or w is None or i-lastt[i]>STALE: continue      # the busy pair stands still: its price is no value, no order
''')
ed('''sale=min(ul[e],ul[min(e+1,86399)])/wc[e]
''','''f=e
        while f<86399 and uu[f]<=0: f+=1      # sold only in a second in which the busy pair really traded
        sale=min(ul[e],ul[min(e+1,86399)],ul[f],ul[min(f+1,86399)])/wc[f]
''')
ed('sale=round(sale,10),','sale=round(sale,10),exit_wait=f-e,busy_usd=round((uu[f]+uu[min(f+1,86399)])*1.,2),')
ed('fills_of(tr[b,q],su[b][0],su[b][1],sq[q][0],cand[b,q],bars[b+q][1],dl)','fills_of(tr[b,q],su[b][0],su[b][1],sq[q][0],cand[b,q],bars[b+q][1],dl,su[b][2],su[b][3])')
# --- eligibility and crash gate from finished days only
ed('s[:-len(q)] not in STABLE and not BAD.search(s[:-len(q)])]','s[:-len(q)] not in STABLE and not leveraged(s[:-len(q)],S)];absent=[]')
ed('sum(x[3] for x in A[1440:] if x))','sum(x[3] for x in A[:1440] if x))      # dollars of the day before')
ed('o=sorted(x for x in cl if x)\n','o=sorted(x for x in cl[:1440] if x)      # price of the day before\n')
# --- files that are not there although the pair traded the day before
ed('''    def fine(s): return bars.get(s) not in(None,"lost")
''','''    def fine(s): return bars.get(s) not in(None,"lost")
    absent+=[s for s in bars if bars[s] is None and (s==\"BTCUSDT\" or s[:-4] in Q or isinstance(vol.get((s,n-1)),float) and vol[s,n-1]>0)]
''')
ed('''    for b,q in need:
        if any(x in(None,"lost")''','''    absent+=[b+q+" trades" for b,q in need if tr[b,q] is None]+[b+"USDT 1s" for b in su if su[b] is None]+[q+"USDT 1s" for q in sq if sq[q] is None]
    for b,q in need:
        if any(x in(None,"lost")''')
ed('''    if len(LOST)>MAXLOST*tot: return dict(ok=False,lost=len(LOST),lost_names=LOST[:10]),[]
''','''    lim=max(MAXLOST*(len(bars)+len(need)*2+len(sq)),2)
    if len(LOST)>lim or fresh and len(absent)>lim or any(not fine(q+"USDT") for _,q,_ in E if q in MAIN): return dict(ok=False,lost=len(LOST),lost_names=LOST[:10],absent=len(absent),absent_names=absent[:10]),[]
    where=[[sum(p.endswith(q) and not (q=="TUSD" and p.endswith("FDUSD")) for p in t) for q in MAIN] for t in TOP];moves=sum(sum(abs(a-b) for a,b in zip(x,y))/2 for x,y in zip(where,where[1:]))      # how often a place among the 20 changes its quote coin: each time its dollars must be changed
''')
ed('income_usdc_only=','eligible_usdc=sum(p[-4:]=="USDC" for p in {x[1] for r in R for x in r}),quote_moves=moves,absent=len(absent),absent_names=absent[:20],income_usdc_only=')
ed('def day(n,S,vol,ex):','def day(n,S,vol,ex,fresh=False):      # fresh: the newest day; many files not there then means "not all published yet"; a day later it means coins taken off the exchange')
# --- verdict
a=s.index("def verdict(log):");b=s.index("def main(a):")
s=s[:a]+'''def verdict(log):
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
'''+s[b:]
# --- main: no day can block the record for ever; nothing dies without a word
ed('S=S or set(symbols());c0=list(COUNT);t1=time.time();r=soft(day,n,S,vol,ex)','''c0=list(COUNT);t1=time.time()
            try: S=S or set(symbols());r=day(n,S,vol,ex,not replay and E-n<=1);why="files not published"
            except Exception as e: r="lost";why=f"{type(e).__name__} {str(e)[:80]}"
            if isinstance(r,tuple) and not r[0]["ok"]: why="refused: "+canon(r[0]);r="lost"
            for k in [k for k,v in vol.items() if v=="lost"]: del vol[k]      # ask again next time''')
ed('print(ds(n),"not published or not readable yet");return 0 if r is None else 2','print(ds(n),"not written yet:",why);return 2')      # 2 = come back in the next run (the job counts 0 as done for the day)
ed('print("time used up, run again");break','print("time used up, run again");return 2')
ed('why="files missing for over five days"','why=why[:400]')
ed('''            x,L=r
            if not x["ok"]: print(ds(n),"refused, unreadable files:",x);return 2
''','''            x,L=r
''')
open(H+"/../record_fixed.py","w").write(s);print("written",len(s))
