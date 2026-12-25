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
