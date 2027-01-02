"""The US funds of 1986-2002 and the yield series of the same years disagree. Which one is at fault?"""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); import exam2,names
import numpy as np,pandas as pd
y=pd.read_csv('/tmp/third_raw/f_DGS10.csv',index_col=0,parse_dates=True,na_values='.').iloc[:,0].dropna()/100; D=(1-(1+y/2)**-20)/y; yr=(-D.shift()*y.diff())
S=exam2.S
def ev(r,off=0):
    v=r.rolling(60,min_periods=40).std().shift(3); m=r.index.year*12+r.index.month; l=np.flatnonzero(np.diff(m)!=0); return pd.Series({r.index[i].to_period('M'):r.values[i+off-2:i+off+1].sum()/v.values[i-2] for i in l if i>70 and i+off<len(r)})
def fund(s,D_='/tmp/solve_eng/SEALED_bonds/'):
    p=pd.read_csv(D_+s+'.csv',index_col=0,parse_dates=True); return p[~p.index.duplicated()]
for s in('VUSTX','VFITX','PRULX','FGOVX','WHOSX','VFISX'):
    p=fund(s); r=p.close.pct_change()['1986':'2002-07']; r=r[r.abs()<.12]
    print(s,len(r),'link with yields, fund day -1,0,+1,+2:',[round(r.shift(-k).corr(yr.reindex(r.index)),2) for k in(-1,0,1,2)],'zero days %.2f'%(r==0).mean(),'by years',{a:round(r[a:b].corr(yr.reindex(r[a:b].index)),2) for a,b in(('1986','1990'),('1991','1995'),('1996','2002-07'))})
    pay=(p.adj/p.adj.shift()-p.close/p.close.shift()); pay=pay[:'2002-07']; k=pay[pay.abs()>2e-4]; print('   payouts seen',len(k),'negative',(k<0).sum(),'yearly %.3f'%(k.sum()/max(1,(len(pay)/252))),' sessions from month end',pd.Series(k.index).apply(lambda d:int((p.index[(p.index.to_period('M')==d.to_period('M'))]>d).sum())).value_counts().head(3).to_dict())
    print('   last-3 reward, price only:',{o:round(S(ev(r,o)),2) for o in(-2,-1,0,1,2)},'| same days yields', {o:round(S(ev(yr.reindex(r.index).fillna(0),o)),2) for o in(-1,0,1)})
    a=r.groupby(pd.Series(r.index,r.index).groupby(r.index.to_period('M')).transform(lambda q:np.arange(len(q),0,-1)).values).mean()*1e4; b=yr.reindex(r.index).fillna(0); b=b.groupby(pd.Series(b.index,b.index).groupby(b.index.to_period('M')).transform(lambda q:np.arange(len(q),0,-1)).values).mean()*1e4
    print('   mean bp by sessions left in month, fund',a.head(6).round(1).to_dict(),' yields',b.head(6).round(1).to_dict())
