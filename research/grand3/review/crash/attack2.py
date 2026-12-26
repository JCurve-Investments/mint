import sys;sys.dont_write_bytecode=True;sys.path[:0]=['/home/user/w/r/research/grand3/review/crash'];sys.path.append('/home/user/w/r/research/grand3/crash/code')
from stats import *
import json,warnings;warnings.filterwarnings('ignore')
F=['base','A','base1','B','C8','C16','C','C1'];S={(k,f):daily(fills(k,f)) for k in 'cd' for f in F};P=pd.DataFrame({f:(S['c',f]+S['d',f])/2 for f in F})
use=(P!=0).any(axis=1);ix=P.index[use];g=np.cumsum(np.r_[True,np.diff(ix)>np.timedelta64(3,'D')]);E=P[use].groupby(g).sum();rng=np.random.default_rng(3);R=[]
print('== shrinkage by choosing the best form on half of the crash episodes, measured on the other half (advantage over base)')
D=E.sub(E['base'],axis=0).drop(columns='base').values;N=len(E)
for _ in range(4000):
    h=rng.permutation(N)<N//2;j=D[h].mean(0).argmax();R.append((D[h][:,j].mean(),D[~h][:,j].mean()))
R=np.array(R);print('in the choosing half',round(100*N*R[:,0].mean()/Y,2),'in the other half',round(100*N*R[:,1].mean()/Y,2),'ratio',round(R[:,1].mean()/R[:,0].mean(),2))
print('== yearly and recent, own rebuild (points a year)')
for k in 'cd':
    for f in('base','base1','C'):
        s=S[k,f];print(k,f,'since 2022',round(100*s['2022':].sum()/3.5,2),'since 2023',round(100*s['2023':].sum()/2.5,2),'July 2024 to June 2025',round(100*s['2024-07':].sum(),2),'first half 2025',round(200*s['2025':].sum(),2))
fd={k:fills(k,'C') for k in 'cd'}
for k in 'cd':
    d=pd.DatetimeIndex(sorted(fd[k][fd[k].date>='2023'].date.unique()));e=1+int((np.diff(d)>np.timedelta64(2,'D')).sum());r=fd[k][fd[k].date>='2023'];m=r.groupby((r.date.diff().dt.days.fillna(9).gt(2)).cumsum() if r.date.is_monotonic_increasing else r.date).net.mean();print(k,'fill days a year since 2023',round(len(d)/2.5,1),'episodes (under 3 days apart joined)',round(e/2.5,1))
r=pd.concat([fd['c']]).query("date>='2023'").sort_values('t');dd=r.groupby('date').net.mean();gg=np.cumsum(np.r_[True,np.diff(dd.index)>np.timedelta64(2,'D')]);ee=r.groupby(pd.Series(gg,index=dd.index).reindex(r.date).values).net.mean();print('episode means',len(ee),round(100*ee.mean(),2),'sd',round(100*ee.std(),2))
for eff in(1,.5):
    for n in(20,40):
        x=rng.choice(ee.values-ee.mean()*(1-eff)-0,(20000,n));t=x.mean(1)/x.std(1,ddof=1)*n**.5;print('power at',eff,'effect',n,'episodes at one-sided 2.5%',(t>stats.t.ppf(.975,n-1)).mean().round(2))
