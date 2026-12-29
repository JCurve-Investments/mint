"""python3 -B realism.py <histories a mechanism> [world,..]: real numbers to June 2025 against the bank. Price shape only."""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/exam4','/home/user/mint/research/playground/exam','/home/user/mint/research/academy']
from stats import *; import exam4
from exam4 import a0,REAL
def extra(b):
    """days since the 30-day signal came on: pace in the first ten days less pace later (yearly %), and lengths of signal spells"""
    c=np.r_[0,np.cumsum(b)]; n=len(b); i=np.arange(200,n); s=c[i]>c[i-30]; age=np.zeros(len(i)); k=0
    for j in range(len(i)): k=k+1 if s[j] else 0; age[j]=k
    y=b[200:]; f=lambda q:y[q].mean()*36500 if q.sum()>10 else np.nan; L=np.abs(np.array(zig(c[200:],np.log(4/3))+[np.nan])); L2=np.abs(np.array(zig(c[200:],5*y.std())+[np.nan]))
    v=lambda k:np.var(c[200+k:]-c[200:-k])/(k*y.var())
    return {'pace days 1-10':f((age>0)&(age<=10)),'pace days 11-40':f((age>10)&(age<=40)),'pace days 41+':f(age>40),'VR 7':v(7),'VR 90':v(90),'leg p10':np.nanpercentile(L2,10),'leg p50':np.nanpercentile(L2,50),'leg p90':np.nanpercentile(L2,90)}
def tab(w,m,n,h0=0):
    q=[]
    for h in range(h0,h0+n):
        o,x=exam4.history(w,h,m); a=W0-200; k=o.kd[W0:]; f=x['fund'][-1092:]; b=o.r[a:].sum(1); q.append(st(b,o.g[a:],o.ses[a:],o.r[W0:].ravel())|extra(b)|{'funding %':100*f.mean(),'crash book %/y':k.mean()*36500,'crash book worst day %':100*k.min()})
    return pd.DataFrame(q)
def realx():
    z,f=real(); b=hR.sum(1); a=max(RD.get_loc(pd.Timestamp('2016-01-31')),200); e=pd.DataFrame([extra(b[i-200:i+N3]) for i in range(a,len(b)-N3+1,45)]); k=REAL.kd[a0:]
    return pd.concat([z,e],axis=1),f|extra(b[a-200:])|{'funding %':13.,'crash book %/y':k.mean()*36500,'crash book worst day %':100*k.min()}
if __name__=='__main__':
    n=int(sys.argv[1]); W=sys.argv[2].split(',') if len(sys.argv)>2 else ['o1']; z,f=realx(); T={'real full':pd.Series(f),'lo':z.min(),'med':z.median(),'hi':z.max()}; A=[]
    for m in exam4.MECH: q=pd.concat([tab(w,m,n) for w in W]); T[m]=q.median(); A.append(q)
    q=pd.concat(A); T['all med']=q.median(); T['1in10']=q.quantile(.1); T['9in10']=q.quantile(.9); T['real mean']=z.mean(); T['mean']=q.mean()
    print(pd.DataFrame(T).reindex(q.columns).round(2).to_string())
