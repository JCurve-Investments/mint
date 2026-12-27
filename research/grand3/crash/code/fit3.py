"""Use in MINT: return, fall, Sharpe, five worst falls; 10% lies in dollars without interest; full, half and planning size. usage: fit3.py FILE:COLUMN[+FILE:COLUMN...] ..."""
from base import *
tb=pd.read_csv(DD+'DTB3.csv',parse_dates=[0],index_col=0,na_values='.').DTB3;M=pd.read_csv('/home/user/w/r/research/grand2/challenger/out/daily.csv',index_col=0,parse_dates=True)[['MINT','CORE']];M=M[:'2025-06-30'];tb=tb.reindex(M.index).ffill().bfill()/36525
def f(s): c=(1+s).cumprod();return dict(ret=100*(c.iloc[-1]**(365.25/len(s))-1),fall=100*(1-c/c.cummax()).max(),sharpe=(s-tb).mean()/s.std()*365.25**.5)
def falls(M):
    c=(1+M).cumprod();z=c/c.cummax()-1;ep=[]
    for _ in range(5): lo=z.idxmin();a=c[:lo].idxmax();rec=c[lo:][c[lo:]>=c[a]];b=rec.index[0] if len(rec) else c.index[-1];ep.append((a,lo));z[a:b]=0
    return ep
O={};ep=falls(M.MINT);b=f(M.MINT);print('MINT',{k:round(v,2) for k,v in b.items()},'falls',[(str(a.date()),str(l.date())) for a,l in ep]);O['MINT']=b;b2=f(M.CORE);O['CORE']=b2
for a in sys.argv[1:]:
    y=0
    for q in a.split('+'): fi,c=q.split(':');y=y+pd.read_csv(O3+fi,index_col=0,parse_dates=True)[c].reindex(M.index).fillna(0)
    y=y/len(a.split('+'))
    for sh in(1,.5):
        for idle in(1,0):
            z=sh*y-idle*.10*tb;s=M.MINT+z;q=f(s);q.update(points=36525*z.mean(),corr=y.corr(M.MINT),five=[round(100*z[i:j].sum(),2) for i,j in ep],crash_days=100*z[M.MINT<=M.MINT.quantile(.01)].sum(),d_ret=q['ret']-b['ret'],d_fall=q['fall']-b['fall'],d_sharpe=q['sharpe']-b['sharpe']);O[f'{a} x{sh} idle{idle}']=q;print(f"{a} x{sh} {'cash idle' if idle else 'cash earns T-bill rate'}: ret {q['ret']:.2f} ({q['d_ret']:+.2f}) fall {q['fall']:.2f} ({q['d_fall']:+.2f}) sharpe {q['sharpe']:.2f} ({q['d_sharpe']:+.2f}) link {q['corr']:.2f} five falls {q['five']} own points {q['points']:.2f}")
json.dump(O,open(O3+'fit.json','w'),indent=1,default=float)
