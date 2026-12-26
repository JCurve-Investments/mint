"""Hourly Binance spot candles, Nov 2019 to Jan 2025, for every coin named in 100+ headlines (public archive)."""
import requests,io,zipfile,pandas as pd,numpy as np,sys,json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/user/w/r/research/grand/news');import coins as C
MAJ=dict(ETH='Ethereum|Ether|ethereum',SOL='Solana',XRP='Ripple',DOGE='Dogecoin',ADA='Cardano',SHIB='Shiba Inu',BNB='Binance Coin|BNB Chain',DOT='Polkadot',LINK='Chainlink',LTC='Litecoin',AVAX='Avalanche',MATIC='Polygon',PEPE='Pepe|PEPE',LUNA='Terra',FTT='FTX Token',SUI='Sui',FIL='Filecoin',WIF='dogwifhat|Dogwifhat',KAS='Kaspa',HNT='Helium',CEL='Celsius Token',XVG='Verge',FTM='Fantom',BTT='BitTorrent',APT='Aptos',ICP='Internet Computer|Dfinity')
if __name__=='__main__':
    C.NM.update(MAJ);C.WORD.update(['LINK','SOL','DOT','ADA','SUI','LUNA','CEL','PEPE','WIF','DOGE'][:6]+['CEL'])
    x=pd.read_parquet('/tmp/e8/raw/grand_news/heads.parquet',columns=['t','title','price','prev','source'])
    import re
    base={re.sub(r'^(1000|1M)','',s[:-4]) for s in pd.read_parquet('/tmp/e8/raw/p226/income/h1.parquet',columns=['s']).s.unique() if s!='1INCHUSDT'}|set(MAJ)|{'1INCH','RAY','NEIRO'}
    base-={'BTC','RAYSOL','NEIROETH','LUNA2','KEEP'}
    out=[]
    for b in sorted(base):
        p=[r'\$'+re.escape(b)+r'\b',r'\('+re.escape(b)+r'\b']
        if b not in C.WORD and len(b)>=3:p.append(r'\b'+re.escape(b)+r'\b')
        if b in C.NM:p.append(r'\b(?:'+C.NM[b]+r')\b')
        k=x[x.title.str.contains('|'.join(p),regex=True,na=False)]
        if len(k)>=100: out.append(k.assign(s=b))
    y=pd.concat(out);y.drop(columns='title').to_parquet('/tmp/e8/raw/grand_news/coin_tags.parquet')
    S=sorted(y.s.unique());print(len(S),y.s.value_counts().to_dict())
    sess=requests.Session();ms=pd.period_range('2019-11','2025-02',freq='M')
    def g(a):
        s,m=a
        for _ in range(4):
            try:
                r=sess.get(f'https://data.binance.vision/data/spot/monthly/klines/{s}USDT/1h/{s}USDT-1h-{m}.zip',timeout=30)
                if r.status_code==404:return None
                if r.ok:
                    d=pd.read_csv(zipfile.ZipFile(io.BytesIO(r.content)).open(f'{s}USDT-1h-{m}.csv'),header=None,usecols=[0,1,4,7]);d.columns=['h','o','c','qv'];d=d[pd.to_numeric(d.h,errors='coerce').notna()].astype(float)
                    d['h']=np.where(d.h>1e14,d.h/1e6,d.h/1e3)//3600;d['s']=s;return d
            except Exception as e: err=e
        return 'FAIL %s %s'%a
    with ThreadPoolExecutor(24) as ex: R=list(ex.map(g,[(s,m) for s in S+['BTC'] for m in ms]))
    print('fails',[r for r in R if isinstance(r,str)][:5]);d=pd.concat([r for r in R if isinstance(r,pd.DataFrame)]);d['h']=d.h.astype(int)
    d=d.drop_duplicates(['s','h']);d.to_parquet('/tmp/e8/raw/grand_news/spot1h.parquet');print(len(d),d.s.nunique())
