import sys,time; sys.dont_write_bytecode=True
from stats import *; import exam
def tab(w,m,n,h0=0):
    q=[]
    for h in range(h0,h0+n):
        o,x=exam.history(w,h,m); a=W0-200; q.append(st(o.r[a:].sum(1),o.g[a:],o.ses[a:],o.r[W0:].ravel())|{'funding %':100*x['fund'][420:].mean(),'crash book %/y':o.kd[W0:].mean()*36500})
    return pd.DataFrame(q)
if __name__=='__main__':
    n=int(sys.argv[1]); w=sys.argv[2]; z,f=real(); T={'real full':pd.Series(f),'lo':z.min(),'med':z.median(),'mean':z.mean(),'hi':z.max()}
    for m in exam.MECH: q=tab(w,m,n); T[m+' med']=q.median(); T[m+' mean']=q.mean()
    print(pd.DataFrame(T).reindex(q.columns).round(2).to_string())
