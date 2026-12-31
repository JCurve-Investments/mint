import sys; part=sys.argv[1]; from i1 import *
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','o','c','adj','kind','role']); y['date']=pd.to_datetime(y.date).astype('datetime64[ns]'); y=y[y.date<END]
if part=='dev': print(y.groupby(['kind','role']).m.nunique())
F={}
for s in('GLD','SLV','GDX'): z=px(s); F[s]=z.rename(columns=dict(open='o',close='c'))[['o','c','adj']]
for s,q in y[(y.kind=='other')&~y.m.str.contains(r'[=^]|DX-Y')].groupby('m'):
    if s not in F and q.date.min()<pd.Timestamp('2012-01-01') and (q.o==q.c).mean()<.1: F[s]=q.set_index('date')[['o','c','adj']]
N={};D={}
for s,q in F.items(): q=q[~q.index.duplicated()].dropna(); q=q[(q>0).all(axis=1)]; dd=np.log(q.c/q.o); t=np.log(q.adj).diff(); N[s]=(t-dd).clip(-.3,.3); D[s]=dd.clip(-.3,.3)
def L(u,yv,H): d=sel(pd.DataFrame(dict(u=u,y=yv)).dropna()); fn=lambda d:rc(d.u,d.y); return f'{fn(d):+.3f} ({boot(fn,d,H,400):.3f})'
fw=lambda x,H,lag=1: x.rolling(H).sum().shift(-H-lag)
yrs=lambda x: sel(x).mean()*25200
for s in('GLD','SLV','GDX'):
    n,d=N[s],D[s]; t=n+d; print(s,'pace night %.1f day %.1f points a year; swings %.1f %.1f'%(yrs(n),yrs(d),sel(n).std()*1587,sel(d).std()*1587),'errors',round(sel(n).std()*1587/(len(sel(n))/252)**.5,1),round(sel(d).std()*1587/(len(sel(d))/252)**.5,1))
    for w in(20,60,120):
        a,b=n.rolling(w).sum(),d.rolling(w).sum(); print('  w',w,'night-day -> 5',L(a-b,fw(t,5),5),'-> 20',L(a-b,fw(t,20),20),'| day later',L(a-b,fw(t,20,2),20) if w==20 else '','| persistence night',L(a,fw(n,w),20),'day',L(b,fw(d,w),20))
    a,b=n.rolling(20).sum(),d.rolling(20).sum(); print('  up 20d made at night vs by day, next 20: ',end=''); u=sel(pd.DataFrame(dict(a=a,b=b,y=fw(t,20))).dropna()); q=u[u.a+u.b>0]; fn=lambda q:100*(q.y[q.a>q.b].mean()-q.y[q.a<=q.b].mean()); print('%.2f%% (%.2f)'%(fn(q),boot(fn,q,20,400)))
    T=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; tb=pd.to_numeric(T,errors='coerce').reindex(n.index,method='ffill').fillna(3 if part=='dev' else 0)/25200
    f_=(n.rolling(120).sum()>d.rolling(120).sum()).shift(1).fillna(False)
    sr=lambda x:sel(x).mean()/sel(x).std()*252**.5
    for k in(0,.0001,.0002,.0004): print('   cost %.4f Sharpe: hold %.2f night %.2f day %.2f better-of-120 %.2f'%(k,sr(t-tb),sr(n-tb*.7-2*k),sr(d-2*k),sr(pd.Series(np.where(f_,n-tb*.7,d),n.index)-2*k)),'pace better-of',round(yrs(pd.Series(np.where(f_,n-tb*.7,d),n.index)-2*k),1))
# panel: z-scored clue times z-scored outcome each day, averaged
for w,H in((20,5),(20,20),(60,20),(120,20)):
  for nm in('night-day->total','night->night','day->day'):
    M=[];ps=[]
    for s in F:
        n,d=N[s],D[s]; a,b=n.rolling(w).sum(),d.rolling(w).sum(); u,v=dict(zip(('night-day->total','night->night','day->day'),((a-b,fw(n+d,H)),(a,fw(n,H)),(b,fw(d,H)))))[nm]
        q=sel(pd.DataFrame(dict(u=u,y=v)).dropna()); 
        if len(q)<500: continue
        z=lambda x:(rankdata(x)-(len(x)+1)/2)/(len(x)/12**.5); M.append(pd.Series(z(q.u)*z(q.y),q.index,name=s)); ps.append(M[-1].mean())
    M=pd.concat(M,axis=1).mean(axis=1); m_=M.groupby(M.index.to_period('M')).mean(); g=m_.groupby(np.arange(len(m_))//3).mean(); print('panel',len(ps),w,H,nm,'%+.3f (%.3f) share of funds above 0 %.2f'%(M.mean(),g.std()/len(g)**.5,np.mean(np.array(ps)>0)))
print('panel pace night/day',round(np.mean([yrs(N[s]) for s in F]),1),round(np.mean([yrs(D[s]) for s in F]),1),'night ahead in',round(np.mean([yrs(N[s])>yrs(D[s]) for s in F]),2))
