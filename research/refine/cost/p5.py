"""Part 5: the whole account, same bets, cheaper."""
from p1 import *
O={}; NM=["sure","planned","best","best_outside","best_kraken","simple","coins_tbills","broker"]; keep=lambda v,**q:k.VARIANTS[v]|q
def full5(L,R,c):
    o=dict(metrics=metrics(L.total,c),gain=36500*(L.total-R.total).mean(),se=se(L.total-R.total),on_exchange=100*L.exchange.mean(),on_exchange_max=100*L.exchange.max()); kv=L.total.std()/R.total.std(); big=scale(R.total.values,c.values,kv,.015); o["mint_same_vol_cagr"]=100*cagr(big); o["mint_same_vol_fall"]=100*mdd(big); o["fail_1pct_cost"]=o["on_exchange"]*.01; return o
for F in (.03,"actual"):
    M=real(F); c=mint(M); wb,wg=c["wb"],c["wg"]; cash=rf(M); R=k.ledger(M,wb,wg,"recorded")
    for n in ["recorded"]+NM:
        L=k.ledger(M,wb,wg,n); o=O[f"{F}/{n}"]={}
        for w,(s,e) in W.items(): o[w]=full5(L[s:e],R[s:e],cash[s:e])
        s,e=W["2020"]; o["years"]={int(y):[100*((1+a).prod()-1),100*((1+b).prod()-1)] for (y,a),(_,b) in zip(L.total[s:e].groupby(L[s:e].index.year),R.total[s:e].groupby(L[s:e].index.year))}
        D2,R2=k.ledger(M,wb,wg,keep(n,mult=2.)),k.ledger(M,wb,wg,dict(mult=2.)); wl=np.r_[0,wb[:-1]]; D3,R3=k.ledger(M,wl,wg,n),k.ledger(M,wl,wg,"recorded")
        for q,(a,b) in dict(double_cost=(D2,R2),late_6h=(D3,R3)).items(): o[q]={w:dict(gain=36500*(a.total-b.total)[s:e].mean(),se=se((a.total-b.total)[s:e]),cagr=100*cagr(a.total[s:e]),base=100*cagr(b.total[s:e]),fall=100*mdd(a.total[s:e])) for w,(s,e) in W.items()}
        z=o["2020"]; q=o["2022"]; print(f"{F} {n:12s} 2020 {z['metrics']['cagr']:.2f} fall {z['metrics']['maxdd']:.2f} vol {z['metrics']['vol']:.2f} Sh {z['metrics']['sharpe']:.2f} gain {z['gain']:+.2f}({z['se']:.2f}) MINTsamevol {z['mint_same_vol_cagr']:.2f}/{z['mint_same_vol_fall']:.2f} | 2022 {q['metrics']['cagr']:.2f} fall {q['metrics']['maxdd']:.2f} {q['gain']:+.2f}({q['se']:.2f}) | 2015 {o['2015']['metrics']['cagr']:.2f} {o['2015']['gain']:+.2f}({o['2015']['se']:.2f}) fall {o['2015']['metrics']['maxdd']:.2f}| x2 {o['double_cost']['2020']['gain']:+.2f}/{o['double_cost']['2022']['gain']:+.2f} | late {o['late_6h']['2020']['gain']:+.2f} | exch {z['on_exchange']:.0f}/{z['on_exchange_max']:.0f}")
    # step by step, no double counting: gold, reset zone (cost saved | price luck), pair charged for real, coins as collateral
    steps=[("recorded",{}),("gold fund",dict(gold_side=.0005,gold_vol_slip=0.,gold_fee=.001)),("reset zone",dict(reset=.02)),("pair's own trades at Binance fees",dict(venue="binance")),("coins as collateral",dict(pair_margin=.025))]; v={}; prev=R; O[f"{F}/steps"]={}
    for nm,st in steps:
        v|=st; L=k.ledger(M,wb,wg,dict(v)); 
        if nm!="recorded": O[f"{F}/steps"][nm]={w:dict(gain=36500*(L.total-prev.total)[s:e].mean(),se=se((L.total-prev.total)[s:e]),price=36500*((L.btc+L.gold)-(prev.btc+prev.gold))[s:e].mean()) for w,(s,e) in W.items()}; print("  +",nm,clean({w:list(z.values()) for w,z in O[f"{F}/steps"][nm].items()}))
        prev=L
