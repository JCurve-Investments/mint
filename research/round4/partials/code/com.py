import os,sys,json; os.environ['E8_RAW']='/tmp/e8/raw'; sys.dont_write_bytecode=True
sys.path.insert(0,"/home/user/mint/research/refine/bench"); from dd import *
OUT="/home/user/mint/research/round4/partials/out/"; RP='/tmp/e8/raw/r4_partials/'; A20,Z='2020-01-01','2025-06-26'
def save(n,o): json.dump(clean(o),open(OUT+n+'.json','w'),indent=1)
def cut(x): x=x[x.index<END]; assert x.index.max()<END; return x
def ybar(f):
    """Yahoo json -> adjusted closes, dates from the exchange's own calendar, cut"""
    try: r=json.load(open(f))['chart']['result'][0]; t=pd.to_datetime(r['timestamp'],unit='s',utc=True).tz_convert(r['meta']['exchangeTimezoneName']).tz_localize(None).normalize()
    except Exception: return None
    q=r['indicators']; a=(q.get('adjclose') or [{}])[0].get('adjclose') or q['quote'][0]['close']; s=pd.Series(a,t,dtype=float).dropna(); s=s[~s.index.duplicated()]; s=s[(s>0)&(s.index<END)]; return s
def allcoins(least):
    """Binance dollar coins, dead ones included; a series is cut where trading stopped 2+ days and came back over 4 times higher or 80% lower (relaunch or new units)"""
    C=pd.read_parquet('/tmp/e8/raw/income/coins.parquet'); C['date']=pd.to_datetime(C.date); C=C[C.date<END]; O={}
    for k,g in C.groupby('s'):
        g=g.set_index('date').sort_index(); g=g[g.c.astype(float)>0]; s=g.c.astype(float); r=s.pct_change(); d=s.index.to_series().diff().dt.days; j=np.flatnonzero(((d>=2)&((r>3)|(r<-.8))).values); b=[0,*j,len(s)]; pc=[(a,e) for a,e in zip(b[:-1],b[1:]) if e-a>=least]
        for n,(a,e) in enumerate(pc): O[k.replace('USDT','',1) if k.endswith('USDT') and n==0 else k+f'_{n}']=(s.iloc[a:e],g.qv.astype(float).iloc[a:e])
    return {k:v for k,v in O.items() if v[0].pct_change().std()>.01}
