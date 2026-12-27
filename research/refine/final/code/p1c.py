"""One look on Bitcoin with the fixed rule, whole account (pair = .375 of it), and assumed paths."""
from fund import *; O={}; T=bill(); f=panel(btc=True)['BTCUSDT'][:'2025-06-26']; assert f.index.max()<END; ix=cb(len(f)); S=.375
def look(N,h,c): on=rule(f,T,N,h); g=S*gain(f,T,on,c); x=g.values; return on,g,365*x.mean(),float(365*x[ix].mean(1).std())
on,g,m,se=look(14,5,.12); fl=on.diff().fillna(0); O['switch days']=[(str(d.date()),'out' if v<0 else 'in') for d,v in fl[fl!=0].items()]; O['main: points of the account a year']=[m,se]; O['share of days off']=100*float((1-on).mean()); O['by year']={int(y):float(v) for y,v in g.groupby(g.index.year).sum().items()}
O['pair always on over T-bills, by year, points']={int(y):float(v) for y,v in (S*(f-T.reindex(f.index)-B)/365).groupby(f.index.year).sum().items()}; O['Bitcoin funding by year']={int(y):float(v) for y,v in f.groupby(f.index.year).mean().items()}
O['costs and neighbours']={f'N {N} h {h}, switch {c}%':look(N,h,c)[2:] for N,h in((14,5),(7,5),(30,5),(14,4),(14,6),(14,0),(14,8)) for c in(.12,.17,.47)}; O['worst year']=min(O['by year'].values()); O['worst running 365 days']=float(g.rolling(365).sum().min())
s30=f.rolling(30).mean(); O['Bitcoin swing of the 30-day level']=float((s30.diff(60)**2).mean()**.5*(365/60)**.5); print(json.dumps(O,indent=0,default=float))
# assumed paths: 200 days at 8%, the path, 365 days at 8%; T-bills 4.3
noise=(f-f.rolling(60,center=True,min_periods=20).mean()).fillna(0).values; rows=[]
for lv,mon in [(l,k) for l in(0,-5,-12) for k in(3,6,12)]+[(l,36) for l in(2,3,4)]:
    k=round(mon*30.42); d=pd.date_range('2000-01-01',periods=200+k+365); p=np.r_[np.full(200,8.),np.full(k,float(lv)),np.full(365,8.)]; t=pd.Series(4.3,d); Z=[]
    for r in range(201):
        e=0 if r==0 else np.resize(noise[cb(len(noise),1,30,r)[0]],len(d))
        q=pd.Series(p+e,d); o=rule(q,t,14,5); w=slice(d[200],d[-1]); a=S*((q-t-B)/365); G=S*gain(q,t,o,.12); per=slice(d[200],d[199+k]); Z.append([a[per].sum(),G[w].sum(),(1-o[w]).sum(),o.diff().abs().sum()])
    Z=np.array(Z); rows.append(dict(funding=lv,months=mon,always_on_against_tbills=Z[0,0],rule_saves=Z[0,1],share_saved=100*Z[0,1]/-Z[0,0],days_off=Z[0,2],with_noise_saves=Z[1:,1].mean(),with_noise_low=np.quantile(Z[1:,1],.05),noise_switches=Z[1:,3].mean(),at_dear_coin_fee=Z[0,1]-S*Z[0,3]*.35))
P=pd.DataFrame(rows); P.to_csv(OUT+'fund_paths.csv',index=False,float_format='%.2f'); print(P.round(2).to_string()); on.to_csv(OUT+'fund_switch_daily.csv',header=['pair_on'],index_label='date'); json.dump(O,open(OUT+'fund_btc.json','w'),indent=1,default=float)
