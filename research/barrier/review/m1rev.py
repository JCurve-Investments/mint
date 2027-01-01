"""Own rebuild of the M1 stress desk. Money: a quarter for each trust. Excess over T-bills = trust return - hedge return."""
import numpy as np,pandas as pd
Y=pd.read_parquet('/tmp/payers/yh.parquet'); A=Y.pivot_table(index=Y.index,columns='s',values='a'); C=Y.pivot_table(index=Y.index,columns='s',values='c'); CO=dict(PHYS=.0005,CEF=.0008,PSLV=.001,SPPP=.003)
ix=A.GLD.dropna().index; A=A.reindex(ix); C=C.reindex(ix); R=A.pct_change(fill_method=None); RC=C.pct_change(fill_method=None)
au=C.GLD*1190/C.GLD['2015-06-01']; ag=C.SLV*16.7/C.SLV['2015-06-01']
def leg(s,src):
    g={'etf':RC.GLD,'fut':RC['GC=F'],'etf+fee':RC.GLD+.004/252}[src]; k={'etf':RC.SLV,'fut':RC['SI=F'],'etf+fee':RC.SLV+.005/252}[src]
    if s=='PHYS': return g
    if s=='PSLV': return k
    if s=='CEF': w=(au/(au+45.4*ag)).shift(1); return w*g+(1-w)*k
    lp,lq,ls=[np.log1p(RC[c]) for c in('PPLT','PALL','SPPP')]; y=ls-lq; x=lp-lq; b=((x*y).rolling(250).mean()/(x*x).rolling(250).mean()).clip(0,1).shift(1); return (b*RC.PPLT+(1-b)*RC.PALL)+(.006/252 if src=='etf+fee' else 0)
def pos(g):
    m=g.rolling(250,min_periods=200).median().shift(1); s=g.rolling(250,min_periods=200).std().shift(1); h=[];o=0
    for a,b,c in zip(g,m,s):
        if b!=b or a!=a: h.append(0 if b!=b else o); continue
        if o and a>=b: o=0
        elif not o and a<b-max(2*c,.01): o=1
        h.append(o)
    return pd.Series(h,g.index,dtype=float)
def q(x,a=None,b=None):
    x=x[a:b]; z=x.groupby(x.index.to_period('Q')).sum(); return '%+.2f (%.2f)'%(400*z.mean(),400*z.std()/len(z)**.5)
SG={}
for s in CO:
    e=leg(s,'etf'); j=(C[s].notna()&e.notna()); SG[s]=pos((np.log(C[s][j])-np.log1p(e[j]).cumsum()))
def desk(src,lag=1,k=1,drop=None):
    O={};T=[]
    for s in CO:
        if s==drop: continue
        h=SG[s].shift(lag+1).fillna(0); d=(R[s]-leg(s,src)).reindex(h.index).fillna(0); c=h.diff().abs().fillna(0)*CO[s]*k; x=h*d-c; O[s]=x; i=(h.diff()>0).cumsum()[h>0]
        for n,z in (h*d)[h>0].groupby(i): T.append((s,z.index[0].date(),len(z),100*(z.sum()-2*CO[s]*k)))
    return pd.DataFrame(O).reindex(ix).fillna(0).loc['2010-02-26':],pd.DataFrame(T,columns='s start days pct'.split())
for src in('etf','etf+fee','fut'):
    for lag in(1,0):
        O,T=desk(src,lag); m=O.mean(axis=1); D=desk(src,lag,2)[0].mean(axis=1); n=len(T); y=T.groupby(pd.to_datetime(T.start).dt.to_period('Q')).pct.sum()
        print(src,'lag',lag,'all',q(m),'2018+',q(m,'2018'),'no 2020',q(m['2018':][m['2018':].index.year!=2020]),'to 2017',q(m,None,'2017'),'2018+ double',q(D,'2018'),'trades',n,'mean %.2f%% t over trades %.1f, over quarters with an entry %.1f'%(T.pct.mean(),T.pct.mean()/T.pct.std()*n**.5,y.mean()/y.std()*len(y)**.5))
O,T=desk('etf'); print(T.groupby('s').pct.agg(['size','sum','mean']).round(2)); print(T.sort_values('pct',ascending=False).head(10).to_string()); print('2018+',T[pd.to_datetime(T.start)>='2018'].sort_values('pct',ascending=False).to_string())
m=O.mean(axis=1)['2018':]; z=100*m.groupby(m.index.to_period('Q')).sum().sort_values(ascending=False); print('best quarters 2018 on',z.head(4).round(2).to_dict(),'sum',z.sum().round(2)); best=T[pd.to_datetime(T.start)>='2018'].pct.nlargest(3).sum()/4/7.5; print('three best trades give a year',best)
for s in CO: print('without',s,q(desk('etf',1,1,s)[0].mean(axis=1),'2018'))
