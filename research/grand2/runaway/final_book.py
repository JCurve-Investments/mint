"""Book on all covered days (seen blocks and the 12 weeks), guard included, and daily.csv."""
from look import *
from book import rulefills,prep,closes,waiting,simulate,table_book,COIN
from sib import sibs
X=[Data('design'),Data('late'),Data('look')]
s=rulefills(X[:2]); s=closes(prep(s).assign(i=s.i.values,h=s.h.values,src=np.where(s.per=='A',0,1)),X[:2]); 
names=[x.C.ticker.values for x in X]; ok=np.array([names[0][min(int(i),len(names[0])-1)]==t for i,t in zip(s.i,s.ticker.astype(str))]); s['src']=np.where(ok&(s.t<pd.Timestamp('2024-07-01').value//1000),0,1)
q=fills(X[2],40); q=q[q.Y==0]; q['rule']=np.where(q.dated,'N','U'); q=closes(prep(q).assign(i=q.i.values,h=q.h.values,src=2),X[2:])
F=pd.concat([s,q],ignore_index=True); F['mv']=0.
for k in(0,1,2): z=F[F.src==k]; F.loc[z.index,'mv']=sibs(z,X[k],0)[:,1]
W=waiting(X[:2]); W2=waiting(X[2:]); wk=lambda s:s[inweeks(pd.Series(s.index.astype('int64'))).values]
W={r:pd.concat([W[r][~inweeks(pd.Series(W[r].index.astype('int64'))).values],wk(W2[r])]).sort_index() for r in('N','U')}
P={'to June 2024':('2021-07-01','2024-06-30',2.97),'July-Dec 2024':('2024-07-01','2024-12-31',184/365),'Jan-June 2025, seen weeks':('2025-01-01','2025-06-30',97/365),'12 new weeks':('2025-01-20','2025-06-29',84/365),'Jan-June 2025, all':('2025-01-01','2025-06-30',181/365),'year to June 2025':('2024-07-01','2025-06-30',1.)}
R=[];out={}; new=inweeks(F.t.astype('int64')).values; per=np.where(F.t<pd.Timestamp('2024-07-01').value//1000,'A','B')
for p,v in P.items():
    G=F[~new] if 'seen' in p else F[new] if 'new' in p else F
    for g in(0,1):
        k=table_book_one=None; Z=G[G.mv==0] if g else G
        for A0,cap in((10000,100),(50000,200),(250000,300)):
            for nm,kw in {'N':{},'N half edge':dict(half=True),'N 50+ void':dict(cancel=True),'N one cent worse':dict(stress=True),'N+U':dict(rules=('N','U'))}.items():
                lo=pd.Timestamp(v[0]).value//1000; hi=(pd.Timestamp(v[1])+pd.Timedelta('1D')).value//1000; z=Z[(Z.t>=lo)&(Z.t<hi)]; kw=dict(dict(rules=('N',)),**kw); s1,i=simulate(z,W,A0,cap,**kw); e=A0+s1.cumsum(); m=s1.groupby(s1.index.to_period('M')).sum()
                R.append(dict(period=p,guard=g,account=A0,cap=cap,book=nm,usd_year=s1.sum()/v[2],pct_year=100*s1.sum()/v[2]/A0,worst_fall=(e/np.maximum.accumulate(np.r_[A0,e.values])[1:]-1).min()*100,months=len(m),bad_months=int((m<0).sum()),worst_month=m.min(),worst_day=s1.min(),less_best5=s1.sort_values().iloc[:-5].sum()/v[2],**i)); out[(p,g,A0,nm)]=s1
R=pd.DataFrame(R); R.to_csv(H+'/out/book.csv',index=False,float_format='%.2f'); pd.set_option('display.width',280,'display.max_rows',500); print(R[(R.guard==0)|(R.book=='N')].round(1).to_string(index=False)); pd.to_pickle(out,S+'final_out.pkl')
# daily file: fixed $10,000 (no growth), rule N, at the frozen cap
N=F[F.rule=='N']; lo=pd.to_datetime(N.t,unit='us').min().normalize(); days=pd.date_range('2021-07-12','2025-06-30'); d=[]
for lab,a,b in(('A','2021-07-01','2024-06-30'),('B','2024-07-01','2025-06-30')):
    z=N[(N.t>=pd.Timestamp(a).value//1000)&(N.t<(pd.Timestamp(b)+pd.Timedelta('1D')).value//1000)]; s1,_=simulate(z,W,10000,100,rules=('N',),fixed=True); d.append(s1)
d=pd.concat(d).groupby(level=0).sum().reindex(days,fill_value=0.); wkd=days-pd.to_timedelta(days.weekday,unit='D')
fl=np.where(days<'2024-07-01','seen_to_June_2024',np.where(days<'2025-01-20','seen_July_2024_to_19_Jan_2025',np.where(wkd.isin(WK),'look_12_weeks','seen_other_weeks_2025')))
pd.DataFrame(dict(date=days.strftime('%Y-%m-%d'),usd_per_10000=d.values.round(2),block=fl)).to_csv(H+'/out/daily.csv',index=False)
m=d.groupby(d.index.to_period('M')).sum(); m.round(0).to_csv(H+'/out/monthly.csv',header=['usd_per_10000']); print(m.tail(24).round(0).to_string())