x=rng.choice(ee.values-ee.mean(),(20000,120));cs=np.cumsum(x,1);n=np.arange(1,121);sd=np.sqrt((np.cumsum(x**2,1)-cs**2/n)/(n-1));t=cs/n/sd*n**.5;print('false alarm of the frozen text (looking after every day from 20 on, 5%), 48 episodes',(t[:,19:48]>1.68).any(1).mean().round(3),'two looks at 2.5%',((t[:,19]>2.093)|(t[:,39]>2.023)).mean().round(3))
print('== cause: rank slopes, errors by crash day, set c at 8% (team events)')
from port import L,cost,cl
r=L('c');r['net']=np.asarray(r.raw-cost(r,'c'))*100;r['ref_gap']=-r.own15;q=r[np.isfinite(r.vr15)&np.isfinite(r.own60)&np.isfinite(r.btc60)].copy();q['impact']=np.log10((-q.own15).clip(lower=1e-4)/(q.vr15/96).clip(lower=1e-6))
V={'impact':q.impact,'less volume than usual (15 min)':-q.vr15,'own fall 15 min':-q.own15,'own fall 60 min':-q.own60,'day volume (big coin)':q.qv24,'distance to order':-q.dist,'own volatility':q.vol,'breadth':q.br5,'median coin 15 min':-q.med15,'age of gate':q.age}
rk={n:(v.rank(pct=True)-.5).values for n,v in V.items()}
for n,z in rk.items(): b,s=cl(q.net,np.c_[np.ones(len(q)),z],q.d);print(f'  alone {n:34s} {b[1]:.2f} ({s[1]:.2f})')
for lab,vv in(('impact + volatility + day volume',['impact','own volatility','day volume (big coin)']),('the two parts of impact',['less volume than usual (15 min)','own fall 15 min']),('impact + time since gate + breadth',['impact','age of gate','breadth']),('all',['impact','own volatility','day volume (big coin)','own fall 60 min','age of gate','breadth','distance to order'])):
    b,s=cl(q.net,np.c_[np.ones(len(q)),np.stack([rk[v] for v in vv],1)],q.d);print('  together',lab,{v:f'{b[i+1]:.2f} ({s[i+1]:.2f})' for i,v in enumerate(vv)})
w=q.groupby('d');yy=(q.net-w.net.transform('mean')).values;zz=pd.Series(rk['impact']);zz=(zz-zz.groupby(q.d.values).transform('mean')).values;b,s=cl(yy,zz[:,None],q.d);print('  impact within the same day',round(b[0],2),round(s[0],2),'R2 alone',round(np.corrcoef(rk['impact'],q.net)[0,1]**2,4))
print('== MINT')
M=pd.read_csv('/home/user/w/r/research/grand2/challenger/out/daily.csv',index_col=0,parse_dates=True)['MINT']['2020-08-01':'2025-06-30'];tb=pd.read_csv('/home/user/w/data/r2/forced2/DTB3.csv',index_col=0,parse_dates=True).iloc[:,0];tb=pd.to_numeric(tb,errors='coerce').reindex(IX).ffill().bfill()/100/365.25
def sm(x): y=len(x)/365.25;w=(1+x).cumprod();dd=(1-w/w.cummax()).max();return 100*(w.iloc[-1]**(1/y)-1),100*dd,x.mean()/x.std()*365.25**.5
def excess(x): z=x-tb;return z.mean()/z.std()*365.25**.5
print('MINT days',len(M));base=sm(M)
def line(n,x):
    a=sm(x);v=M.std()/x.std();q=(x-tb)*v+tb;w=sm(q);print(f'{n:52s} {a[0]:.1f}% fall {a[1]:.1f}% Sharpe {a[2]:.2f} (over T-bills {excess(x):.2f}) | same daily risk as MINT: {w[0]:.1f}% fall {w[1]:.1f}%');return a
line('MINT',M);idle=-.10*tb
for n,s in(('+ base, pairs 101-250',S['c','base']),('+ C, pairs 101-250',S['c','C']),('+ C, both sets half each',P['C']),('+ C pairs, half effect',.5*S['c','C']),('+ C pairs, reviewer plan (.8 gross a year)',S['c','C']*.8/(100*S['c','C'].sum()/Y))): line(n+', 10% idle without interest',M+s+idle)
line('10% idle only',M+idle)
c=S['c','C'];print('link of daily C and MINT',round(np.corrcoef(c,M)[0,1],3));w=(1+M).cumprod();dd=1-w/w.cummax();print('C on days when MINT is over 5% down: points',round(100*c[dd>.05].sum(),2),'of',round(100*c.sum(),2),'days share',round((dd>.05).mean(),2))
