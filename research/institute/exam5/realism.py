"""python3 -B realism.py <histories a mechanism> [world,..]: real numbers to June 2025 against the bank. Shape of prices only; no trading version."""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/exam5','/home/user/mint/research/playground/exam','/home/user/mint/research/academy']
from stats import *; import exam5
from exam5 import RD
DROPC=['pace on %','pace off %','on above 200 %','on under 200 %','trend Sharpe']
def gold(g,s,days=365.):
    """g by calendar day with 200 warm-up days before; sessions s. Entries: 50-day average rises over the 200-day one (calendar days, as the engine sees them)"""
    c=np.cumsum(g); q=np.r_[0,np.cumsum(c)]; i=np.arange(199,len(g)); on=(q[i+1]-q[i-49])/50>(q[i+1]-q[i-199])/200; y=g[200:][s[200:]]; e=np.cumsum(y); u=np.minimum(np.abs(y),.06); ac=lambda q,k:np.corrcoef(q[:-k],q[k:])[0,1]; v=lambda k:np.var(e[k:]-e[:-k])/(k*y.var()); L=np.abs(np.array(zig(e,6*y.std())+[np.nan])); hi=pd.Series(e).rolling(60).max().values; new=e>=hi; k=np.flatnonzero(new[60:]&~new[59:-1])+60; k=k[k<len(e)-20]
    return {'g swing %':100*y.std()*252**.5,'g kurtosis':((y-y.mean())**4).mean()/y.var()**2-3,'g worst day %':100*y.min(),'g best day %':100*y.max(),'g memory 1-20':np.mean([ac(u,j) for j in range(1,21)]),'g memory 40-60':np.mean([ac(u,j) for j in range(40,61,2)]),'g VR 21':v(21),'g VR 63':v(63),'g VR 126':v(126),'g entries a year':(on[1:]&~on[:-1]).sum()/len(g[200:])*365,'g signal on %':100*on.mean(),'g leg p50':np.nanmedian(L),'g leg p90':np.nanpercentile(L,90),'g 60-session highs lost within 20 %':100*np.mean([e[j:j+20].min()<e[j]-1.5*y.std()*2 for j in k]) if len(k) else np.nan}
def extra(b):
    y=b[200:]; c=np.r_[0,np.cumsum(b)]; v=lambda k:np.var(c[200+k:]-c[200:-k])/(k*y.var()); L=np.abs(np.array(zig(c[200:],5*y.std())+[np.nan])); w=c[200:]; dd=1-np.exp(w-np.maximum.accumulate(w)); s7=pd.Series(y).rolling(20).std().dropna().values
    return {'VR 7':v(7),'VR 90':v(90),'leg p10':np.nanpercentile(L,10),'leg p50':np.nanpercentile(L,50),'leg p90':np.nanpercentile(L,90),'deepest fall of price %':100*dd.max(),'20-day swing, 9in10 / 1in10':np.percentile(s7,90)/np.percentile(s7,10)}
def cut(d): return {k:v for k,v in d.items() if k not in DROPC}
def one(o): a=W0-200; b=o.r[a:].sum(1); return cut(st(b,o.g[a:],o.ses[a:],o.r[W0:].ravel()))|extra(b)|gold(o.g[a:],o.ses[a:])
def tab(w,m,n,h0=0): return pd.DataFrame([one(exam5.history(w,h,m)[0]) for h in range(h0,h0+n)])
def realx():
    b=hR.sum(1); f=lambda i,j:cut(st(b[i-200:j],hG[i-200:j],hS[i-200:j],hR[i:j].ravel()))|extra(b[i-200:j])|gold(hG[i-200:j],hS[i-200:j]); assert RD[-1]<pd.Timestamp('2025-07-01'); return pd.DataFrame([f(i,i+N3) for i in range(200,len(b)-N3+1,45)]),f(200,len(b))
if __name__=='__main__':
    n=int(sys.argv[1]); W=sys.argv[2].split(',') if len(sys.argv)>2 else ['o1']; z,f=realx(); T={'real full':pd.Series(f),'lo':z.min(),'med':z.median(),'hi':z.max()}; A=[]
    for m in exam5.MECH: q=pd.concat([tab(w,m,n) for w in W]); T[m]=q.median(); A.append(q)
    q=pd.concat(A); T['all med']=q.median(); T['1in10']=q.quantile(.1); T['9in10']=q.quantile(.9); pd.set_option('display.width',200); print(pd.DataFrame(T).reindex(q.columns).round(2).to_string())
