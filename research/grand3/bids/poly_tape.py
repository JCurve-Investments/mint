"""Polymarket tape in rule N's form. Date from the name only (question or slug), never the end date field or the settlement time."""
import pandas as pd,numpy as np,glob,re,hashlib
D='/home/user/w/data/r3/bids/poly/';RUN='/home/user/w/run/r3/bids/'
MO={m:i+1 for i,m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
ISO=re.compile(r'(20\d\d)-(\d\d)-(\d\d)');NAME=re.compile(r'\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*[ -](\d{1,2})(?:st|nd|rd|th)?(?!\d)(?!%)(?:[, -]+(20\d\d))?')
FIN=re.compile(r'\b(bitcoin|btc|ethereum|eth|solana|sol|xrp|ripple|doge|dogecoin|bnb|ltc|litecoin|hype|hyperliquid|cardano|ada|pepe|memecoin|altcoin|crypto|market cap|fdv|airdrop|token|s&p|sp500|spx|nasdaq|dow jones|gold|oil|crude|stock|shares|nvidia|tesla|tsla|apple|microsoft|largest company|treasury yield|usd|eur|depeg|usdt|usdc|tvl|nft|opensea|gwei)\b')
def day(q,s,cr):
    c=pd.Timestamp(cr).tz_localize(None) if cr is not None and str(cr) not in('nan','None','NaT') else None;best=None
    c=c if c is None else c.normalize()
    for a in ISO.finditer(s):
        try: best=pd.Timestamp(int(a[1]),int(a[2]),int(a[3]))
        except ValueError: pass
    if best is not None: return best
    for txt in(q.lower(),s.replace('-',' ')):
        for a in NAME.finditer(txt):
            y=int(a[3]) if a[3] else (c.year if c is not None else None)
            if y is None: continue
            try: d=pd.Timestamp(y,MO[a[1]],int(a[2]))
            except ValueError: continue
            if not a[3] and d<c-pd.Timedelta(days=3): d=d+pd.DateOffset(years=1)
            best=d if best is None else max(best,d)
        if best is not None: return best
    return None
if __name__=='__main__':
    m=pd.read_parquet(D+'markets.parquet').fillna({'question':'','slug':'','event_slug':''});m['nday']=[day(a,b,c) for a,b,c in zip(m.question,m.slug,m.created_at)]
    tx=(m.question+' '+m.slug.str.replace('-',' ')).str.lower();m['fin']=tx.map(lambda x:bool(FIN.search(x)))|(m.o0=='Up');m['yn']=(m.o0=='Yes')&(m.o1=='No');m['event']=np.where(m.event_slug!='',m.event_slug,m.slug)
    m['half']=m.event.map(lambda e:int(hashlib.sha256(e.encode()).hexdigest()[:8],16)%2)
    print(pd.crosstab([m.fin,m.yn],m.nday.notna()));m['use']=m.nday.notna()&~m.fin&(pd.to_datetime(m.nday)<'2025-07-01');m.to_parquet(D+'markets2.parquet')
    print(m[m.use].sample(20,random_state=3)[['question','slug','nday','created_at','settled']].to_string())
    ix=pd.concat([pd.Series(m.index,index=m.tok0),pd.Series(m.index+10**7,index=m.tok1)]);G=[]
    for f in sorted(glob.glob(D+'t_*.parquet')):
        t=pd.read_parquet(f,columns=['asset','ts','tx','buy','n','p','tk']);t['asset']=t.asset.astype('category');c=ix.reindex(t.asset.cat.categories).fillna(-1).values.astype('i8');a=c[t.asset.cat.codes.values];k=(a>=0);t=t[k];a=a[k];one=a>=10**7;g=a%10**7
        p=np.where(one,1-t.p.values.astype('f8'),t.p.values.astype('f8'))*100;y=t.buy.values^one
        G.append((g.astype('i4'),t.ts.values.astype('datetime64[s]').astype('i8').astype('f8'),p,t.n.values.astype('f8'),y,t.tx.values,t.tk.values))
    g,ts,p,n,y,tx,tk=[np.concatenate(x) for x in zip(*G)];o=np.argsort(g,kind='stable');np.savez(RUN+'poly_all.npz',g=g[o],ts=ts[o],p=p[o],n=n[o],y=y[o],tx=tx[o],tk=tk[o]);print('trades',len(g))
