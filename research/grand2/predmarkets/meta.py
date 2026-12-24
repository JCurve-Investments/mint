"""Outcome and dates for every traded contract whose own name dates it before July 2025. usage: meta.py FIRSTWEEK LASTWEEK SHARE [SERIES REGEX]; SHARE = part of events kept, by a fixed hash of the event name"""
import hashlib,sys,os,re,glob,json,time,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import api; api.GAP=0.5
import pandas as pd
D='/home/user/w/data/r2/predmarkets/'
MON={m:i+1 for i,m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split())}
def named_before_lock(t):
    ok=False
    for y,m in re.findall(r'-(2[0-9])(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)',t):
        if (2000+int(y),MON[m])>=(2025,7): return False
        ok=True
    if ok: return True
    m=re.search(r'-(2[0-9])(?:-|$|Q|H)',t)
    return bool(m) and int(m.group(1))<=24
def event(t): return re.sub(r'^KX','',t.rsplit('-',1)[0])
def share(t): return int(hashlib.md5(event(t).encode()).hexdigest()[:8],16)/2**32
if __name__=='__main__':
    S=D+'series.json'
    if not os.path.exists(S):
        d=api.get('/series'); json.dump({s['ticker']:[s.get('category'),s.get('title'),s.get('frequency'),s.get('fee_type'),s.get('fee_multiplier')] for s in d['series']},open(S,'w'))
    fs=[f for f in sorted(glob.glob(D+'trades/*.parquet')) if sys.argv[1]<=os.path.basename(f)[:10]<=sys.argv[2]]
    done=set(); mf=sorted(glob.glob(D+'markets/*.parquet'))
    for f in mf: done|=set(pd.read_parquet(f,columns=['ticker']).ticker)
    miss=set(json.load(open(D+'missing.json'))) if os.path.exists(D+'missing.json') else set()
    T=set()
    for f in fs: T|=set(pd.read_parquet(f,columns=['ticker']).ticker.cat.categories)
    skip=[t for t in T if not named_before_lock(t)]
    L=sorted(t for t in T if named_before_lock(t) and t not in done and t not in miss)
    SH=float(sys.argv[3]); RX=re.compile(sys.argv[4]) if len(sys.argv)>4 else None
    L=[t for t in L if share(t)<SH and (RX is None or RX.match(t))]
    print('traded names',len(T),'left out by name',len(skip),'to fetch',len(L),flush=True)
    rows=[];k0=len(mf);late=0
    def ask(b):
        d=api.get('/historical/markets?limit=1000&tickers='+','.join(urllib.parse.quote(x) for x in b))
        if d.get('_err') in (400,414,500,502,503,504):
            if len(b)==1: print('refused',b[0],flush=True); return {'markets':[]}
            h=len(b)//2; return {'markets':(ask(b[:h]).get('markets') or [])+(ask(b[h:]).get('markets') or [])}
        if '_err' in d: print(d,flush=True); sys.exit(1)
        return d
    def flush():
        global rows,k0
        if rows: pd.DataFrame(rows).to_parquet(D+f'markets/{k0:04d}.parquet'); k0+=1; rows=[]
    i=0;k=0
    while i<len(L):
        j=i;u=0
        while j<len(L) and u+len(L[j])+3<7600 and j-i<500: u+=len(L[j])+3;j+=1
        b=L[i:j]; i=j; k+=1; d=ask(b)
        got=set()
        for m in d.get('markets') or []:
            got.add(m['ticker'])
            if m['close_time']>=api.LOCK: late+=1; miss.add(m['ticker']); continue
            rows.append(dict(ticker=m['ticker'],event=m['event_ticker'],result=m['result'],value=m.get('settlement_value_dollars'),open=m['open_time'],close=m['close_time'],vol=float(m['volume_fp'] or 0),strike=m.get('strike_type'),lo=m.get('floor_strike'),hi=m.get('cap_strike'),exp=m.get('expiration_value')))
        miss|=set(b)-got
        if len(rows)>=5000: flush()
        if k%10==1: print(time.strftime('%H:%M:%S'),i,len(rows),flush=True)
    flush(); json.dump(sorted(miss),open(D+'missing.json','w')); print('done; late dropped',late,'missing',len(miss))
