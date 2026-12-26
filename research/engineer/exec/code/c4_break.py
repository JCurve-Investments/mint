"""Break points, the original at true costs, rounding, S .30 in low funding, second broker."""
from c3_bad import *
import c3_bad
def zero(xs,ys):
    for i in range(1,len(xs)):
        if ys[i]<=0<ys[i-1]: return round(float(xs[i-1]+(xs[i]-xs[i-1])*ys[i-1]/(ys[i-1]-ys[i])),2)
    return f'over {xs[-1]}' if ys[-1]>0 else 'below at start'
# the original run at true costs: pair cost from refine/cost (+.35/.08/-.28 on the account at coin fees .10/.40/.80%), GLD traded at .05%, GLD's .40% a year stays
def true1(cx=.001,mf=1.,msl=1.,M=M,ms=None,delay=0,storm=None): return record_x(M,F.inp('m',ms,delay),mf=mf,ms=msl,storm=storm,pair=.0030+1.8*(cx-.001),goldc=.0005,gsv=0.)
O=[]; say=lambda *a:(print(*a),O.append(' | '.join(map(str,a))))
say('original as recorded, at true costs, refined, refined less true',round(base['1'],2),round(g(true1()),2),round(base['2'],2)); say('2 less 1; 2 less true-cost 1 (points, error)',np.round(err(F.run('2').r,F.run('1').r),2),np.round(err(F.run('2').r,true1().r),2))
br=[]
def sweep(nm,xs,fn,t1):
    G={n:np.array([g(fn(n,x)) for x in xs]) for n in CAND}; T1=np.array([g(t1(x)) for x in xs]); row=dict(sweep=nm,refined_less_record=zero(xs,G['2']-G['1']),refined_less_true_original=zero(xs,G['2']-T1))
    for n in CAND: row[f'{n}_past_to_bills']=zero(xs,G[n]-BILL); row[f'{n}_planned_to_bills']=zero(xs,plan(n,G[n])-BILL)
    br.append(row); say(nm,row); return G
mm=np.r_[np.arange(1,5,.5),np.arange(5,20,1),np.arange(20,81,5)]
sweep('trading fees, times',mm,lambda n,x:F.run(n,mf=x),lambda x:true1(mf=x)); sweep('slippage, times',mm,lambda n,x:F.run(n,msl=x),lambda x:true1(msl=x)); sweep('fees and slippage together, times',mm,lambda n,x:F.run(n,mf=x,msl=x),lambda x:true1(mf=x,msl=x))
def coin(n,x): return F.run(n) if n in '13' else led(M,F.I[CAND[n][0]],**CAND[n][1]|dict(cx=x/100))
sweep('coin fee, %',np.array([.1,.2,.4,.6,.8,1.2,1.6,2.,2.5,3,4,5,6,8.]),coin,lambda x:true1(cx=x/100))
sweep('Bitcoin order late, hours',np.r_[0,6,12,24,48,72,96,120,168,240,336,480,720,1080,1440],lambda n,x:F.run(n,delay=int(x)),lambda x:true1(delay=int(x)))
sh=np.array([0,.05,.1,.15,.2,.3,.4,.5,.6,.8,1.])
def avg(fn,n=4):
    rr=[fn(s) for s in range(n)]; return NS(r=pd.Series(np.exp(np.mean([np.log1p(x.r) for x in rr],0))-1,DAYS))
sweep('share missed at random, repaired next day',sh,lambda n,x:avg(lambda s:F.run(n,ms=(x,s))),lambda x:avg(lambda s:true1(ms=(x,s))))
sweep('share missed at random, until the next order',sh,lambda n,x:avg(lambda s:F.run(n,ms=(x,s),hard=True)),lambda x:avg(lambda s:record_x(M,F.inp('m',(x,s),0,True),pair=.003,goldc=.0005,gsv=0.)))
sweep('share missed, worst by hindsight, next day',np.array([0,.02,.05,.1,.15,.2,.3,.4]),lambda n,x:F.run(n,ms=(x,None)),lambda x:true1(ms=(x,None)))
def fnd(n,x): Q=NS(**vars(M)|dict(fund=np.full(ND,-x/100))); return F.run(n,M=Q)
sweep('funding, minus x% a year',np.array([0,3,6,10,12,15,20,30,40.]),fnd,lambda x:true1(M=NS(**vars(M)|dict(fund=np.full(ND,-x/100)))))
pd.DataFrame(br).set_index('sweep').T.to_csv(OUTX+'breakpoints.csv'); print(pd.DataFrame(br).set_index('sweep').T.to_string())
# coins .30 against .375 by funding level
say('coins .30 less .375 at funding 0, 3, 5, 8, 11%:',{n:[round(err(led(NS(**vars(M)|dict(fund=np.full(ND,x))),F.I[CAND[n][0]],**CAND[n][1]|dict(S=.3)).r,led(NS(**vars(M)|dict(fund=np.full(ND,x))),F.I[CAND[n][0]],**CAND[n][1]).r)[0],2) for x in(0,.03,.05,.08,.11)] for n in '2456'})
# weekly funding of the crash money outside the pair is only a place: no change of return. rounding: lots of .001 and .0001 coin at $49,400, shares of $100
rows=[]
for a in(25e3,50e3,100e3,1e6):
    for lot in(.0001,.001):
        for n in '2456':
            x=F.run(n,uq=lot*49400/a,us=100/a); d=err(x.r,F.run(n).r); y=x.turn[A:Z]; ts=(x.turn.t_contract[A:Z]).sum()/x.turn.n_contract[A:Z].sum(); rows.append(dict(account=a,lot=lot,candidate=n,gain=d[0],error=d[1],lot_dollars=lot*49400,mean_order_dollars=ts*a,orders=y.n_contract.sum()/yrs,fall=f(x)))
X=pd.DataFrame(rows)
# share of orders under one lot, and per exchange (half)
for a in(25e3,50e3,100e3,1e6):
    z=F.run('2'); 
X.to_csv(OUTX+'rounding.csv',index=False,float_format='%.4f'); print(X.round(3).to_string())
# order sizes of the hourly ledger, in % of the account
w=F.I['m'].wb; dw=np.abs(np.diff(w,prepend=0))*.5; k=slice(4*DAYS.get_loc(T(A)),4*DAYS.get_loc(T(Z))+4); q=dw[k][dw[k]>0]; say('trend order sizes, share of the account: 5th, 25th, 50th, 95th pct',np.round(100*np.quantile(q,[.05,.25,.5,.95]),2),'orders a year',round(len(q)/yrs,1),'per exchange halve')
for n in '2456':
    x=F.run(n); say('broker dollars, share: mean, max',n,round(100*(x.jobs[['gold','trend_funds','pair_funds','reserve','bills_free']].sum(axis=1)[A:Z]).mean(),1),round(100*(x.jobs[['gold','trend_funds','pair_funds','reserve','bills_free']].sum(axis=1)[A:Z]).max(),1))
open(OUTX+'c4_notes.txt','w').write('\n'.join(O))
