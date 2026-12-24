"""Are the two undocumented brake rules really worth +1.8 and +.8? All 16 orders of the readings."""
from core_a import *
import itertools
H,g,T=prices(),gold(),bills(); R={}
for log,nb,ng,ha in itertools.product((1,0),repeat=4):
    WB=btc_weights(H,log=bool(log),netbrake=bool(nb),halfafter=bool(ha)); WG,dv=gold_weights(g,start='2001-08-01',log=bool(log),T=T,netbrake=bool(ng),halfafter=bool(ha)); R[log,nb,ng,ha]=st(account(H,g,T,WB,WG,dv).r); print(('log' if log else 'simple'),'netB' if nb else '-','netG' if ng else '-','after' if ha else 'before',R[log,nb,ng,ha])
f=lambda a,b:round(R[a]['cagr']-R[b]['cagr'],2)
both=[f((l,0,0,h),(l,1,1,h)) for l in (1,0) for h in (1,0)]; cap=[f((l,n,n,0),(l,n,n,1)) for l in (1,0) for n in (1,0)]
o=dict(price_only_effect_in_4_orders=both,halve_before_cap_effect_in_4_orders=cap,both=[f((l,0,0,0),(l,1,1,1)) for l in (1,0)],documents_only_log=R[1,1,1,1],documents_only_simple=R[0,1,1,1]); print(o); put('brake_rules',o)
