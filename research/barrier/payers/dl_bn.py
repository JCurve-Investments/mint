"""Dated contracts, perpetuals, funding, coin spot. Monthly archive files to 2025-06 only."""
import subprocess,re,io,zipfile,pandas as pd,concurrent.futures as cf,os
L='https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'; B='https://data.binance.vision/'
def ls(p):
    o=[];m=''
    while 1:
        x=subprocess.run(['curl','-s','--retry','3',f'{L}?prefix={p}&marker={m}'],capture_output=True,text=True).stdout; k=re.findall('<Key>([^<]+)',x); o+=k
        if '<IsTruncated>true' not in x: return [i for i in o if i.endswith('.zip') and re.search(r'(\d{4}-\d\d)\.zip',i).group(1)<'2025-07']
        m=k[-1]
def get(k):
    f='/tmp/payers/bn/'+k.replace('/','_')
    if not os.path.exists(f): subprocess.run(['curl','-s','-f','--retry','3',B+k,'-o',f])
    try: z=zipfile.ZipFile(f); t=z.read(z.namelist()[0]).decode()
    except Exception as e: print('bad',k); return None
    d=pd.read_csv(io.StringIO(t),header=None,low_memory=False); return d[pd.to_numeric(d[0],errors='coerce').notna()].astype(str)
def many(P,name,cols):
    with cf.ThreadPoolExecutor(12) as e:
        K=[k for x in e.map(lambda s:[(s[0],k) for k in ls(s[1])],P) for k in x]; R=list(e.map(lambda k:(k[0],get(k[1])),K))
    o=[]
    for s,d in R:
        if d is None: continue
        d=d.iloc[:,list(cols.values())].astype(float); d.columns=list(cols); d.t=(d.t//(1000 if d.t.max()<1e14 else 1e6)).astype('int64'); d['s']=s; o.append(d)
    x=pd.concat(o); x=x[pd.to_datetime(x.t,unit='s')<'2025-07-01'].drop_duplicates(['s','t']); x.to_parquet(f'/tmp/payers/{name}.parquet'); print(name,len(x),x.s.nunique(),flush=True)
k=dict(t=0,o=1,h=2,l=3,c=4,v=5)
C='BTC ETH ADA BCH BNB DOT LINK LTC XRP SOL'.split(); x=subprocess.run(['curl','-s',f'{L}?prefix=data/futures/cm/monthly/klines/&delimiter=/'],capture_output=True,text=True).stdout
S=[s for s in re.findall(r'klines/([A-Z0-9]+USD_\d{6})/',x) if s.split('USD_')[0] in C and s[-6:]<'251227']
U=[s.replace('USD_','USDT_') for s in S if s[:3] in('BTC','ETH') and s[-6:]>'210101']
many([(s,f'data/futures/cm/monthly/klines/{s}/1h/') for s in S+[c+'USD_PERP' for c in C]],'cm',k)
many([(s,f'data/futures/um/monthly/klines/{s}/1h/') for s in U+['BTCUSDT','ETHUSDT']],'um',k)
many([(c,f'data/futures/um/monthly/fundingRate/{c}/') for c in('BTCUSDT','ETHUSDT')],'umf',dict(t=0,f=2))
many([(c+'USD_PERP',f'data/futures/cm/monthly/fundingRate/{c}USD_PERP/') for c in C],'cmf',dict(t=0,f=2))
many([(c+'USD_PERP',f'data/futures/cm/monthly/premiumIndexKlines/{c}USD_PERP/1h/') for c in C],'cmp',k)
many([(c,f'data/spot/monthly/klines/{c}USDT/1h/') for c in('ETH','ETC','LTC','BCH')],'spot',k)
