"""Daily tables of all Binance dollar contracts and their coins, to 30 June 2025. No strategy result is computed here."""
import pandas as pd,numpy as np,json,re
W='/home/user/w/';D='/home/user/w/data/r2/intraday/';I=W+'data/raw/income/';OUT=W+'run/r3/reopened/'
END=pd.Timestamp('2025-07-01')
base=lambda s:re.sub(r'^(1000000|10000|1000|1M)(?=[A-Z])','',s[:-4])
x=pd.read_csv(D+'d1/all.csv',header=None,usecols=[0,1,2,3,4,5,8],names='s t o h l c v ct q n tb tq z'.split());x['d']=pd.to_datetime(x.t.astype('int64'),unit='ms');x=x[(x.d<END)&x.s.str.endswith('USDT')].drop_duplicates(['s','d'])
ix=pd.date_range('2019-12-01','2025-06-30');P={k:x.pivot(index='d',columns='s',values=k).reindex(ix) for k in('c','h','o')}
# frozen bars after a contract died (no trade) are not prices
q=x.pivot(index='d',columns='s',values='ct') if 0 else None
f=pd.read_parquet(I+'funding.parquet');f['d']=pd.to_datetime(f.t,unit='s').dt.floor('D');F1=f[f.d<END].drop_duplicates(['s','t']).groupby(['d','s']).f.sum().unstack().reindex(ix)
g=pd.read_parquet(D+'fund/funding.parquet');g['d']=pd.to_datetime(g.ms,unit='ms').dt.floor('D');g['h']=(g.ms//3600000);F2=g[g.d<END].drop_duplicates(['sym','h']).groupby(['d','sym']).rate.sum().unstack().reindex(ix)
cols=P['c'].columns;F1=F1.reindex(columns=cols);F2=F2.reindex(columns=cols);both=F1.notna()&F2.notna();print('funding, both sources: cells',int(both.values.sum()),'differ by over .0001%',int(((F1-F2).abs()>1e-6).values.sum()),'only first',int((F1.notna()&F2.isna()).values.sum()),'only second',int((F2.notna()&F1.isna()).values.sum()))
F=F1.fillna(F2)
s=pd.read_parquet(I+'coins.parquet');s['date']=pd.to_datetime(s.date);s=s[s.date<END];S=s.pivot(index='date',columns='s',values='c');SV=s.pivot(index='date',columns='s',values='qv')
m={c:(c if c in S and not c.startswith('1000') else base(c)+'USDT') for c in cols};m={c:v for c,v in m.items() if v in S.columns};print('contracts',len(cols),'with a coin pair',len(m))
U=json.load(open(D+'universe.json'));cost=pd.read_parquet(D+'cost.parquet')
pd.to_pickle(dict(P=P,F=F,S=S,SV=SV,map=m,U=U,cost=cost),OUT+'panel.pkl')
live=P['c'].notna()&F.isna();mem=pd.DataFrame(False,ix,cols)
for k,v in U.items():
    mem.loc[k:k,[a for a,*_ in v if a in cols]]=True if 0 else mem.loc[k:k,[a for a,*_ in v if a in cols]]|True
pd.to_pickle(mem,OUT+'mem.pkl')
z=(live&mem)['2022':];print('member days without funding since 2022',int(z.values.sum()),'of',int(mem['2022':].values.sum()),z.sum()[z.sum()>0].to_dict())
nm=mem&P['c'].isna();print('member days without price',int(nm.values.sum()),nm.sum()[nm.sum()>0].to_dict())
print('distinct members since 2022',int(mem['2022':].any().sum()),'of them no longer trading on 30 June 2025',int((mem['2022':].any()&P['c'].iloc[-1].isna()).sum()))
