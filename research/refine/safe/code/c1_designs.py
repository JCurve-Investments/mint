"""Round 0: every design of the plan."""
from judge import *; T_=[]; t6=MK['3%'].t6[:-1]
gap=cme_gap().reindex(MK['real'].days).ffill(limit=10).fillna(.03).values
wk=t6.dayofweek; WM=hold_until(WB,~((wk==5)|(wk==6))); ses=np.repeat(MK['3%'].dec,4); WF=hold_until(WB,(t6.hour==18)&ses)
def add(name,n,q,coll,every=24,adl=True,keep=PW,wb=WB,f6=None,**k):
    offs=[0] if (every==1 or 'flat' in k) else list(range(24)) if every==24 else list(range(0,168,7)); runs=[]
    for off in offs: runs.append({f:run(M,wb,WG,every=every,off=off,coll=coll,f6=None if f6 is None else f6,**k) for f,M in MK.items()})
    r=measure(name,n,q,coll,runs,adl=adl,keep_p=keep); r|=dict(mu=k.get('mu'),every=every); T_.append(r); print(f"{name:26s} I {r['income']:+.2f} worst {r['income_worst_cell']:+.2f} fail {r['fail_cost_1']:.2f} keep {r['keeper_cost']:.2f} L {r['L']:.1f} forced {r['forced_since_2015']:.1f}/{r['forced_worst_hour']:.0f} act {r['actions_week']:.1f} score {r['score']:+.3f}",flush=True)
if __name__=="__main__":
    for n in(1,2,3): add(f'X-{n}',n,0,1,flat=.025)
    for mu in(.2,1/3,.5,2/3):
        for ev in(1,24,168): add(f'O-1 mu{mu:.2f} {ev}h',1,2,0,ev,mu=mu)
        for n in(2,3): add(f'O-{n} mu{mu:.2f} 24h',n,2,0,24,mu=mu)
    for n in(1,2,3): add(f'F-{n} mu0.50 24h',n,2,0,24,keep=PB,mu=.5,fs=.0005,cfee=.0025)
    for c in(.5,.25): add(f'O-2 mu0.50 24h pair{c}',2,2,0,24,mu=.5,c=c)
    add('M',0,2,0,adl=False,keep=PB,wb=WM,f6=np.repeat(gap,4)/1460,flat=0.,fs=.0005,cfee=.0025,pfee=.006)
    for fs in(.001,.004): add(f'B-own fee{100*fs:.2f}',0,2,0,c='trend',flat=0.,fs=fs)
    add('B-fund',0,2,0,keep=PB,wb=WF,c='trend',flat=0.,fs=.0005,cfee=.0025)
    for n in(1,2,3): add(f'P-{n} mu0.33 24h',n,0,0,24,mu=1/3,c=0.)
    d=pd.DataFrame(T_); d['on_frontier']=False; d.loc[frontier(d),'on_frontier']=True; d['round']=0; d.to_csv(OUT+'designs_round0.csv',index=False,float_format='%.4f')
    pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',99); print(d.sort_values('score',ascending=False)[['design','income','income_worst_cell','I 3% 2020','I 3% 2022','I real 2020','I real 2022','income_error','exchange_mean','exchange_largest','L','total_loss_50pct_fall','total_loss_trend_out','forced_worst_hour','actions_week','score','on_frontier']].round(2).to_string()); print(d[[c for c in d if c.startswith('L') or c=='design']].round(1).to_string())
