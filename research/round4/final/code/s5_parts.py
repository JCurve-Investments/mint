"""Do the parts pay together? Take each part out: past, planned, same swing, same typical fall."""
from sim import *; J2=json.load(open(OUT+'s2.json')); O={}
M=world(); MR=world('real'); I=allin(M); S=shapes(M,I); ir=pd.Series(M.ir,DAYS); D=slice(A,Z); t=ir[D].values
nb,ng=allin(M,nob=True),allin(M,nog=True); br=allin(M,brake=9.)
run_=lambda i,m=M,**k:ret(v2(m,i,**k))[D].values
B0=run_(I['l']); B8=run_(I['l'],S=.30,pot=.05,sh=.0025); G=dict(ffee=0.) 
P=[('nothing (candidate 5)',B0,B0),('Bitcoin trend',run_(nb['l']),B0),('gold trend',run_(ng['l']),B0),('200-day rule',run_(I['m']),B0),('brake, both halves',run_(br['l']),B0),('hedged pair, 3% funding (dollars instead of coins)',run_(I['l'],S=0.,X=0.,Dt=.24,lo=-1.,hi=9.,zc=9.),B0),('hedged pair, real funding',run_(I['l'],MR,S=0.,X=0.,Dt=.24,lo=-1.,hi=9.,zc=9.),run_(I['l'],MR)),('crash orders',run_(I['l'],crash=0.),B0),('cheap gold fund (.40% a year, .25% a trade)',run_(I['l'],gfee=.004,gc=.0025),B0),('zones (daily resets)',run_(I['l'],zn=0.,zg=0.),B0),('corrected brake (added to 5)',B0,run_(I['e'])),('new contracts (added to 5b)',run_(I['l'],S=.30),B8),('floor 10% (added to 5)',B0,floor(B0,t,.10)[0]),('floor 15% (added to 5)',B0,floor(B0,t,.15)[0])]
IX_=cb(len(t),2000); rows=[]
for n,x,b in P:
    e,q=b-t,x-t; k=e.std()/max(q.std(),1e-9); g=e-k*q; rows.append(dict(part=n,net_without=cagr(x),fall_without=fall(x),return_it_adds=cagr(b)-cagr(x),return_error=36500*(b-x)[IX_].mean(1).std(),fall_it_adds=fall(b)-fall(x),sharpe_without=q.mean()/q.std()*365**.5,sharpe_with=e.mean()/e.std()*365**.5,at_equal_swing=36500*g.mean(),equal_swing_error=36500*g[IX_].mean(1).std(),typical_fall_it_adds=np.median(fall(b[IX_[:600]]))-np.median(fall(x[IX_[:600]]))))
Q=pd.DataFrame(rows); pd.set_option('display.width',240,'display.max_columns',20); print(Q.round(2).to_string())
# planned level, 12%: parts out at the same typical fall
SG=np.round(np.arange(.1,1.3001,.05),2); full=dict(L=1,cheap=1,crash=1); V={'candidate 5':full,'without crash orders':dict(L=1,cheap=1),'200-day rule out (refined MINT + crash)':dict(M=1,cheap=1,crash=1),'without the cheaper form':dict(L=1,crash=1),'with corrected brake':dict(E=1,cheap=1,crash=1),'with new contracts, full level':dict(L=1,cheap=1,crash=1,sh=1,one=-.13),'with reserve 20% (more than the cash allows)':dict(L=1,cheap=1,crash=1,res=.2),'with insurance 10% (not accessible)':dict(L=1,cheap=1,crash=1,ins=.1)}
for mid,sd in((12.,4.7),(14.,4.6)):
    W=[{a:b*s for a,b in full.items()} for s in SG]; o=run(S,list(V.values())+W,mid=mid,sd=sd); n=len(V); f=np.median(o[n:,:,1],1); r=np.median(o[n:,:,0],1)
    for (k,_),q in zip(V.items(),o): a,d=np.median(q[:,0]),np.median(q[:,1]); O[f'{mid:.0f} | {k}']=dict(ret=a,fall=d,against_candidate_5_same_fall=a-float(np.interp(d,f,r))); print(mid,k,pl(O[f'{mid:.0f} | {k}']))
# parts' own incomes, links, sum of falls
inc={'Bitcoin trend':B0-P[1][1],'gold trend':B0-P[2][1],'crash orders':B0-P[7][1],'new contracts':B8-P[11][1],'reserve (20%)':.2*(M.res-M.ir)[DAYS.get_loc(T(A)):][:len(t)]}; X=pd.DataFrame(inc,ir[D].index); O['links by day']=X.corr().round(2).to_dict(); O['links by month']=X.resample('ME').sum().corr().round(2).to_dict(); O['sharpe alone']={k:float(v.mean()/v.std()*365**.5) for k,v in inc.items()}; O['fall alone']={k:float(fall(t+v)) for k,v in inc.items()}; O['sum of falls of 5']=sum(O['fall alone'][k] for k in list(inc)[:3]); O['fall of the whole']=float(fall(B0)); e=B0-t; O['sharpe if unlinked']=float(sum(O['sharpe alone'][k]**2 for k in list(inc)[:3])**.5); O['sharpe whole']=float(e.mean()/e.std()*365**.5)
print(X.corr().round(2).to_string()); print(X.resample('ME').sum().corr().round(2).to_string()); print({k:v for k,v in O.items() if 'alone' in k or 'sum' in k or 'whole' in k or 'unlinked' in k})
# one dollar's work: cash use of candidate 5, 5b, 8
for n,k in(('5',{}),('5b',dict(S=.30)),('8',dict(S=.30,pot=.05,sh=.0025))):
    R=v2(M,I['l'],**k)[A:Z]; T_=R['T']/R.E; left=1-(R.cx/2+R.D.clip(lower=0)/2+R.K/3)/R.E; need=(.24*left-(R.cx/2+R.D.clip(lower=0)/2)/R.E).clip(lower=0)      # dollars that bring the exchange left over to .24 of the smaller account
    O[f'refill after a failure not payable, share of days: {n}']=[float(100*(T_<need).mean()),float(100*((R['T']+R.K*2/3)/R.E<need).mean()),float(100*T_.min())]; print(n,O[f'refill after a failure not payable, share of days: {n}'])
Q.to_csv(OUT+'parts.csv',index=False,float_format='%.3f'); save('s5',O)
