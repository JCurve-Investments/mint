from final import *
x=pd.read_csv(OUT+'daily.csv',parse_dates=['date'],index_col='date').net;M=pd.read_csv('/home/user/w/run/review2/first.csv',index_col=0,parse_dates=True).mint
g=get();b=[]
px=pd.concat([pd.read_parquet('/home/user/w/data/r2/intraday/panel/%s.parquet'%m,columns=['ts','sym','close'],filters=[('sym','==','BTCUSDT')]) for m in sorted(U) if m<='2025-06']);bt=px.set_index(pd.to_datetime(px.ts)).close.resample('D').last().pct_change()
O={}
for n,a in(('all','2020-01-01'),('2020-23','2020-01-01'),('final','2024-01-01')):
    e='2023-12-31' if n=='2020-23' else '2025-06-30';i=pd.date_range(a,e);m=M.reindex(i).fillna(0);y=x.reindex(i).fillna(0);B=bt.reindex(i)
    f=lambda s:dict(ret=100*((1+s).prod()**(365.25/len(s))-1),sharpe=s.mean()/s.std()*365.25**.5,dd=100*(1-(1+s).cumprod()/(1+s).cumprod().cummax()).max())
    cr=B<=-.08;wk=m.nsmallest(20).index
    O[n]=dict(corr_mint=m.corr(y),corr_btc=B.corr(y),mint=f(m),mint_plus=f(m+y),mint60=f(.6*m),mint60_plus=f(.6*m+y),btc_days_below_8=int(cr.sum()),rule_those_days_sum=100*y[cr].sum(),mint_those_days_sum=100*m[cr].sum(),rule_on_mint_20_worst=100*y[wk].sum(),idle_months=int((y.groupby(y.index.to_period('M')).apply(lambda q:(q!=0).sum())==0).sum()),months=len(i.to_period('M').unique()),worst_day=100*y.min(),worst_day_date=str(y.idxmin().date()),neg_months=int((y.groupby(y.index.to_period('M')).sum()<0).sum()))
    print(n,json.dumps(O[n],default=lambda z:round(float(z),3)))
json.dump(O,open(OUT+'fit.json','w'),indent=1,default=float);print((100*x.groupby(x.index.year).sum()).round(2).to_dict())
