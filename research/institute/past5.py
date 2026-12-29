"""python3 -B past5.py <set>: used-up past; candidate against E1 made smaller to the same swing and same worst fall (all, only Bitcoin); six order-hour shifts; block errors"""
import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
from rules5 import *; import cyc5
sys.path.insert(0,'/home/user/mint/research/fusion'); import past4 as P4
X=P4.X
def go(N,years=('2015-10-01','2020-01-01')):
    O=[]
    for s in range(6):
        M=P4.world(s); sh={}; R={n:acc5(M,X,c,sh) for n,c in N.items()}
        for a in years:
            on=P4.win(a); ir=M.ir[on]; e=R['E1'][0][on]
            for n,(r,l,z) in R.items():
                x=r[on]; w,u=P4.eq(x,e,ir); f=float(fall(x)); o=dict(shift=s,start=a[:4],name=n,ret=float(cagr(x)),fall=f,sw=float(cagr(x)-cagr(w)),same=float(cagr(x)-P4.same_fall(e,ir,f)),cost=z['cost'],infall=tidy(x,l[on],ir,z)['infall'])
                if s==0: ix=eng.cb(on.sum(),1500,seed=5); o['err']=float((cagr(x[ix])-cagr(w[ix])).std())
                O.append(o)
    return pd.DataFrame(O)
if __name__=='__main__':
    N={k:v for k,v in cyc5.SETS[sys.argv[1]].items() if k[:3] not in('E1k','E1b','E1g')}; T=go(N); T.to_csv(f'out_past_{sys.argv[1]}.csv',index=False,float_format='%.3f'); G=T.groupby(['start','name'],sort=False); pd.set_option('display.width',220)
    A=T[T['shift']==0].set_index(['start','name'])[['ret','fall','infall','cost','sw','err']].add_suffix('0'); A['ret6']=G.ret.mean(); A['fall6']=G.fall.mean(); A['sw6']=G.sw.mean(); A['swmin']=G.sw.min(); A['swmax']=G.sw.max(); A['same6']=G.same.mean(); print(A.round(2).to_string())
