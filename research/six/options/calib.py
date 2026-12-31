"""Real traded Bitcoin option prices -> volatility at the price and at +10%, 30 and 90 days, every third day."""
from lib import *; import glob
h=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv',index_col=0,parse_dates=True); S=h.close; S=S[~S.index.duplicated()]
I=pd.read_parquet(R+'inst.parquet').set_index('name'); L=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(R+'opt_*.parquet'))]); L['K']=I.K.reindex(L.name).values; L['typ']=I.cp.reindex(L.name).values
L['S']=S.reindex(pd.to_datetime(L.t,unit='ms')).values; L=L.dropna(); L['tau']=(L.exp-L.t-36e5)/(365*864e5); L=L[L.tau>.02]
C=L[L.typ=='C'].merge(L[L.typ=='P'],on=['d','T','K','t'],suffixes=('','_p')); C=C[(C.K/C.S-1).abs()<.08]; C['prem']=C.K/(1-(C.c-C.c_p))/C.S-1   # call-put in coin = 1-K/F
B=C.groupby(['d','T']).agg(prem=('prem','median'),tau=('tau','median')); B['basis']=B.prem/B.tau
fu=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',index_col=0,parse_dates=True).iloc[:,0].resample('D').sum(); fu=(fu.rolling(30).mean()*365).clip(0,.3)
def iv(r,F):
    x=r.c*F          # price in dollars, not discounted: coin price x forward
    lo=max(F-r.K,0) if r.typ=='C' else max(r.K-F,0)
    if x<=lo*1.0005+1e-9: return np.nan
    try: return brentq(lambda s:bs(F,r.K,s,r.tau,r.typ)-x,.02,5)
    except ValueError: return np.nan
O=[]
for (d,T),g in L.groupby(['d','T']):
    b=B.basis.get((d,T),np.nan); 
    if not(-.6<b<.8): b=np.nan
    b2=b if b==b else fu.get(pd.Timestamp(d),.05); b2=b2 if b2==b2 else .05
    g=g.assign(iv=[iv(r,r.S*(1+b2*r.tau)) for r in g.itertuples()]).dropna(); m=g.K/g.S-1; a=g[m.abs()<.06]; ac,ap=a[a.typ=='C'].iv,a[a.typ=='P'].iv
    at=np.nanmean([ac.median() if len(ac) else np.nan,ap.median() if len(ap) else np.nan]) if len(a) else np.nan; o=g[(g.typ=='C')&m.between(.06,.16)]; p=g[(g.typ=='P')&m.between(-.16,-.06)]
    O.append(dict(d=d,T=T,atm=at,c110=o.iv.median() if len(o) else np.nan,p90=p.iv.median() if len(p) else np.nan,basis=b,tau=g.tau.median() if len(g) else np.nan,n=len(g)))
O=pd.DataFrame(O); O['d']=pd.to_datetime(O.d); O=O.pivot(index='d',columns='T'); O.columns=[f'{a}{b}' for a,b in O.columns]; O.to_csv(HERE+'btc_iv.csv')
dv=pd.read_csv(R+'dvol.csv'); dv.index=pd.to_datetime(dv.t,unit='ms')+pd.Timedelta(days=1); dv=dv.c/100   # close of a day = value at the next opening
O['dvol']=dv.reindex(O.index); O['fund']=fu.reindex(O.index); O['rv']=ewv(base('btc').close,365).reindex(O.index)
for c in ('atm30','atm90','c11030','c11090','p9030'): O['r_'+c]=O[c]/O.dvol
print(O.groupby(O.index.year)[['atm30','c11030','p9030','atm90','c11090','dvol','rv','basis30','basis90','fund']].median().round(3)); print(O.groupby(O.index.year)[['atm30','c11030','atm90','c11090']].count())
print('ratio to DVOL',O.groupby(O.index.year)[[c for c in O if c.startswith('r_')]].median().round(3)); print('abs miss of .97xDVOL for atm30, points',(100*(O.atm30-O.dvol*O.r_atm30[:'2022'].median()).abs()).groupby(O.index.year).median())
