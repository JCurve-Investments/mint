import sys;sys.path.insert(0,'/home/user/mint/research/solve/who2')
from p1 import *
L=pd.read_csv('/home/user/mint/research/solve/who/small_deliveries_daily.csv',index_col=0,parse_dates=True).iloc[:,0]
F=pd.read_csv('/home/user/mint/research/solve/who/flows_daily.csv',index_col=0,parse_dates=True)
for a,c in[('2012','2018'),('2019','2025-06-30')]:
    q=pd.concat([small,F.D_small,clue(small,0),L],axis=1).loc[a:c].dropna(); print(a,'build 1 v 2: coins a day',round(q.iloc[:,0].corr(q.iloc[:,1],'spearman'),3),'ratio',round(q.iloc[:,0].sum()/q.iloc[:,1].sum(),2),'clue',[round(q.iloc[:,2].corr(q.iloc[:,3].shift(k),'spearman'),3) for k in(-1,0,1)])
def o(n,t): print(f'{n:58s}{s(t)}')
print('by year',{yr:round(link(x,y,W,str(yr),str(yr) if yr<2025 else '2025-06-30',nshift=50)[0],2) for yr in range(2012,2026)})
l=np.log(p);r=l.diff();P=W.copy()
for n in(1,2,3,10,20,45,60,200): P[f'm{n}']=l-l.shift(n)
for c in list(P.columns): 
    if c[0]=='m' : P['q'+c]=(P[c]-P[c].median()).abs()
P['s20']=r.rolling(20).std();P['a50']=(p>p.rolling(50).mean())*1.;P['a200']=(p>p.rolling(200).mean())*1.
A=pd.DataFrame(index=p.index); 
for n,v in dict(addr=b.AdrActCnt,tx=b.TxCnt,big=R[53],ntx=R[55]).items(): A[n]=clue(v)
E=pd.DataFrame({'all':clue(R[list(range(12))].sum(axis=1)),'W':clue(R[list(range(24,36))].sum(axis=1)),'W_small':clue(R[[24,25,26]].sum(axis=1)),'mid':clue(R[[3,4,5]].sum(axis=1))})
ob=lambda f:pd.read_csv(f'/tmp/binfo/obm/{f}.csv',index_col=0,parse_dates=True)['value'].astype(float).loc[:'2025-06-30']
old=ob('spent_value_ge365d_btc');yng=ob('spent_value_lt155d_btc');sup=ob('supply_btc')
def W5(v,lag=1):
    q=np.log(v.rolling(7).sum()/sup);return ((q-q.rolling(365,min_periods=300).mean())/q.rolling(365,min_periods=300).std()).clip(-3,3).shift(lag)
T=pd.DataFrame({'old':W5(old),'young':W5(yng)}).reindex(p.index)
G=pd.DataFrame({'fee':clue(b.FeeTotNtv),'feeshare':(b.FeeTotNtv/(b.FeeTotNtv+b.IssTotNtv)).rolling(7).mean().shift(1)},index=p.index)
for i in range(6): G[f'd{i}']=(p.index.dayofweek==i)*1.
for i in range(1,12): G[f'n{i}']=(p.index.month==i)*1.
G['me']=(p.index.day>25)*1.;G['ms']=(p.index.day<4)*1.
YR=pd.DataFrame({f'y{i}':(p.index.year==i)*1. for i in range(2013,2026)},index=p.index)
if __name__=='__main__':
  for a,c in[('2012','2025-06-30'),('2012','2018'),('2019','2025-06-30')]:
    print('==',a,c); J=lambda *q:pd.concat(q,axis=1); k=lambda C:link(x,y,C,a,c)
    o('frozen controls',k(W)); o('a. all price shapes',k(P)); o('b. + addresses, payments, all big coins',k(J(W,A))); o('b2. + all lots delivered, withdrawn',k(J(W,E[['all','W']]))); o('b3. + everything at exchanges (4)',k(J(W,E)))
    o('c. + old and young coins spent',k(J(W,T))); o('c1. + young only',k(J(W,T[['young']]))); o('d. + fees, weekday, month, month-end',k(J(W,G))); o('d2. + years',k(J(W,YR)))
    o('all: price, activity, old, fees, calendar',k(J(P,A,T,G))); o('all of it and exchange lots',k(J(P,A,E,T,G)))
  # facts: overlap of clue with others
  d=pd.concat([x.rename('x'),W,A,E,T,G[['fee']]],axis=1).loc['2012':].dropna(); print('rank link of the FACT with others\n',d.corr('spearman')['x'].round(2).to_dict())
  for a,c in[('2012','2018'),('2019','2025-06-30')]: print('overlap with old coins',a,round(d.loc[a:c][['x','old']].corr('spearman').iloc[0,1],2),' young',round(d.loc[a:c][['x','young']].corr('spearman').iloc[0,1],2))
  for n,C in[('price shapes',P),('activity',A),('old+young',T),('fees, calendar',G),('all',pd.concat([P,A,T,G],axis=1))]:
    q=pd.concat([x.rename('x'),C],axis=1).loc['2012':].dropna(); X=np.c_[np.ones(len(q)),rk(q.iloc[:,1:].values)];v=rk(q[['x']].values)[:,0]; print('share of the clue explained by',n,round(1-res(v,X).var(),2))
  # most similar forms: other horizons and lags, shown
  print('shown, by lag of the clue', {k:round(link(clue(small,k),y,W,nshift=50)[0],3) for k in(0,1,2,3,7,14,28,56,90)})
