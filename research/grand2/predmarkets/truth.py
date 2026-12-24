import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from lib import *
M=markets();M=M[M.close<'2024-07-01'].copy();print('strike field present',M.strike.notna().mean().round(3)); M['k']=M.ticker.str.rsplit('-',n=1).str[1].str[0]
e=M.groupby('event').k.agg(B=lambda s:(s=='B').sum(),T=lambda s:(s=='T').sum(),n='size');ex=e[(e.B>=3)&(e['T']<=2)&(e.B+e['T']==e.n)]
y=M[M.event.isin(ex.index)&(M.result=='yes')].groupby('event').size().reindex(ex.index,fill_value=0);print('exclusive events by number of YES',y.value_counts().to_dict())
v=pd.to_numeric(M.exp.astype(str).str.replace(r'[^0-9.\-]','',regex=True),errors='coerce');q=M[v.notna()&(M.k=='B')&M.lo.notna()&M.hi.notna()];vv=v[q.index];q=q.assign(lo=pd.to_numeric(q.lo).values,hi=pd.to_numeric(q.hi).values)
if len(q): a=((vv.values>=q.lo.values)&(vv.values<=q.hi.values))==(q.result=="yes").values;print('brackets with a final value',len(q),'agree',a.mean(),'series disagree',q[~a].series.value_counts().head(8).to_dict());print(q[~a][['ticker','lo','hi','exp','result']].head(12).to_string())
t=cached('design');x=t[(t.c<=2)&t.win];n=x.groupby('ticker',observed=True).agg(tr=('c','size'),n=('n','sum'),hrs=('hrs','median'),last=('hrs','min'),cat=('cat','first')).sort_values('tr',ascending=False);print(len(n),n.head(25).to_string())
lt=t.sort_values('ts').drop_duplicates('ticker',keep='last');lt=lt[lt.hrs<.2];lt['py']=np.where(lt.yes,lt.c,100-lt.c);lt['Y']=lt.win==lt.yes;print('last trade in final 12 minutes:',lt.groupby(pd.cut(lt.py,[0,2,5,10,50,90,95,98,100])).Y.agg(['size','mean']).round(3).to_string())
