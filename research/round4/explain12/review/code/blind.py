from c import *
rng=np.random.default_rng(1); n=400000
def f(sb=1.04,eb=.38,sg=.40,eg=.25,ir=.03,ei=.01,vb=13.0,vg=4.8,ev=.10,base=.0062,q=False):
    k=np.exp(ev*rng.standard_normal(n)); r=np.maximum(ir+ei*rng.standard_normal(n),0); a=base*100+50*r+(sb+eb*rng.standard_normal(n))*vb*k+(sg+eg*rng.standard_normal(n))*vg; s2=((vb*k)**2+vg**2+2*.08*vb*k*vg)/1e4; g=100*np.expm1(a/100-s2/2); return g
# base = collateral income in the record not tied to T-bills: arith 1.53 less half of the 1.82% bill rate
g=f(); o=dict(mean=g.mean(),median=np.median(g),q=np.quantile(g,[.05,.1,.25,.75,.9,.95]).round(1).tolist(),**{f'P>{x}':(g>x).mean() for x in(0,12,14.5,20,26.6)})
o['one at a time (median)']={k:round(float(np.median(f(**v))),1) for k,v in {'btc S own .10 off 1.55':dict(sb=1.55),'btc S .75':dict(sb=.75),'btc S 1.3':dict(sb=1.3),'gold .58':dict(sg=.58),'gold .24':dict(sg=.24),'bill 2':dict(ir=.018),'bill 4.3':dict(ir=.0405),'btc vol 11':dict(vb=11)}.items()}
json.dump(pl(o),open(RV+'blind_forecast.json','w'),indent=1); print(json.dumps(pl(o),indent=1))
