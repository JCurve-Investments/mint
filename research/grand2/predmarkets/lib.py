import glob,os,json,numpy as np,pandas as pd
D='/home/user/w/data/r2/predmarkets/'
BANDS=[0,5,10,20,35,50,65,80,90,95,100]
BN=['1-5','6-10','11-20','21-35','36-50','51-65','66-80','81-90','91-95','96-99']
def markets():
    m=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D+'markets/*.parquet'))]).drop_duplicates('ticker').reset_index(drop=True)
    for c in('open','close'): m[c]=pd.to_datetime(m[c],format='ISO8601',utc=True)
    m=m[(m.close<'2025-07-01')&m.result.isin(['yes','no'])].copy()
    S=json.load(open(D+'series.json')); s=m.ticker.str.split('-').str[0]; m['series']=s.str.replace('^KX','',regex=True)
    cat={}
    for k in s.unique(): cat[k]=next((S[x][0] for x in(k,'KX'+k,k[2:] if k.startswith('KX') else k) if x in S),None) or 'Unknown'
    m['cat']=s.map(cat); m.loc[m.series.str.match('NASDAQ100|INX'),'cat']='Financials'
    m.loc[m.series.str.match('BTC|ETH|SOL|XRP|DOGE'),'cat']='Crypto'; m.loc[m.series.str.match('COVV'),'cat']='Health'; return m
def trades(a,b,M):
    """trades in weeks a..b joined with contracts M; block trades out; c = cents paid by the taker; win = taker won"""
    out=[]
    Mi=M.set_index('ticker')
    for f in sorted(glob.glob(D+'trades/*.parquet')):
        w=os.path.basename(f)[:10]
        if not(a<=w<=b): continue
        t=pd.read_parquet(f); cats=t.ticker.cat.categories; pos=Mi.index.get_indexer(cats)[t.ticker.cat.codes.values]   # row of the contract
        k=(~t.block&(t.n>0)&(t.p>0)&(t.p<100)).values&(pos>=0); t=t[k]; pos=pos[k]
        yes=(t.side=='yes').values
        out.append(pd.DataFrame(dict(m=pos.astype('i4'),ts=t.ts.dt.tz_localize(None).values.astype('datetime64[us]'),n=t.n.values.astype('f4'),yes=yes,c=np.where(yes,t.p.values,100-t.p.values).astype('f4'))))
    t=pd.concat(out,ignore_index=True); pos=t.pop('m').values; t['ts']=t.ts.dt.tz_localize('UTC'); t['win']=(Mi.result=='yes').values[pos]==t.yes.values
    for c,v in dict(ticker=Mi.index,event=Mi.event,cat=Mi['cat'],series=Mi.series).items():
        cc=pd.Categorical(np.asarray(v,dtype=object)); t[c]=pd.Categorical.from_codes(cc.codes[pos],cc.categories)
    t['close']=Mi.close.dt.tz_convert('UTC').dt.as_unit('us').iloc[pos].values if False else pd.DatetimeIndex(Mi.close.dt.as_unit('us'))[pos]
    t['hrs']=((t.close-t.ts).dt.total_seconds()/3600).astype('f4'); t=t[t.hrs>0]
    t['day']=t.close.dt.floor('D'); return t
def cached(which):
    f=D+f'joined_{which}.parquet'
    if not os.path.exists(f):
        M=markets(); D0=pd.Timestamp('2024-07-01',tz='UTC')
        t=trades('2021-01-01','2024-06-30',M[M.close<D0]) if which=='design' else trades('2024-06-24','2025-06-30',M[M.close>=D0])
        if which=='late':   # Financials: only the fixed 10% hash share of events, whatever else was fetched
            from meta import share
            ev=t.event.cat.categories; ok=np.array([share(e+'-x')<.10 for e in ev]); t=t[(t['cat']!='Financials').values|ok[t.event.cat.codes.values]]; t=t[(t['cat']!='Crypto').values|t.series.astype(str).str.startswith('BTC').values]   # coins: Bitcoin only (the rest was not fetched whole)
        t.to_parquet(f)
    return pd.read_parquet(f)
MK0=pd.Timestamp('2025-04-01',tz='UTC')
def tfee(c,mult=1.): p=c/100; return 7*p*(1-p)*mult        # cents a contract
def mfee(c,ts=None,always=False):
    p=np.asarray(c)/100; f=1.75*p*(1-p)
    return f if always else np.where(np.asarray(pd.Series(ts)>=MK0),f,0.)
def cl(x,w,g):
    """weighted mean and cluster error"""
    x=np.asarray(x,float);w=np.asarray(w,float);g=(g.cat.codes.values if hasattr(g,"cat") and str(getattr(g,"dtype",""))=="category" else pd.factorize(g)[0]); g=np.unique(g,return_inverse=True)[1];W=w.sum()
    if W<=0 or len(x)<3: return np.nan,np.nan,0
    m=(x*w).sum()/W; G=np.bincount(g,w*(x-m)); k=len(G); return m,np.sqrt((G**2).sum()*k/max(k-1,1))/W,k
