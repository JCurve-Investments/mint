"""Part 2: resets, the .20 band, netting."""
from p1 import *
O={}
M=real(.03); c=mint(M); wb,wg=c["wb"],c["wg"]; T=lambda k_,V,g=10.4:(1.5*k_*V/g)**(1/3)
GR=dict(gold_side=.0005,gold_vol_slip=0.)
def cmp(L,R): 
    d=L.total-R.total; pc=(R.btc_cost+R.gold_cost)-(L.btc_cost+L.gold_cost); pr=(L.btc+L.gold)-(R.btc+R.gold); return dict(gain=36500*d.mean(),se=se(d),cost_saved=36500*pc.mean(),cost_se=se(pc),price=36500*pr.mean(),price_se=se(pr),other=36500*(d-pc-pr).mean(),gap_vol=100*d.std()*365**.5,fall=100*mdd(L.total),vol=100*L.total.std()*365**.5,vol0=100*R.total.std()*365**.5)
V=dict(daily=dict(),weekly=dict(cal=7),monthly=dict(cal=30),z005=dict(reset=.005),z01=dict(reset=.01),z02=dict(reset=.02),z03=dict(reset=.03),z05=dict(reset=.05),z02edge=dict(reset=.02,edge=True))
for gn,gg in (("recorded gold cost",{}),("real gold cost",GR)):
    R=k.ledger(M,wb,wg,gg)
    for n,v in V.items():
        L=k.ledger(M,wb,wg,gg|v); o=O[f"{gn}/{n}"]={w:cmp(L[s:e],R[s:e]) for w,(s,e) in W.items()}
        print(gn,f"{n:8s}",*[f"{w}: gain {z['gain']:+.2f}({z['se']:.2f}) cost {z['cost_saved']:+.3f}({z['cost_se']:.3f}) price {z['price']:+.2f}({z['price_se']:.2f}) gapvol {z['gap_vol']:.2f} vol {z['vol']:.2f}/{z['vol0']:.2f} fall {z['fall']:.2f} |" for w,z in o.items() if w!="2015"])
# netting between the four books
B=M.books; S=np.repeat(M.days>=pd.Timestamp("2020-01-01"),4); y=S.sum()/1460; gross=.5*np.abs(np.diff(B,axis=1,prepend=0)).sum(0)/4; dn=np.diff(wb,prepend=0)*.5; net=np.abs(dn)
def win(n): x=dn[S]; m=len(x)//n*n; return np.abs(x[:m].reshape(-1,n).sum(1)).sum()/y
O["netting"]=dict(gross=gross[S].sum()/y,at_once=net[S].sum()/y,within_24h=win(4),within_48h=win(8),orders_a_year=float((net[S]>0).sum()/y),mean_order=float(net[S][net[S]>0].mean())); print(clean(O["netting"]))
# the .20 band by theory: V from MINT's own wished size (per book, share of the half) while the trend stays on
sg=btc_sig(M); want=np.minimum(np.minimum(.4/(btc_vol(M)*365**.5),1),.85); d=want[4:]-want[:-4]; on=(sg[4:]>0)&(sg[:-4]>0)&S[4:]; Vb=np.nanvar(d[on])*365; s2=np.nanmean(btc_vol(M)[S]**2)*365
# loss of a gap g in one half: .5*gamma*s2*(.5*g)^2; cost .5*k*|dg|  ->  width^3 = 1.5*k*V/(gamma*.5*s2)
cb=.0008+.02*np.nanmean(btc_vol(M)[S]); zb=(1.5*cb*Vb/(10.4*.5*s2))**(1/3); O["band_theory"]=dict(V=Vb,k=cb,vol=s2**.5,best_half_width=zb); print(clean(O["band_theory"]))
R=k.ledger(M,wb,wg,"recorded")
for b in (.05,.1,.15,.2,.25,.3,.4):
    L=k.ledger(M,btc_hold(M,band=b),wg,"recorded"); o=O[f"band{b}"]={w:cmp(L[s:e],R[s:e]) for w,(s,e) in W.items()}; print("band",b,*[f"{w}: gain {z['gain']:+.2f}({z['se']:.2f}) cost {z['cost_saved']:+.3f} price {z['price']:+.2f}({z['price_se']:.2f}) gapvol {z['gap_vol']:.2f}|" for w,z in o.items()])
json.dump(clean(O),open(f"{OUT}/p2.json","w"))
