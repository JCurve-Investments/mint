import pickle,sys; from m1x import *; import m2
from scipy.stats import norm
B=pd.read_csv(R2+'base_btc.csv',index_col=0,parse_dates=True); G=pd.read_csv(R2+'base_gold.csv',index_col=0,parse_dates=True)
P=switch('PSLV',R['PSLV'],250,.5,.001); S=switch('SPPP',R['SPPP'],250,.5,.003); m=pd.concat([P.gross-P.turn*.001,S.gross-S.turn*.003],axis=1).loc['2013':].mean(axis=1); print('M1c both metals pooled 2013 on %+.2f (%.2f)'%st(m),'double %+.2f'%st(pd.concat([P.gross-P.turn*.002,S.gross-S.turn*.006],axis=1).loc['2013':].mean(axis=1))[0])
# opening prices of the next morning, and the November 2019 print
O=Y.pivot_table(index=Y.index,columns='s',values='o'); g=gap('PHYS',R['PHYS']); h=rule(g,250,.5,.0005); rel=(O.PHYS/O.GLD).reindex(g.index); dr=np.log(rel).diff().shift(-1); pos=h.shift(1).fillna(0); x=(pos*dr-pos.diff().abs().fillna(0)*.0005)['2018':].dropna(); print('PHYS switch traded at next OPEN 2018 on %+.2f (%.2f)'%st(x),(100*x.groupby(x.index.year).sum()).round(1).to_dict())
g2=g.copy(); g2['2019-11-13']=np.nan; print('gap around the print',(100*g['2019-11-08':'2019-11-19']).round(2).tolist(),'PHYS',A.PHYS['2019-11-11':'2019-11-15'].round(2).tolist(),'GLD',A.GLD['2019-11-11':'2019-11-15'].round(2).tolist())
# control: same number and length of stays, shifted in time
rng=np.random.default_rng(1); 
for s,c in(('PHYS',.0005),('CEF',.0008),('PSLV',.001),('SPPP',.003)):
    x=switch(s,R[s],250,.5,c,1,'2018-01-01'); d=gap(s,R[s]).diff().reindex(x.index).fillna(0).values; q=x.h.values; real=(q*d).sum(); z=[(np.roll(q,k)*d).sum() for k in range(40,len(q)-40,7)]; print('control',s,'true timing %.1f%% shifted %.1f (%.1f), share of shifts as good %.3f'%(100*real,100*np.mean(z),100*np.std(z),np.mean(np.array(z)>=real)))
# links and worth for MINT
U,C,_=pickle.load(open('/tmp/payers/m2.pkl','rb')); cal=B.index[(B.index>='2018-01-01')&(B.index<'2025-06-30')]; mint=.5*B.e1.reindex(cal)+.5*G.e1.reindex(cal).fillna(0); 
m2b=pd.concat([m2.run(U[c],7,.08).net for c in U],axis=1).mean(axis=1)
m1a=pd.read_csv('m1a_daily.csv',index_col=0,parse_dates=True).gain; m1a.index=m1a.index; stress=pd.read_csv('m1s_daily.csv',index_col=0,parse_dates=True).ret
def worth(nm,a,w,start,lagday):
    a=a.copy(); a.index=a.index-pd.Timedelta(days=lagday); i=cal[cal>=start]; a=a.reindex(i).fillna(0)*w; b=mint.reindex(i); n=b+a; k=b.std()/n.std(); tbm=.5*B.tb.reindex(i)+.5*G.tb.reindex(i).ffill(); dif=k*(n-tbm)-(b-tbm); qn=dif.groupby(i.to_period('Q')).sum(); e=400*qn.std()/len(qn)**.5; bad=b<b.quantile(.1); q=b.groupby(i.to_period('Q')).transform('sum')<0; W=b.rolling(5).sum()
    print(f'{nm} since {start}: adds {36500*a.mean():+.2f}, at equal swing {36500*dif.mean():+.2f} ({e:.2f}); link by day {np.corrcoef(a,b)[0,1]:+.2f}, by month {np.corrcoef(a.groupby(i.to_period("M")).sum(),b.groupby(i.to_period("M")).sum())[0,1]:+.2f}; on MINT worst tenth of days {36500*a[bad].mean():+.2f} pace, in losing quarters {36500*a[q].mean():+.2f} pace')
worth('M1a PHYS for E1 gold',m1a,.5,'2018-01-01',1); worth('M1 stress desk, 10% of account',stress,.1,'2018-01-01',1); worth('M2b, dated contracts on 20% of account (10% as margin)',m2b,.2,'2023-01-01',0)
m2b.rename('ret').to_csv('m2b_daily.csv')
p={'M1a':.30/.39,'M1b':.06/.65,'M1c':st(m)[0]/st(m)[1],'M1d':4.13/14.5,'M2a':-2.23/3.17,'M2b':1.99/1.24,'M3':.47/.40,'M4':-.28/.20,'M5':-.16/.03}; p={k:1-norm.cdf(v) for k,v in p.items()}; o=sorted(p,key=p.get); c=0
for i,k in enumerate(o): c=max(c,min(1,p[k]*(9-i))); print(k,'p %.3f Holm %.2f'%(p[k],c))
