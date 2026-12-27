"""Corrections on the real past (used up). python3 -B past.py  -> out/past.csv. Errors: 91-day blocks, size solved again in every redrawn history."""
from run import *
calendar(RD); import run
D_=RD; X0=dict(mult=1.,late=0,bad=None,ev={},hurt=None)
def table(items,ref='6',starts=('2020-01-01','2015-10-01'),B=1000):
    out=[]
    for tag in('3%','real'):
        M=NS(**vars(REAL)) if tag=='3%' else eng.world('real'); X={}; c={}
        run.DT=len(D_)
        for k,(v,s) in items.items(): X[k]=one(M,X0,v,s,c)[0]
        for a in starts:
            on=(D_>=pd.Timestamp(a))&(D_<=pd.Timestamp('2025-06-26')); ir=M.ir[on]; ix=eng.cb(on.sum(),B,seed=11)
            for k in items:
                b=REFP.get(k,ref); x,y=X[k][on],X[b][on]
                def g(x,y,c): q=(y-c).std(-1)/(x-c).std(-1); q=q[...,None] if np.ndim(q) else q; return cagr(c+q*(x-c)-np.maximum(q-1,0)*.015/365)-cagr(y)
                e=g(x[ix],y[ix],ir[ix]) if k!=b else np.zeros(9); q=(y-ir).std()/(x-ir).std(); out.append(dict(funding=tag,start=a[:4],name=k,ret=cagr(x),fall=fall(x),swing=100*(x-ir).std()*365**.5,eq=g(x,y,ir),err=e.std(),fall_eq=fall(scaled(x,ir,q)),fall_ref=fall(y)))
    return pd.DataFrame(out)
REFP={'no reserve':'3'}
if __name__=='__main__':
    J=JOBS['level1']; T_=table(J); T_.to_csv('out/past.csv',index=False,float_format='%.3f'); pd.set_option('display.width',200,'display.max_rows',300); print(T_[T_.funding=='3%'].round(2).to_string())