# account sizes: gold orders at .02% spread + the broker's minimum, with and without the reset zone
M=real(.03); c=mint(M); wb,wg=c["wb"],c["wg"]; s,e=W["2020"]
for rs in (0.,.02):
    L=k.ledger(M,wb,wg,dict(gold_side=1e-4,gold_vol_slip=0.,reset=rs))[s:e]; t=L.gold_cost.values/1e-4; t=t[t>1e-7]; y=len(L)/365
    for A in (10000,50000,250000):
        for m_ in (.35,1.): z=np.minimum(np.maximum(m_/(t*A),0),.01); O[f"size {A} reset {rs} min ${m_}"]=100*(t*(.0002+z)).sum()/y
    b=L.btc_traded.values; O[f"btc orders reset {rs}"]=dict(n=float((b>1e-7).sum()/y),median_share=float(np.median(b[b>1e-7])))
print(clean({q:z for q,z in O.items() if q.startswith("size") or q.startswith("btc orders")}))
# made-up histories: 200 random walks without trend; planted saving and none
rng=np.random.default_rng(5); Z={n:[] for n in ("planted","planted_expected","none","zone_total","zone_cost")}
for j in range(200):
    n=1500; p6=30000*np.exp(np.cumsum(np.r_[0,rng.standard_t(5,4*n)*.6/1460**.5/1.29-.5*.36/1460])); dy=pd.date_range("2018-01-01",periods=n); dec=dy.dayofweek<5; pg=1500*np.exp(np.cumsum(np.where(dec,rng.normal(0,.0095,n),0))); X=make(p6,pd.date_range("2018-01-01",periods=4*n+1,freq="6h"),pg,dec,np.full(n,.03/365),.03,"made"); q=mint(X)
    A=k.ledger(X,q["wb"],q["wg"],"recorded"); B=k.ledger(X,q["wb"],q["wg"],dict(gold_side=.0012)); C=k.ledger(X,q["wb"],q["wg"],{}); E_=k.ledger(X,q["wb"],q["wg"],dict(reset=.02)); sg=np.nan_to_num(gold_vol(X),nan=.01)
    Z["planted"].append((B.total-A.total).mean()*36500); Z["planted_expected"].append((A.gold_cost/(.0032+.02*sg)*.002).mean()*36500); Z["none"].append((C.total-A.total).mean()*36500); Z["zone_total"].append((E_.total-A.total).mean()*36500); Z["zone_cost"].append((A.btc_cost+A.gold_cost-E_.btc_cost-E_.gold_cost).mean()*36500)
O["made_up"]={a:[float(np.mean(b)),float(np.std(b)/len(b)**.5)] for a,b in Z.items()}; print(clean(O["made_up"]))
# later prices changed: earlier account must not move
M=real("actual"); c=mint(M); r0=k.cheaper(M,c["wb"],c["wg"],"planned"); X=real("actual"); h=3000; X.p6=X.p6.copy(); X.pg=X.pg.copy(); X.fund=X.fund.copy(); X.p6[4*h:]*=1.5; X.pg[h:]*=.8; X.fund[h:]=.5; X.r6=np.diff(X.p6)/X.p6[:-1]; q=mint(X); 
pd0=gold_hold(M); r1=k.cheaper(X,q["wb"],q["wg"],"planned"); d=(r1-r0).abs(); O["lookahead_first_change"]=str(d[d>1e-12].index[0].date()); print("prices changed from",M.days[h].date(),"returns first differ",O["lookahead_first_change"])
L=k.ledger(real(.03),wb,wg,"best_outside")[W["2020"][0]:W["2020"][1]]; O["pair_resize_days_a_year"]=float((L.pair_traded>1e-6).sum()/len(L)*365); print("pair resize days a year",O["pair_resize_days_a_year"])
json.dump(clean(O),open(f"{OUT}/p5.json","w"))
