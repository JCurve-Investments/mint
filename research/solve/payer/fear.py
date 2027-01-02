"""T3: weather fear in gas and grain"""
from payers import *; import xlrd
def rd(k):
    s=xlrd.open_workbook(f'/tmp/eia/RNGC{k}d.xls',logfile=open('/dev/null','w')).sheet_by_index(1); return pd.Series({xlrd.xldate_as_datetime(s.cell_value(i,0),0):s.cell_value(i,1) for i in range(3,s.nrows) if isinstance(s.cell_value(i,1),float)},dtype=float)
C=pd.concat([rd(k) for k in(1,2,3,4)],axis=1).dropna(how='all').sort_index(); C.columns=[1,2,3,4]; C=C.where(C>0); D=C.index; assert D.max()<pd.Timestamp('2025-07-01'); print('gas',D[0].date(),D[-1].date(),len(D))
last=set()
for m in pd.period_range(D[0],D[-1],freq='M'):
    d=D[(D>=m.start_time)&(D<=m.end_time)]
    if len(d)>=10: last.add(d[-3])
# each column's delivery month at each day: before/at last trading day front = next month, after it = month after
deliv=[]; 
for m in D.to_period('M').unique():
    d=D[D.to_period('M')==m]; l=[x for x in d if x in last]; l=l[0] if l else d[-1]
    deliv+=[m+1 if x<=l else m+2 for x in d]
F=pd.PeriodIndex(deliv)
K=np.full((len(D),4),np.nan)                                                            # return of contract that is column k at j-1, over j-1..j
for j in range(1,len(D)):
    sh=(F[j]-F[j-1]).n
    if (D[j]-D[j-1]).days>10: continue
    for k in range(4):
        q=k-sh
        if 0<=q<4: K[j,k]=C.iat[j,q]/C.iat[j-1,k]-1
K[np.abs(K)>.35]=np.nan
def gas(months,act):
    """short the contracts delivering in `months`, on days whose calendar month is in act"""
    r=np.zeros(len(D)); on=np.zeros(len(D)); roll=np.zeros(len(D))
    for j in range(1,len(D)):
        if D[j].month not in act: continue
        k=[k for k in range(4) if (F[j-1]+k).month in months and np.isfinite(K[j,k])]
        if k: r[j]=-K[j,k].mean(); on[j]=1
    return pd.Series(r,D),pd.Series(on,D)
def grain(act):
    o=[];
    for t in('ZC=F','ZS=F'):
        s=yah(t); r=-s.pct_change(); i=r.index; bad=np.isin(i.month,[7,8] if 6 in act else list(act))&(i.day>=13)&(i.day<=18); r[bad]=0; r[~np.isin(i.month,act)]=0; o.append(r.where(r.abs()<.2))
    R=pd.concat(o,axis=1).fillna(0); return R
def leg(r,on,vol,cost=.001,c_month=True):
    w=(.10/vol).clip(upper=1).shift(1).fillna(0); w=pd.Series(hyst(w.values),r.index)*on; ent=w.diff().abs().fillna(0); mr=(pd.Series(r.index.month,r.index).diff().ne(0)*w*2 if c_month else 0); return w*r-(ent+mr)*cost
def yr(x,a,b): y=x.groupby(x.index.year+(x.index.month>=8)*0-(x.index.month<=2)*1).sum(); return y.loc[a:b]
def rep(n,y): print(f'{n}: reward {y.mean()/y.std():.2f} (boot {np.std([ (lambda q:q.mean()/q.std())(y.values[i]) for i in np.random.default_rng(2).integers(0,len(y),(4000,len(y)))]):.2f}) points a year {100*y.mean():.1f}, swing {100*y.std():.1f}, years {len(y)}, worst {100*y.min():.1f} in {y.idxmin()}, up in {100*(y>0).mean():.0f}%')
volg=pd.Series(K[:,1],D).ewm(halflife=20).std()*252**.5
for cost in(.001,.002):
    r,on=gas((1,2,3),(9,10,11,12,1,2)); G=yr(leg(r,on,volg,cost),1994,2023); r2,on2=gas((6,7,8,9,10),(3,4,5,6,7,8)); g2=leg(r2,on2,volg,cost); G2=g2.groupby(g2.index.year).sum().loc[1994:2023]
    def gr(act):
        R=grain(act); out=0
        for c in R: 
            x=yah(['ZC=F','ZS=F'][list(R).index(c)]).pct_change(); x=x.where(x.abs()<.2); out=out+.5*leg(R[c],pd.Series(np.isin(R.index.month,act)*1.,R.index),x.reindex(R.index).fillna(0).ewm(halflife=20).std()*252**.5,cost)
        return out.groupby(out.index.year).sum().loc[2000:2024]
    Q=gr((6,7,8)); Q2=gr((10,11,1,2)); print('== cost',cost); rep('gas winter, short',G); rep('gas out of season',G2); rep('grain summer, short',Q); rep('grain out of season (Oct Nov Jan Feb, contract jumps inside)',Q2)
    M=(.5*G+.5*Q).dropna(); rep('MAIN equal basket 2000-2023',M)
    if cost==.001: print('gas by year',(100*G).round(1).to_dict()); print('grain by year',(100*Q).round(1).to_dict()); pd.DataFrame(dict(gas=G,grain=Q)).to_csv('fear_years.csv'); print('link gas-grain',round(G.corr(Q),2))
