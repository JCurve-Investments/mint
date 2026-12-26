"""Before Bitcoin: swing by coin and theory's h, planted worlds, no future data, neighbours. Rule fixed: N 14, h 5."""
from fund import *; O={}; T=bill(); F=panel(); w=F.clip(-200,200); s={c:float((w[c].rolling(30).mean().diff(60)**2).mean()**.5*(365/60)**.5) for c in w}; h={c:(1.5*.0012*(v/100)**2)**(1/3)*100 for c,v in s.items()}; q=pd.Series(h).sort_values(); O['h by theory, by coin']=q.round(1).to_dict(); print(q.round(1).to_dict())
b30=w['ETHUSDT']; print('ETH swing',s['ETHUSDT'],'h',h['ETHUSDT']); O['room: 10.95 (built-in rate) - 4.3 - .7']=5.95
# worlds
g=np.random.default_rng(1); n=2008; d=F.index; t0=pd.Series(4.3,d); R={}
e=(w['ETHUSDT']-w['ETHUSDT'].rolling(60,center=True,min_periods=20).mean()).fillna(0).values                                      # daily noise of a real coin
def noise(): i=cb(n,1,7,int(g.integers(1e9)))[0]; return e[i]
for nm,lv in {'level 5 for ever (break-even)':lambda:np.full(n,5.),'level 8 for ever':lambda:np.full(n,8.),'level 11 for ever':lambda:np.full(n,11.),'11, with one year at -5':lambda:np.where((np.arange(n)>700)&(np.arange(n)<1066),-5.,11.),'11, with 90 days at -12':lambda:np.where((np.arange(n)>700)&(np.arange(n)<791),-12.,11.)}.items():
    z=[]
    for _ in range(300): f=pd.Series(lv()+noise(),d); on=rule(f,t0,14,5); z.append([n/365*365*gain(f,t0,on,.12).mean(),on.diff().abs().sum()])
    z=np.array(z); R[nm]=[float(z[:,0].mean()),float(z[:,0].std()),float(z[:,1].mean())]; print(nm,'total gain, % of the pair over 5.5 years, spread, switches',np.round(R[nm],2))
O['worlds']=R
f=F['ETHUSDT'].copy(); a=rule(f,T,14,5); f2=f.copy(); f2.iloc[1000:]+=50; b=rule(f2,T,14,5); assert (a.iloc[:1001]==b.iloc[:1001]).all() and (a!=b).any(); O['later funding changed, earlier choices same']=True
for N,h_ in((14,5),(7,5),(30,5),(14,4),(14,6)):
    m=pd.DataFrame({c:gain(F[c].dropna(),T,rule(F[c].dropna(),T,N,h_),.12) for c in F}).mean(axis=1).values; O[f'coins N {N} h {h_}']=[365*m.mean(),float(365*m[cb(len(m))].mean(1).std())]
yr=pd.DataFrame({c:gain(F[c].dropna(),T,rule(F[c].dropna(),T,14,5),.12) for c in F}).mean(axis=1); O['by year']={int(y):float(v) for y,v in yr.groupby(yr.index.year).sum().items()}
print({k:v for k,v in O.items() if 'coin' in k or 'year' in k}); json.dump(O,open(OUT+'fund_coins.json','w'),indent=1,default=float)
