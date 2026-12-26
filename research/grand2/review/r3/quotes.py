"""Recorded one-minute quotes round a fixed random draw of runaway fills (jump over 20), and a fresh pull of the tape for some of them."""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pnl import *; from fetch_tape import get
L=join(pd.read_parquet(RUN+'fills_old.parquet')); L=L[L.t0>='2024-07-01'].copy(); L['jm']=L.px-np.fmin(L['last'],L.last1m)
z=pd.concat([L[(L.jm>20)&(L.pay>50)].sample(60,random_state=5),L[(L.jm>20)&(L.pay<50)].sample(30,random_state=5)]); f=MY+'quotes.json'; C=json.load(open(f)) if os.path.exists(f) else {}
for r in z.itertuples():
    e=int(r.t0.timestamp()); k=f'{r.ticker}|{e}'
    if k not in C:
        try: d=get(f'/historical/markets/{r.ticker}/candlesticks?start_ts={e-1800}&end_ts={min(e+900,1751327999)}&period_interval=1'); C[k]=[[c['end_period_ts'],c['yes_bid'],c['yes_ask'],c.get('volume'),c.get('price')] for c in d.get('candlesticks') or []]
        except Exception as x: C[k]=str(x)
json.dump(C,open(f,'w')); R=[]
def v(q,a): 
    x=q.get(a+'_dollars',q.get(a)); return None if x is None else float(x)*(100 if '.' in str(x) else 1)
for r in z.itertuples():
    e=int(r.t0.timestamp()); c=C[f'{r.ticker}|{e}']
    if not isinstance(c,list) or not c: continue
    pre=[x for x in c if x[0]<=e]; aft=[x for x in c if x[0]>=e+60]; dur=[x for x in c if e<x[0]<=e+60]
    if not pre: continue
    def fav(x,s): # price of the side the taker bought: ask and bid
        a,b=v(x[2],s),v(x[1],s); return (a,b) if not r.our_yes else (100-b if b is not None else None,100-a if a is not None else None)
    pa,pb=fav(pre[-1],'close'); aa,ab=fav(aft[0],'close') if aft else (None,None); hi=(v(dur[0][2],'high') if not r.our_yes else 100-v(dur[0][1],'low')) if dur else None
    R.append(dict(ticker=r.ticker,won=r.pay>50,last=r.last,ask_before=pa,bid_before=pb,ask_high_in_minute=hi,ask_after=aa,bid_after=ab,next1=r.next1m,wait=e-pre[-1][0]))
R=pd.DataFrame(R); R.to_csv(MY+'quotes.csv',index=False)
for w,g in R.groupby('won'): print('won' if w else 'lost',len(g)); print(g.drop(columns=['ticker','won']).astype(float).describe(percentiles=[.25,.5,.75]).round(1).to_string()); print('ask before >=98:',(g.ask_before>=98).mean(),' ask before<=last+5',(g.ask_before<=g['last']+5).mean())
# integrity: all trades of ten contracts again
o=pd.concat([pd.read_parquet(TH+f'trades/{w}.parquet').query('ticker in @T') for T in [list(z.ticker.head(10))] for w in [x[:10] for x in os.listdir(TH+'trades') if x>='2024-06']])
for t in z.ticker.head(10):
    a=0;c='';n=0;q=0
    while 1:
        d=get(f'/historical/trades?ticker={t}&limit=1000&min_ts=1719187200&max_ts=1751327999'+(f'&cursor={c}' if c else '')); 
        for x in d['trades']:
            wk=pd.Timestamp(x['created_time']); wk=(wk-pd.Timedelta(days=wk.dayofweek)).strftime('%Y-%m-%d')
            if os.path.exists(TH+f'trades/{wk}.parquet'): n+=1; q+=float(x['count_fp'])
        c=d.get('cursor')
        if not c: break
    m=o[o.ticker==t]; print(t,'api',n,q,'tape',len(m),m.n.sum())
