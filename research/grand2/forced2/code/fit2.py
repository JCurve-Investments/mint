"""Task 3: adding the rule to MINT. Money reserved for the orders earns nothing in the coin version (it must lie ready in dollars), 20% margin in the contract version."""
from eng2 import *
x=pd.read_csv(OUT+'daily.csv',parse_dates=['date'],index_col='date')['2020-01-01':];o=pd.read_csv('/home/user/w/r/research/grand2/forced/out/daily_deep_resting_found_late.csv',parse_dates=['date'],index_col='date').net
M=pd.read_csv('/home/user/w/run/review2/first.csv',index_col=0,parse_dates=True).mint.reindex(x.index).fillna(0);tb=pd.read_csv(DD+'DTB3.csv',parse_dates=[0],index_col=0,na_values='.').DTB3.reindex(x.index).ffill().bfill()/36525
f=lambda s:dict(ret=round(100*((1+s).prod()**(365.25/len(s))-1),2),sharpe=round((s-tb).mean()/s.std()*365.25**.5,2),fall=round(100*(1-(1+s).cumprod()/(1+s).cumprod().cummax()).max(),2))
O=dict(tbill_avg=round(36525*tb.mean(),2));V={}
for n,y,res in(('coin pairs, unhedged, 10% in cash',x.b_coin_pairs_unhedged,.10),('contracts 101-250, 2% margin',x.a_contracts_101_250_hedged,.02),('old contracts 1-100, 2% margin',o.reindex(x.index).fillna(0),.02),('old and new contracts, 5% each, 2% margin',(o.reindex(x.index).fillna(0)+x.a_contracts_101_250_hedged)/2,.02)): V[n]=y-res*tb
c=(1+M).cumprod();dd=c/c.cummax()-1;ep=[];z=dd.copy()
while len(ep)<5:
    lo=z.idxmin();a=c[:lo].idxmax();rec=c[lo:][c[lo:]>=c[a]];b=rec.index[0] if len(rec) else c.index[-1];ep.append((a,lo,z[lo]));z[a:b]=0
for sh in(1,.5):
    for n,y in V.items():
        O[f'MINT + {sh} x {n}']=dict(f(M+sh*y),since_2024=f((M+sh*y)['2024':]),points=round(100*sh*y.sum()/len(y)*365.25,2),five_falls=[round(100*sh*y[a:l].sum(),2) for a,l,_ in ep],corr=round(y.corr(M),3))
O['MINT']=dict(f(M),since_2024=f(M['2024':]));O['falls']=[(str(a.date()),str(l.date()),round(100*d,1)) for a,l,d in ep]
for k,v in O.items(): print(k,v)
json.dump(O,open(OUT+'fit.json','w'),indent=1)
