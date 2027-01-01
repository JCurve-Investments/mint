"""Reruns: (1) common decay of trend; (2) small incomes judged as a clue (alpha beside MINT), not as MINT against MINT; (3) funding income: reward and break-even failure rate."""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/six/c3/crowd']
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
import lib as cr
def boot(x,f,B=60,n=2000,seed=3):
    g=np.random.default_rng(seed); T=len(x); k=T//B+1; s=g.integers(0,T-B,(n,k)); i=(s[:,:,None]+np.arange(B)).reshape(n,-1)[:,:T]; return np.array([f(x[j]) for j in i])
SR=lambda a,p=252: a.mean(0)/a.std(0)*p**.5
net,T,pnl,G=cr.own(); net=net.dropna(); net=net[net.ne(0).cumsum()>0]; print('1. futures trend, net, my copy of c3 crowd/own():',net.index[0].date(),net.index[-1].date())
for a,b in(('2001','2008'),('2009','2014'),('2015','2019'),('2020','2025'),('2001','2025'),('2009','2025')): x=net[a:b].values; print('  ',a,b,'reward %.2f (%.2f)'%(SR(x),boot(x,SR).std()))
a,b=net[:'2008'].values,net['2009':].values; d=SR(a)-SR(b); e=np.hypot(boot(a,SR).std(),boot(b,SR).std()); print('   fall of the COMMON reward after 2008: %.2f (%.2f); a fall of .5 could be seen with power %.0f%%'%(d,e,100*(np.random.default_rng(1).standard_normal(100000)+.5/e>1.96).mean()))
y=net.groupby(net.index.year).apply(lambda v:SR(v.values)); print('   by year',y.round(1).to_dict())
exec(open('/home/user/mint/research/barrier/devil/power.py').read().split("print('A.")[0].split("P=lambda")[1].join(["P=lambda",""]))
z=pd.concat([xm.rename('m'),net.rename('t')],axis=1).loc['2015-10':'2025-06'].fillna(0)
def alpha(M,Y):
    X=np.c_[np.ones(len(M)),M]; q=np.linalg.lstsq(X,Y,rcond=None)[0]; r=Y-X@q; return q[0]*365/(r.std()*365**.5)
v=z.values; f=lambda w: alpha(w[:,0],w[:,1]); print('   its own reward beside MINT since Oct 2015 (appraisal) %.2f (%.2f), link %.2f'%(f(v),boot(v,f).std(),z.corr().iloc[0,1]))
print('\n2. small incomes beside MINT'); sys.path.insert(0,'/home/user/mint/research/six/years')
import importlib.util as iu; s=iu.spec_from_file_location('yl','/home/user/mint/research/six/years/lib.py'); L=iu.module_from_spec(s); s.loader.exec_module(L); X=L.load(); m=.5*X.g_btc+.5*X.g_gold; m=m-m.mean()*0
names=[c for c in('dips','carry','breadth','monthend','cat','merger','float','crash') if c in X]; U=X[names]; act=U.ne(0).mean().round(2).to_dict()
for c in names:
    w=np.c_[m.values,U[c].values]; print('   %-9s reward beside MINT %.2f (%.2f)'%(c,f(w),boot(w,f).std()),'days acting',act[c])
U=U.drop(columns='crash'); names=list(U); Q=(U/U.std()).mean(axis=1)
for lab,a,b in(('all','2015-10','2025-06'),('2020 on','2020','2025-06')):
    w=np.c_[m[a:b].values,Q[a:b].values]; o=f(w); e=boot(w,f).std(); k=o*.36; print('   equal-swing basket of %d, %s: reward %.2f (%.2f); after the ledger shrink .36: %.2f -> MINT ratio .85 to %.2f'%(len(names),lab,o,e,k,(.85**2+max(k,0)**2)**.5))
p=Q*(.05/(Q.std()*365**.5)); pan=p['2020-02-20':'2020-03-23'].sum(); print('   basket at 5%% swing, 20 Feb to 23 Mar 2020: %.1f%%; worst other 33 days %.1f%%'%(100*pan,100*p.drop(p['2020-01-20':'2020-04-20'].index).rolling(33).sum().min()))
print('\n3. Bitcoin funding, short contract against coin'); fu=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv'); print('  ',fu.columns.tolist()); t=pd.to_datetime(fu.time,format='mixed').dt.tz_localize(None); fr=pd.Series(pd.to_numeric(fu.iloc[:,-1]).values,t); fr=fr[fr.index<'2025-07-01']; dd=fr.resample('D').sum()
tb=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').reindex(dd.index,method='ffill')/100
for yv,q in dd.groupby(dd.index.year): print('   %d funding %.1f%% T-bill %.1f%%'%(yv,q.mean()*36500,tb[q.index].mean()*100),end=';')
# per 1 dollar coin + .25 margin money: funding on 1, T-bill lost on 1.25, .4 a year trading
for a in('2020','2022','2023'):
    ex=(dd-1.25*tb/365)[a:]/1.25; print('\n   from %s: %.1f points a year above T-bills on the money used before costs; yearly chance of losing it all that cancels it %.1f%%'%(a,ex.mean()*36500,100*ex.mean()*365),end='')
print('\n4. plain shares beside MINT (excess of SPY over T-bills)')
for a in('2015-10','2020'):
    w=np.c_[m[a:'2025-06'].values,X.shares[a:'2025-06'].values]; print('   from',a,'reward beside MINT %.2f (%.2f), link %.2f'%(f(w),boot(w,f).std(),np.corrcoef(w.T)[0,1]))
