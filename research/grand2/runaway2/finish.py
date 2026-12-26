"""Daily file, link with MINT, and the numbers behind the root causes. Diagnostics, no new rule."""
from thin import *;import opt
a=pd.read_csv(RUN+'a_daily.csv',index_col=0,parse_dates=True).iloc[:,0];b=pd.read_csv(RUN+'b_daily.csv',index_col=0,parse_dates=True).iloc[:,0]
x=pd.DataFrame(dict(b_thin_pairs_share_of_account=b,a_options_usd_cap2500=a));x.index.name='date';x.to_csv(OUT+'daily.csv',float_format='%.7g')
M=pd.read_csv('/home/user/w/run/review2/first.csv',index_col=0,parse_dates=True).mint.reindex(x.index);print('link with MINT: B',round(b.corr(M),3),'A',round(a.corr(M[a.index]),3))
f=pd.read_parquet(RUN+'a_look.parquet');f['d']=pd.to_datetime(f.ts,unit='ms').dt.date;print('A sold beyond our price, all of it $',round(f.avail.sum()),'days with a fill',f.d.nunique(),'fills over $2,500 available',(f.avail>5000).sum(),'median print / fair',round((f.print/f.P*.5).median(),2));print(f.groupby('d').pnl.sum().sort_values().iloc[[0,1,-4,-3,-2,-1]].round())
print('median premium',f.prem.median(),'premium tied up at once, most',f.groupby('d').prem.sum().max())
X=opt.data('2025-03-01','2025-06-30');z={c:h*0 for c,h in dict(BTC=np.zeros(8),ETH=np.zeros(8)).items()};t0=opt.tick;R=[]
for c,(y,st) in X.items(): q=opt.fills(y,.5);q=q[q.fair>=.005];opt.tick=lambda p:0.;R.append(opt.outcomes(y,q,z[c],st,'X5',False,0));opt.tick=t0
opt.stat(pd.concat(R),'2025-03-01','2025-06-30','A look before all costs')
v={c:y[y.plain&(y.price>0)] for c,(y,_) in X.items()};print('premium traded in the look, $m',{c:round((y.price*y.amount*y.index_price).sum()/1e6) for c,y in v.items()},'takers sold 20/30/50% under mark, mark .005+, $',{c:[round((y.price*y.amount*y.index_price)[(y.mark>=.005)&(y.direction=='sell')&(y.price<y.mark*(1-d))].sum()) for d in(.2,.3,.5)] for c,y in v.items()})
r=pd.read_csv(OUT+'b_fills.csv');A,Z='2024-01-01','2025-06-30';u=r[r.sym!='UFTUSDT'];stat(u,u.net,A,Z,'B without UFT');w=pd.to_datetime(r.ts,unit='ms');h=(w.dt.minute<=3);g=r.groupby(['ts']).sym.transform('size')
for n,k in(('first 4 minutes of an hour',h),('other minutes',~h),('one order (all beyond within 1 s)',r.secs<=1),('1 to 20 s',(r.secs>1)&(r.secs<=20)),('over 20 s',r.secs>20)): print(n,int(k.sum()),'mean %',round(100*r.net[k].mean(),2),'se by day',round(100*r[k].groupby(r.ts//86400000).net.mean().std()/r.ts[k].floordiv(86400000).nunique()**.5,2),'lost over 10%',round((r.net[k]<-.1).mean(),2),'dollars beyond, median',round(r.beyond[k].median()))
print('median fill %',100*r.net.median(),'worst day',100*b.min(),b.idxmin())
print('by half-year pts',(100*b).groupby([b.index.year,(b.index.month-1)//6+1]).sum().round(3).to_dict())
