"""Coins only (Bitcoin not opened)."""
from fund import *; O={}; T=bill(); F=panel(); n=F.shape[1]; assert 'BTCUSDT' not in F; print(n,'coins'); X=F.sub(T,axis=0)-B
O['coins']=list(F.columns); O['middle funding, % a year']=F.median().describe().round(1).to_dict(); w=F.clip(-200,200)
# persistence: how well does the mean of the last N days tell the next 30, 90?
P={}
for N in(1,3,7,14,30,60,90):
    a=w.rolling(N).mean()
    for K in(30,90): z=w.rolling(K).mean().shift(-K); P[f'{N}->{K}']=float(np.nanmedian([a[c].corr(z[c]) for c in w]))
O['link of the last N days with the next K']=P; print(P)
# level: noise removed by comparing 30-day means at distance k; swing a year
v={k:float(np.nanmedian([(w[c].rolling(30).mean().diff(k)**2).mean()**.5*(365/k)**.5 for c in w])) for k in(30,60,90,180)}; ac={k:float(np.nanmedian([w[c].rolling(30).mean().corr(w[c].rolling(30).mean().shift(k)) for c in w])) for k in(30,60,90)}; O['yearly swing of the 30-day level from steps of k days']=v; O['own link of the 30-day level']=ac; print(v,ac)
s=v[60]; O['h of the random walk']={k:(1.5*c/100*(s/100)**2*1)**(1/3)*100 for k,c in COST.items()}
hl={k:np.log(.5)/np.log(ac[k])*k for k in ac}; phi=.5**(1/hl[60]); sdL=float(np.nanmedian(w.rolling(30).mean().std())); O['half-life, days']=hl; mu=float(np.nanmedian(X.median())); O['dynamic programme (leave under, return over; f - T - b)']={f'{k}, middle {m:.1f}':dp(phi,m,sdL*(1-phi**2)**.5,c) for k,c in COST.items() for m in(mu,0.,-3.)}; print({k:O[k] for k in O if k!='coins'})
# grid
ix=cb(len(F)); G=[]
for ck,c in COST.items():
    for N in NS:
        for h in HS:
            g=pd.DataFrame({s_:gain(F[s_].dropna(),T,rule(F[s_].dropna(),T,N,h),c) for s_ in F}); m=g.mean(1).values; sw=np.mean([rule(F[s_].dropna(),T,N,h).diff().abs().sum()/(len(F[s_].dropna())/365) for s_ in F]); off=np.mean([1-rule(F[s_].dropna(),T,N,h).mean() for s_ in F]); G.append(dict(cost=ck,N=N,h=h,gain=365*np.nanmean(m),se=365*np.nanmean(m[ix],axis=1).std(),switches=sw,off=100*off,better=100*float((g.mean()>0).mean()),worst_coin=365*g.mean().min(),first_half=365*m[:1003].mean(),second_half=365*m[1003:].mean()))
G=pd.DataFrame(G); G.to_csv(OUT+'fund_grid_coins.csv',index=False,float_format='%.3f'); print(G[G.cost=='low'].round(2).to_string()); print(G[G.cost=='forty'].pivot(index='N',columns='h',values='gain').round(2))
g_=G[(G.cost=='low')&(G.N==30)]; json.dump(O,open(OUT+'fund_theory.json','w'),indent=1,default=float)
