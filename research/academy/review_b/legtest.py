"""Test of 'the clones live on rebound legs of 1-2 months'. Same falls and rebounds (sizes, gaps) but the legs' length is stretched.
Both price bases: training generators 1,2 and hidden mechanism A,D. 24 histories each. Gain at equal swing against version 6."""
import sys; sys.dont_write_bytecode=True
sys.path[:0]=['/home/user/mint/research/academy','/home/user/mint/research/academy/hidden_bank']
import run; from run import *; import worlds,bank; _evo=run._evo
from gen import W0,LT
V={'GC':FROZEN['GC'],'G1':('6',_evo(1)),'G3':('6',_evo(3)),'N2':FROZEN['N2'],'look 19 only':('6',dict(look=19)),'GC, look 30':('6',FROZEN['GC'][1]|dict(look=30))}
JB={'t':{'6':('6',{})}|V}; F=worlds.force
def shape(o,r,fall,reb):
    """one fall of 35-55% over `fall` days (x .75-1.25), back over `reb` days, pause 40-80 flat"""
    t=W0
    while t<LT-20:
        f=np.log(1-r.uniform(.35,.55)); n=int(fall*r.uniform(.75,1.25)); m=int(reb*r.uniform(.75,1.25)); k=int(r.integers(40,80))
        for L,x in((n,f),(m,-f),(k,0.)):
            e=min(t+L,LT)
            if e>t: F(o,t,e,x*(e-t)/L)
            t=e
def mk(fall,reb):
    def f(w,g,h):
        x=dict(fund=np.full(DT,.03),mult=1.,late=0,bad=None,ev={},hurt=None); r=np.random.default_rng([77,g,h]); o=worlds.GEN[g](np.random.default_rng([7788,g,h])) if g<3 else bank.raw(np.random.default_rng([7788,g,h]),'AD'[g-3])
        if g>2: o.kd=o.kd*0. if hasattr(o,'kd') else np.zeros(LT); o.km=np.zeros(LT); o.glow=np.zeros(LT)
        if fall: shape(o,r,fall,reb)
        return finish(o,x),x
    return f
O=[]
for fall,reb in((0,0),(20,20),(45,45),(90,90),(150,150),(250,250),(45,90),(45,200),(200,45)):
    for g in(1,2,3,4): O+=[dict(fall=fall,reb=reb,g=g)|q for q in world(mk(fall,reb),'x',g,int(sys.argv[1]),'t',jobs=JB)]
D=pd.DataFrame(O); D['name']=D.name.astype(str); D.to_csv('legtest.csv',index=False,float_format='%.4g'); D=D[D.name!='6']
P=lambda q,v='eq':q.pivot_table(index=['fall','reb'],columns='name',values=v,sort=False).round(2).to_string()
print('training generators\n',P(D[D.g<3])); print('hidden mechanisms\n',P(D[D.g>2])); D['e2']=D.eq_err**2; print('error of a cell mean, all four\n',(D.pivot_table(index=['fall','reb'],columns='name',values='e2',sort=False,aggfunc='sum')**.5/4).round(2).to_string())
