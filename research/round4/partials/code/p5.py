"""Topic 5: the 79 empty cells of the ability map, one line each; and the one ceiling that was missing: what early news of a dead income would be worth."""
from com import *; from p1 import sim
M=real(); r=account(M,mint(M)); c=rf(M); v=(r-c).values; n=len(v); sw=v.std()*365**.5; CASH=.026/365; w_=mint(M); q=pd.Series(np.nan_to_num(np.hypot(.5*w_['wb'][::4]*btc_vol(M)[::4],.5*np.r_[0,w_['wg'][:-1]]*gold_vol(M))),M.days)[START:].values; q=q/q.mean(); B,N=6000,3650
g=np.random.default_rng(4); J=((g.integers(0,n,(B,N//91+1))[...,None]+np.arange(91))%n).reshape(B,-1)[:,:N]; lv=np.log1p(np.maximum(g.normal(14,4.6,B),-50)/100)/365+sw*sw/2/365-CASH; O={}; y=lambda w:100*(np.median(w)**.1-1)
for rate,after in((.05,0.),(.05,-2.5),(.10,-2.5)):      # after: points a year once dead; -2.5 = the trades still cost
    d=(g.exponential(1/rate,B)*365).astype(int); t=np.arange(N); X=(v-v.mean()*q)[J]+np.where(t<d[:,None],lv[:,None],after/36500)*q[J]; W0=np.exp(np.log1p(CASH+X).sum(1)); o={'never noticed':dict(ret=y(W0))}
    for late in(0,180,365,730,1400): on=t<(d[:,None]+late); W=np.exp(np.log1p(CASH+X*on).sum(1)); f=mdd(CASH+X*on); o[f'stopped {late} days after']=dict(ret=y(W),gain=y(W)-y(W0),se=float(np.std([y(W[np.arange(B)%20==j])-y(W0[np.arange(B)%20==j]) for j in range(20)],ddof=1)/20**.5),mean_gain=100*(np.exp((np.log(W)-np.log(W0)).mean()/10)-1),fall=100*float(np.median(f)))
    # false alarms: stop for a year without cause, once in ten years
    k=g.integers(0,N-365,B); on=~((t>=k[:,None])&(t<k[:,None]+365)); W=np.exp(np.log1p(CASH+X*on).sum(1)); o['one false alarm in ten years (a year out)']=dict(ret=y(W),gain=y(W)-y(W0)); O[f'income dies at {100*rate:g}% a year, then earns {after:g}']=o; print(rate,after,clean(o))
save('p5',O); m=pd.read_csv('/home/user/mint/research/refine/intel/out/ability_map.csv'); C=['forecast_gain','money_before_costs','money_after_costs','risk_change','profit_given_up','net_effect_on_whole_portfolio']; a=O['income dies at 5% a year, then earns -2.5']; a0=O['income dies at 5% a year, then earns 0']; g0,g1=a['stopped 0 days after']['mean_gain'],a['stopped 730 days after']['mean_gain']; h0=a0['stopped 0 days after']['mean_gain']
F={(14,'money_before_costs'):'FILLED (arithmetic): 15.8% less of 12.5 points of cash at 4.5% interest = .09 a year at most',(14,'money_after_costs'):'FILLED: -.04 to +.07 for MINT (its own line A2)',(14,'net_effect_on_whole_portfolio'):'FILLED: under .1; nothing when coins are the security',
 (40,'forecast_gain'):'irrelevant: ceiling',(40,'money_after_costs'):'FILLED (ceiling): all market impact of MINT is .03 a year at $100,000, .08 at $1m, .26 at $10m, .83 at $100m (topic 3)',
 (37,'net_effect_on_whole_portfolio'):f'FILLED (ceiling): if an income dies at 5% a year, knowing at once is worth {h0:.1f} points a year if it then earns nothing and {g0:.1f} if it then loses 2.5 a year to costs; two years late {g1:.1f}; one false alarm in ten years costs {-a["one false alarm in ten years (a year out)"]["gain"]:.1f}. A perfect alarm would be useful, a real one with false alarms not. Stays blocked: no dated news for dead incomes',
 (38,'net_effect_on_whole_portfolio'):'FILLED (stand-in): six ways to move money by past results, risk or link earned nothing in 400 pairs (topic 4); headlines as the signal remain untested',(39,'net_effect_on_whole_portfolio'):'blocked: ceiling .25 to .50 as recorded, needs dated outflows of failed platforms'}
R=[]
for i,x in m.iterrows():
    for k in C:
        if pd.isna(x[k]):
            z=F.get((i,k)); net=str(x[C[-1]])
            if z is None: z='irrelevant: no forecast gain, so no money can follow' if str(x.word).startswith('no') and k!='forecast_gain' else ('irrelevant: net effect already measured in the account ('+net+')' if net!='nan' else 'blocked with its pair')
            R.append(dict(pair=i+1,ability=x.ability,use=x.use,measure=k,answer=z,could_change_the_verdict='unknown' if 'blocked' in z else 'no'))
T=pd.DataFrame(R); T.to_csv(OUT+'value_measures.csv',index=False); print(len(T),T.answer.str.split('[:(]').str[0].value_counts().to_dict(),T.could_change_the_verdict.value_counts().to_dict())
