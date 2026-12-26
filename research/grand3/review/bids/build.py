"""Own tape of Polymarket taker fills (one row a maker order hit), from the reduced day files, with order (tx) kept. Own date parser and word list."""
import pandas as pd,numpy as np,glob,re,hashlib
D='/home/user/w/data/r3/bids/poly/';RUN='/home/user/w/run/r3/rev_bids/'
M='january february march april may june july august september october november december'.split()
m=pd.read_parquet(D+'markets.parquet')
W=set('bitcoin btc ethereum eth solana sol xrp ripple doge dogecoin bnb ltc litecoin hype hyperliquid cardano ada pepe memecoin crypto fdv airdrop token sp500 spx nasdaq gold oil crude stock stocks shares nvidia tesla tsla nvda apple aapl microsoft msft google googl amazon amzn meta usd eur usdt usdc tvl nft opensea gwei dow silver yield'.split())
def isday(q,s,c):
    c=pd.Timestamp(c).tz_localize(None).normalize() if str(c) not in('nan','None','NaT') else None
    a=re.findall(r'(20\d\d)-(\d\d)-(\d\d)',s)
    if a:
        try: return pd.Timestamp(*map(int,a[-1]))
        except ValueError: pass
    for x in(q.lower(),s.replace('-',' ')):
        w=re.findall(r"[a-z]+|\d+",x);best=None
        for i in range(len(w)-1):
            k=[j for j,n in enumerate(M) if len(w[i])>=3 and (w[i]==n or w[i]==n[:3] or w[i]=='sept' and j==8)]
            if k and w[i+1].isdigit() and 1<=int(w[i+1])<=31:
                y=next((int(z) for z in w[i+2:i+4] if re.fullmatch(r'20\d\d',z)),None)
                if y is None and c is None: continue
                try: d=pd.Timestamp(y or c.year,k[0]+1,int(w[i+1]))
                except ValueError: continue
                if y is None and d<c-pd.Timedelta(days=3): d+=pd.DateOffset(years=1)
                best=d if best is None else max(best,d)
        if best is not None: return best
    return None
q,s=m.question.fillna(''),m.slug.fillna('')
m['nday']=pd.to_datetime([isday(a,b,c) for a,b,c in zip(q,s,m.created_at)])
m['fin']=np.array([bool(W&set(re.findall('[a-z0-9]+',(a+' '+b).lower()))) for a,b in zip(q,s)])|(m.o0=='Up')|q.str.contains('S&P|market cap',case=False)
m['yn']=(m.o0=='Yes')&(m.o1=='No');m['event']=np.where(m.event_slug.fillna('')!='',m.event_slug,m.slug);m['half']=[int(hashlib.sha256(e.encode()).hexdigest()[:8],16)%2 for e in m.event]
m['use']=m.nday.notna()&~m.fin&m.yn&(m.nday<'2025-07-01');m.to_parquet(RUN+'m.parquet');print(m.use.sum(),m[m.use].event.nunique())
o=pd.read_parquet(D+'markets2.parquet');print('agree with theirs',pd.crosstab(m.use,o.use&o.yn));u=m[m.use]
ix=pd.concat([pd.Series(u.index,index=u.tok0),pd.Series(-u.index-1,index=u.tok1)]);G=[]
for f in sorted(glob.glob(D+'t_*.parquet')):
    t=pd.read_parquet(f,columns=['asset','ts','blk','log','tx','buy','n','p','tk','mk','fee']);c=t.asset.astype('category').cat;a=ix.reindex(c.categories).fillna(10**9).values.astype('i8')[c.codes.values];k=a<10**9;t=t[k];a=a[k]
    no=a<0;t['g']=np.where(no,-a-1,a).astype('i4');t['yes']=np.round(100*np.where(no,1-t.p.astype('f8'),t.p.astype('f8')),4);t['up']=t.buy.values!=no;G.append(t[['g','ts','blk','log','tx','yes','n','up','tk','mk','fee']])
t=pd.concat(G).sort_values(['g','blk','log'],kind='stable').reset_index(drop=True);t.to_parquet(RUN+'tape.parquet');print(len(t),t.g.nunique(),t.ts.max(),'fee>0',(t.fee>0).mean(),'dups',t.duplicated(['tx','log']).sum())
