"""Tax sensitivities: position netting, lot choice, band, end-date, funding level."""
from a3_tax import *
O={}; PD=dict(pair=False,idle=1.); SF=S['spot fund, cheap gold fund']
def row(n,a,b,**c):
    x,y=run(case='vda',**a,**c),run(case='vda',**b,**c); u,v=run(**a,**c),run(**b,**c); O[n]=dict(pair=round(x['cagr'],2),dropped=round(y['cagr'],2),difference=round(y['cagr']-x['cagr'],2),pretax_pair=round(u['cagr'],2),pretax_dropped=round(v['cagr'],2)); print(n,O[n],flush=True)
row('one net contract (team)',{},PD); row('pair and trend in separate contracts',dict(sep=True),PD)
row('dearest coins sold first',dict(meth='hifo'),PD|dict(meth='hifo')); row('separate + dearest first',dict(sep=True,meth='hifo'),PD|dict(meth='hifo'))
for b in(.05,.2,.3,.5): row(f'pair resized at {int(100*b)}% off',dict(band=b),PD)
for r in(.125,.25): row(f'pair ratio {r/.5:.2f} of the half',dict(ratio=r),PD)
row('no sale at the end',dict(endtax=False),PD|dict(endtax=False)); row('no end sale, dearest first, 30% band',dict(endtax=False,meth='hifo',band=.3),PD|dict(endtax=False,meth='hifo'))
row('full Binance funding',dict(lowf=1.),PD|dict(lowf=1.)); row('cheap coin fee .15%',dict(cf=.0015),PD); row('double costs',dict(mult=2.),PD|dict(mult=2.))
for z in('2021-01-01','2022-01-01','2023-01-01','2024-01-01','2025-01-01'): row('ends '+z,dict(z=z),PD|dict(z=z))
for a in('2021-01-01','2022-01-01','2023-01-01'): row('starts '+a,dict(a=a),PD|dict(a=a))
put('tax_variants',O)
R={}
for n,s_ in S.items(): R[n]=[(a,z,round(run(case='vda',a=a,z=z,**s_)['cagr'],1)) for a,z in(('2020-01-01','2022-07-01'),('2022-07-01','2025-06-27'))]
print(R); put('tax_halves',R)
