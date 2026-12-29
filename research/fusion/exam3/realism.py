"""python3 -B realism.py <histories a mechanism> [world,..]: real numbers before July 2025 against the bank"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/playground/exam','/home/user/mint/research/academy']
from stats import *; import exam3
from exam3 import a0,REAL
def tab(w,m,n,h0=0):
    q=[]
    for h in range(h0,h0+n):
        o,x=exam3.history(w,h,m); a=W0-200; k=o.kd[W0:]; f=x['fund'][-1092:]; q.append(st(o.r[a:].sum(1),o.g[a:],o.ses[a:],o.r[W0:].ravel())|{'funding %':100*f.mean(),'crash book %/y':k.mean()*36500,'crash book worst day %':100*k.min()})
    return pd.DataFrame(q)
def whole(m,n):
    """the same mechanism run for as long as the whole real time"""
    q=[]; L=3250
    for h in range(n): r=exam3.GEN[m](np.random.default_rng([5,h,ord(m)]),L)[0].copy(); exam3.limits(r,np.zeros(L,bool),exam3.HUP,exam3.HDN,*exam3.caps(np.random.default_rng(h),L)); q.append(st(r.sum(1),np.random.randn(L),np.ones(L,bool)))
    q=pd.DataFrame(q).median(); return q[['swing %','kurtosis','memory 1-20','memory 40-60']]
if __name__=='__main__':
    n=int(sys.argv[1]); W=sys.argv[2].split(',') if len(sys.argv)>2 else ['o1']; z,f=real(); k=REAL.kd[a0:]; f|={'funding %':13.,'crash book %/y':k.mean()*36500,'crash book worst day %':100*k.min()}; T={'real full':pd.Series(f),'lo':z.min(),'med':z.median(),'hi':z.max()}
    A=[]
    for m in exam3.MECH: q=pd.concat([tab(w,m,n) for w in W]); T[m]=q.median(); A.append(q)
    q=pd.concat(A); T['all med']=q.median(); T['1in10']=q.quantile(.1); T['9in10']=q.quantile(.9); T['mean']=q.mean()
    print(pd.DataFrame(T).reindex(q.columns).round(2).to_string()); print(pd.DataFrame({m:whole(m,30) for m in exam3.MECH}).round(2).to_string())
