"""Frontier at reviewers' level, five-year Monte Carlo with failing companies, sizes."""
from lib import *
O={}; tr=(P[mr]-TBl)[A:Z].values; k_=((KC-.1*TB)[A:Z].values-(KC-.1*TB)[A:Z].mean()+.5/36500)/.10; r_=xr+.5/36500
GR=[(round(w,2),c,re) for w in np.arange(0,1.0001,.02) for c in(0.,.04,.08,.10) for re in(0.,.2,.4) if .9*w+c+re<=1.0001]
past=np.array([(100*cagr(t20+w*tr+c*k_+re*r_),100*mdd(t20+w*tr+c*k_+re*r_)) for w,c,re in GR]); sp=lambda m:(m[0],'L',m[1],m[2],0,.5*m[0])
gz=np.array([(lambda z:(np.median(z[:,0]),np.median(z[:,1]),np.quantile(z[:,1],.8)))(plan(sp(m),B=1000,hz=(2008,))) for m in GR]); print(len(GR),'mixes')
nm=lambda m:', '.join(x for x in(f'{100*m[0]:.0f}% trend',f'{100*m[1]:.0f}% crash dollars' if m[1] else '',f'{100*m[2]:.0f}% reserve' if m[2] else '',f'{100*(1-.9*m[0]-m[1]-m[2]):.0f}% T-bills') if x)
rows=[]
for F in(1,2,3,5,7.5,10):
    ok=np.array([23*m[1]<=F+1e-9 for m in GR])                 # crash orders' own lows of 2.3 per 10% count against the target
    pick=lambda c,v:np.flatnonzero(ok&c)[np.argmax(v[ok&c])]
    b=pick(past[:,1]<F,past[:,0]); i=pick(gz[:,1]<F,gz[:,0]); s=pick(gz[:,2]<F,gz[:,0]); u=pick((gz[:,1]<F)&(np.array([g_[2] for g_ in GR])==0),gz[:,0]); m=GR[i]; z=plan(sp(m)); zb=plan(sp(GR[b])); zs=plan(sp(GR[s])); q=lambda y,c,a=.5:float(np.quantile(y[:,c],a))
    rows.append(dict(target_fall=F,planned_mix=nm(m),trend=m[0],crash=m[1],reserve=m[2],planned_return=q(z,0),planned_return_low=q(z,0,.05),planned_return_high=q(z,0,.95),typical_fall_5y=q(z,1),typical_fall_10y=q(z,3),bad_fall_5y_1in20=q(z,1,.95),chance_under_target_5y=100*np.mean(z[:,1]<F),chance_under_target_10y=100*np.mean(z[:,3]<F),careful_mix_80pct=nm(GR[s]),careful_return=q(zs,0),careful_chance_under_5y=100*np.mean(zs[:,1]<F),without_reserve_mix=nm(GR[u]),without_reserve_return=gz[u,0],best_past_mix=nm(GR[b]),best_past_return=past[b,0],best_past_fall=past[b,1],best_past_planned_return=q(zb,0),best_past_chance_under_5y=100*np.mean(zb[:,1]<F),loss_bitcoin_minus_50_day=21.25*m[0]+55*m[1],loss_largest_company=max(21.25*m[0],16.6*m[0]+100*m[1]/3,100*m[2]/2),chance_30_5y=100*np.mean(z[:,0]>=30),chance_loss_5y=100*np.mean(z[:,0]<0),missing_to_30=30-q(z,0)))
Q=pd.DataFrame(rows); Q.to_csv(OUT+'frontier_final.csv',index=False,float_format='%.2f'); pd.set_option('display.width',250,'display.max_colwidth',60); print(Q.set_index('target_fall').T.round(1).to_string())
# five years with failures: (yearly chance, share lost on average), nothing back
EX,KE,FU=.01,.005,.001
FA={'Original Best MINT':[(EX,.50),(FU,.26),(FU,.24)],'Refined Best MINT':[(EX,.084)]*2+[(KE,.11)]*2+[(FU,.13)]*2+[(FU,.34)],'Original CORE':[(EX,.10),(KE,.21),(FU,.10),(FU,.15),(FU,.10)],'Refined CORE':[(EX,.033)]*3+[(KE,.105)]*2+[(FU,.10)]+[(FU,.075)]*2+[(FU,.10)],
 'Original GROWTH':[(EX,.55),(FU,.23),(FU,.12)],'Refined GROWTH':[(EX,.109)]*2+[(EX,.033)]+[(KE,.10)]*2+[(FU,.12)]*2+[(FU,.20)],'Full trend + crash orders':[(EX,.117)]*2+[(EX,.033)]+[(KE,.11)]*2+[(FU,.13)]*2+[(FU,.24)],'Refined CORE, no insurance fund':[(EX,.033)]*3+[(KE,.105)]*2+[(FU,.10)]+[(FU,.075)]*2+[(FU,.10)],'60% refined MINT + 200-day':[(EX,.05)]*2+[(KE,.066)]*2+[(FU,.078)]*2+[(FU,.55)]}
CD={'Original Best MINT':.139,'Refined Best MINT':.139,'Original CORE':.103,'Refined CORE':.103,'Original GROWTH':.175,'Refined GROWTH':.175,'Full trend + crash orders':.189,'Refined CORE, no insurance fund':.103,'60% refined MINT + 200-day':.080}; rows=[]
for n in SPEC:
    for nm_,f in(('no failures',None),('companies may fail',FA[n]),('and a Bitcoin -50% day at 1% a year',FA[n]+[(.01,CD[n])]),('failures at three times the chance',[(3*p,l) for p,l in FA[n]])):
        z=plan(SPEC[n],B=20000,hz=(1826,),fail=f,core='CORE' in n,seed=77); c=lambda r,d:100*float(np.mean((z[:,0]>=r)&(z[:,1]<d))); rows.append(dict(candidate=n,case=nm_,middle_return=np.median(z[:,0]),low=np.quantile(z[:,0],.05),high=np.quantile(z[:,0],.95),middle_fall=np.median(z[:,1]),bad_fall_1in20=np.quantile(z[:,1],.95),chance_30_1=c(30,1),chance_20_10=c(20,10),chance_15_10=c(15,10),chance_10_5=c(10,5),chance_30_any=100*np.mean(z[:,0]>=30),chance_loss=100*np.mean(z[:,0]<0),chance_fall_over_30=100*np.mean(z[:,1]>30)))
W=pd.DataFrame(rows); W.to_csv(OUT+'monte_carlo_5y.csv',index=False,float_format='%.2f'); print(W.round(1).to_string()); print('chance of at least one company failing in 5 years',{n:round(100*(1-np.exp(-5*sum(p for p,_ in f))),1) for n,f in FA.items()})
# check against review B's table (MINT alone, refined shape, no saving)
for s in(1.,.8,.6,.4,.2,.1): z=plan((s,'M',0,0,0,0.)); O[f'MINT at {100*s:.0f}%: return, fall 5.5, 10']=[float(np.median(z[:,j])) for j in(2,1,3)]
print(clean(O)); save('p4',O)
