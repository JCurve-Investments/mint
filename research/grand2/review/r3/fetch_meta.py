"""Settlement and dates for contracts first seen in the fresh weeks: only names dated before July 2025, outside Financials and Crypto; anything closing later is dropped unread."""
import sys,os,urllib.parse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pnl import *; from fetch_tape import get
have=set(); [have.update(pd.read_parquet(f,columns=['ticker']).ticker) for f in glob.glob(TH+'markets/*.parquet')+glob.glob(MY+'markets/*.parquet')]
miss=set(json.load(open(TH+'missing.json')))|(set(json.load(open(MY+'missing.json'))) if os.path.exists(MY+'missing.json') else set())
T=set(); [T.update(pd.read_parquet(f,columns=['ticker']).ticker.cat.categories) for f in glob.glob(MY+'trades/*.parquet')]
O=[t for t in T if cat(t) not in('Financials','Crypto')]; L=sorted(t for t in O if named_ok(t) and t not in have and t not in miss)
print('names',len(T),'outside the two classes',len(O),'left out by name',sum(not named_ok(t) for t in O),'to fetch',len(L),flush=True)
rows=[];i=0;late=0;gone=set()
def ask(b):
    try: return get('/historical/markets?limit=1000&tickers='+','.join(urllib.parse.quote(x) for x in b)).get('markets') or []
    except Exception as e:
        if len(b)==1: print('refused',b[0],e); return []
        h=len(b)//2; return ask(b[:h])+ask(b[h:])
while i<len(L):
    j=i;u=0
    while j<len(L) and u+len(L[j])+3<7000 and j-i<400: u+=len(L[j])+3; j+=1
    b=L[i:j]; i=j; got=set()
    for m in ask(b):
        got.add(m['ticker'])
        if m['close_time']>='2025-07-01': late+=1; gone.add(m['ticker']); continue
        rows.append(dict(ticker=m['ticker'],event=m['event_ticker'],result=m['result'],value=m.get('settlement_value_dollars'),open=m['open_time'],close=m['close_time'],vol=float(m.get('volume_fp') or 0)))
    gone|=set(b)-got
if rows: pd.DataFrame(rows).to_parquet(MY+f"markets/m{len(glob.glob(MY+'markets/*')):03d}.parquet")
json.dump(sorted(miss|gone),open(MY+'missing.json','w')); print('kept',len(rows),'later close dropped',late,'not returned',len(gone)-late)
