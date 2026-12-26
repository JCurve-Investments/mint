"""Yardsticks fixed in PLAN.md: income in four cells, failure cost, largest single loss beyond the trend's own, score."""
from safelib import *
PX,PW,PB=.01,.005,.001                                   # yearly chance of failure: exchange, own wallet, US fund or broker (assumed)
MK={'3%':real(.03),'real':real('actual')}; BETS=mint(MK['3%']); WB,WG=np.nan_to_num(BETS['wb']),np.nan_to_num(BETS['wg']); REC={f:K.ledger(M,WB,WG,'recorded').total for f,M in MK.items()}
MM=.01
def losses(S,P,A,Kc,n,q,adl=True):
    """arrays in shares of the account (Kc: coins standing at exchanges, S-Kc with keepers) -> losses beyond the trend's own, in points"""
    sh,lg=np.maximum(-P,0),np.maximum(P,0); n=np.inf if n==0 else n; z=lambda x:100*x; ch=Kc>=S-1e-9
    a=(np.maximum(A,0)+Kc)/n+np.maximum(sh-Kc,0)/n*.25
    b=np.maximum(A+Kc*.5+.5*sh-.5*lg,0)/n; b=np.maximum(b,np.where(lg>0,np.maximum(A,0)+.5*lg,0)/n)
    c=sh*.25 if adl else 0*sh; f=np.where(sh>1e-6,(A+Kc*.95-MM*sh)/np.maximum(sh*(1+MM)-Kc*.95,1e-6),9.); f=np.where(sh*(1+MM)<=Kc*.95,9.,f)       # rise that closes the short
    d=np.where((f<.5)&adl,sh*((1+np.clip(f,0,.5))*.25+MM),0.); e=np.maximum(S-Kc,0)/q if q else 0*S
    return dict(a_fails_FTX_week=z(a),b_fails_on_50pct_day=z(b),c_short_closed_in_crash=z(c),d_up_50pct=z(d),e_keeper_lost=z(e))
def measure(name,n,q,coll,runs,mu=None,adl=True,keep_p=PW,trend_total=True,actions_n=None,extra_cash=0.,wins=None,rec=None):
    """runs: list (check hours) of {funding: (states, daily)}"""
    R={}; rec=rec or REC; G={f'{f} {w}':float(np.mean([36500*(r[f][1][a:b]-rec[f][a:b]).mean() for r in runs])) for f in rec for w,(a,b) in WIN.items() if w!='2015'}
    G15={f'{f} 2015':float(np.mean([36500*(r[f][1][a:b]-rec[f][a:b]).mean() for r in runs])) for f in rec for w,(a,b) in WIN.items() if w=='2015'}
    r0=runs[0]['real' if 'real' in runs[0] else list(runs[0])[0]]; o=r0[0]['2015-10-01':]; Kc=(o.coins if coll==1 else o.coins_ex).values; L=losses(o.coins.values,o.perp.values,o.cash_ex.values+extra_cash,Kc,n,q,adl); mx={k:float(v.max()) for k,v in L.items()}
    o=o.assign(kc=Kc); y=o['2020':]; sh=np.maximum(-y.perp,0); ex=float((y.cash_ex.clip(lower=0)+extra_cash+y.kc).mean()); bare=float((sh-y.kc).clip(lower=0).mean())*.10
    fail=lambda p,back=0.:100*p*(ex*(1-back)+bare) if n else 0.
    kc=100*keep_p*float((y.coins-y.kc).mean()); bc=100*PB*float((y.idle+y.gold).mean()); I=float(np.mean(list(G.values()))); Lm=max(mx.values()); wk=len(o)/28
    f0=[sum(r[f][0].forced['2015-10-01':].sum() for f in r)/len(r) for r in runs]
    own_se=se((r0[1]-rec['real' if 'real' in runs[0] else '3%'])['2020-01-01':'2025-06-26'])
    ord_=float(o.orders.sum()/wk); tr=float(o.transfers.sum()/wk)*(n if n and np.isfinite(n) else 0)
    R=dict(design=name,income=I,income_worst_cell=min(G.values()),**{'I '+k:v for k,v in (G|G15).items()},income_error=own_se,exchange_mean=100*ex,exchange_largest=float((100*(o.cash_ex_max.clip(lower=0)+extra_cash+o.kc)/(n or 1)).max()),fail_cost_1=fail(.01),fail_cost_05=fail(.005),fail_cost_3=fail(.03),fail_cost_1_half_back=fail(.01,.5),keeper_cost=kc,broker_cost=bc,**{'L '+k:v for k,v in mx.items()},L=Lm,total_loss_50pct_fall=float((100*(np.maximum(o.coins+o.perp,0)*.5+np.maximum(-o.perp,0)*(.25 if adl else 0))).max()),total_loss_trend_out=float(100*(np.maximum(-o.perp,0)*.25)[ (o.coins+o.perp).abs()<.005].max()) if adl and ((o.coins+o.perp).abs()<.005).any() else 0.,forced_since_2015=float(np.mean(f0)),forced_worst_hour=float(np.max(f0)),orders_week=ord_,transfers_week=tr,actions_week=ord_+tr,cagr2020=100*float(cagr(runs[0][list(runs[0])[0]][1]['2020-01-01':'2025-06-26'])),fall2020=100*float(mdd(runs[0][list(runs[0])[0]][1]['2020-01-01':'2025-06-26'])))
    R['score']=I-R['fail_cost_1']-kc-bc-.01*Lm; return R
def scores(d,lam=.01,p=1.,back=0.,kp=1.,cell=None):
    """score at other prices; d is the table"""
    f=d.fail_cost_1*p if back==0 else d.fail_cost_1_half_back*p; return (d.income if cell is None else d['I '+cell])-f-d.keeper_cost*kp-d.broker_cost-lam*d.L
def frontier(d):
    k=[]
    for i,r in d.iterrows():
        if not ((d.income>=r.income)&(d.L<=r.L)&((d.income>r.income)|(d.L<r.L))).any(): k.append(i)
    return k
