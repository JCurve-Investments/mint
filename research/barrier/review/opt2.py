"""Which share off the index makes the index formula earn what the real book earned? Paired difference. Quote checks."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from optscore import *
K0=X.V; rv=X.rv
def D(s=0,c=0):
    k=(K0*(1-s)-c); return np.maximum((k*k-rv**2)/(2*k),-1.5*k)/(1.5*k)
for g in('in','all'):
    for p in(P[1],('2008-01-01','2025-06-30')):
        for tgt in('A','B'):
            a=sc(tgt,g,*p)[0]; xs=np.arange(0,.25,.005); v=[]
            for s in xs: X['t']=D(s); v.append(sc('t',g,*p)[0])
            cs=np.arange(0,.06,.0025); w=[]
            for c in cs: X['t']=D(0,c); w.append(sc('t',g,*p)[0])
            f=lambda y,z:float(np.interp(-y,-np.array(z[0]),z[1]))
            X['t']=D(.138); print(g,p[0][:4],tgt,'%.2f'%a,'share that matches %.3f (zero income at %.3f), points that match %.2f (zero %.2f); formula at 13.8%% off: %+.2f'%(f(a,(v,xs)),f(0,(v,xs)),100*f(a,(w,cs)),100*f(0,(w,cs)),sc('t',g,*p)[0]))
k=sc('A','in',*P[1])[2]/sc('D1w','in',*P[1])[2]; X['dif']=X.D1w*k-X.A; print('index less real, same swing, same days %+.2f (%.2f)'%sc('dif','in',*P[1])[:2]); X['dif']=X.D1w-X.A; print(' own units %+.2f (%.2f)'%sc('dif','in',*P[1])[:2])
print('loss autumn 2008 (21 entry days)',(X.A.where(X.gate,0).groupby([X.d,X.mkt]).first().unstack().mean(axis=1)*2/21).rolling(21).sum().min())
for t,g in X.groupby('mkt'):
    g=g.set_index('d'); dv=g.va.diff(); dV=g.V.diff(); print(t,'daily change link ATM vol with index by year',{y:round(z.corr(dV.loc[z.index]),2) for y,z in dv.groupby(dv.index.year)})
for t in('spy','iwm'):
    for y in(2008,2012,2018,2024):
        q=pd.read_parquet(f'/tmp/opt/{t}.{y}.ok'); print(t,y,'crossed %.4f zero bid %.3f'%((q.bid>q.ask).mean(),(q.bid<=0).mean()),'days',q.date.nunique())
g=pd.read_csv('/tmp/opt/f/GVZCLS.csv'); g=pd.to_numeric(g.iloc[:,1],errors='coerce').dropna(); print('GVZ median',g.median())
