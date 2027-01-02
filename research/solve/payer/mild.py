"""Is the 14% rejection made by my own harsh storm law? grand2's milder law, same pay"""
from d3b import *
for plan in(.14,.10):
    W=W3(plan); m0=[float(x.mean()*365) for x in W.H]; BD=W.bond(); no=np.random.default_rng(1).standard_normal(BD.shape,dtype=np.float32)*1e-4
    for t,kw in dict(grand2_law=dict(el=.0227,lam=.4),no_mark_or_tail=dict(el=.0227,lam=.4,cap=.25,mark=.5)).items():
        A,sc,i=cats(W.S,W.ev,W.S['f'],**kw); print(plan,t,'swing %.3f'%sc,np.round(i['q'],2)); C=A+lev(2.)
        go(W,'D3 '+t,W.H+[C,BD],np.array(m0+[.02,.2*gs]),plan=plan); go(W,'D3b '+t,W.H+[C,no],np.array(m0+[.02,0]),plan=plan)
        if plan==.14: go(W,'D3 pays 3 '+t,W.H+[A+lev(3.),BD],np.array(m0+[.03,.2*gs]),plan=plan)
