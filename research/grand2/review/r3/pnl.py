import pandas as pd,numpy as np,json,glob,re,os,sys
TH='/home/user/w/data/r2/predmarkets/'; MY='/home/user/w/data/r2/review_r3/'; RUN='/home/user/w/run/r2/review_r3/'
SER=json.load(open(TH+'series.json'))
MON={m:i+1 for i,m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split())}
def cat(t):
    s=t.split('-')[0]; b=re.sub('^KX','',s)
    if re.match('NASDAQ100|INX',b): return 'Financials'      # old index and coin series are missing from the series list
    if re.match('BTC|ETH|SOL|XRP|DOGE',b): return 'Crypto'
    for k in(s,'KX'+s,s[2:] if s.startswith('KX') else s):
        if k in SER: return SER[k][0]
    return None
def named_ok(t):
    ds=re.findall(r'-(2\d)('+'|'.join(MON)+')',t)
    if ds: return all((2000+int(y),MON[m])<(2025,7) for y,m in ds)
    m=re.search(r'-(2\d)(?:-|$|Q|H)',t); return bool(m) and int(m.group(1))<=24
def markets():
    m=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(TH+'markets/*.parquet'))+sorted(glob.glob(MY+'markets/*.parquet'))],ignore_index=True).drop_duplicates('ticker')
    m['close']=pd.to_datetime(m.close,format='ISO8601',utc=True); m['open']=pd.to_datetime(m.open,format='ISO8601',utc=True)
    assert (m.close<pd.Timestamp('2025-07-01',tz='UTC')).all(); return m
def join(r,cost=2.,cap=1000):
    r=r.merge(markets()[['ticker','event','result','value','open','close']],on='ticker',how='inner')
    r['cat']=r.ticker.map(cat); r=r[~r.cat.isin(['Financials','Crypto'])].copy()
    v=pd.to_numeric(r.value,errors='coerce').where(lambda x:x.notna(),r.result.map({'yes':1.,'no':0.}))
    r['v']=v; r=r[v.notna()&(r.t0<r.close)].copy(); r['pay']=np.where(r.our_yes,r.v,1-r.v)*100
    p=cost/100; r['fee']=np.where(r.t0>='2025-04-01',1.75*p*(1-p),0); r['pnl']=r.pay-cost-r.fee
    r['size']=np.minimum(cap,r.min_n/2); r['day']=r.close.dt.floor('D'); r['jump']=r.px-r['last']; return r
def cse(x,g,w=None):
    x=np.asarray(x,float); w=np.ones(len(x)) if w is None else np.asarray(w,float); m=(x*w).sum()/w.sum()
    s=pd.Series((x-m)*w).groupby(pd.factorize(pd.Series(g).astype(str))[0]).sum(); k=len(s); return m,np.sqrt((s**2).sum()*k/max(k-1,1))/w.sum()
def line(r,lab=''):
    if len(r)==0: return print(lab,'none')
    m,s=cse(r.pnl,r.day); a,b=cse(r.pnl,r.day,r['size']); e,f=cse(r.pnl,r.event)
    print(f"{lab:28s} n {len(r):6d} ev {r.event.nunique():5d} won {100*(r.pay/100).mean():5.2f}% eq {m:6.2f} ({s:.2f}; ev {f:.2f}) size {a:6.2f} ({b:.2f}) $cap {(r.pnl*r['size']).sum()/100:8.0f} $100 {(r.pnl*np.minimum(r['size'],100)).sum()/100:7.0f}")
