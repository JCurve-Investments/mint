from core import *
from scipy.stats import norm
p=price(); s=obm('supply_btc'); S=obm('spent_value_ge365d_btc'); W=zlog(S,s); Y=zlog(obm('spent_value_lt155d_btc'),s); lp=np.log(p); r=p.pct_change()
def ci(x,f,B=2000,L=60):
    rng=np.random.default_rng(5); return np.std([f(x[blocks(len(x),L,rng)]) for _ in range(B)])
al=lambda q:np.linalg.lstsq(np.c_[np.ones(len(q)),q[:,1:]],q[:,0],rcond=None)[0][0]*36500
t=sum(np.sign(p/p.shift(k)-1) for k in(20,60,120))/3; v=np.log(p).diff().rolling(60).std(); tr=((t*(.4/365**.5)/v).clip(-1,1)).shift(1)*r
E1=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True); e=E1.e1-E1.tb
for w in(('2013-01-01','2018-12-31'),('2014-01-01','2018-12-31'),('2015-10-01','2018-12-31'),('2019-01-01','2025-06-30')):
    b=book(W,p).loc[w[0]:w[1]].dropna(); L=b.held.clip(lower=0); H=b.held.clip(upper=0)
    def part(h): return h*b.r-h.diff().abs().fillna(0)*5e-4-h.clip(lower=0)*1e-4
    o=[w[0][:7],w[1][:7]]
    for n,h in(('both',b.held),('long',L),('short',H)):
        g=part(h); q=(g-h.mean()*b.r).values; o.append(f'{n}: Sharpe {sh(g):.2f} avg {h.mean():+.3f} beyond same average holding {q.mean()*36500:+.1f} ({ci(q,np.mean)*36500:.1f})')
    print(' | '.join(o))
    d=pd.concat([b.net,b.r,tr],axis=1,sort=True).dropna().values; print('   left after holding and trend %.1f (%.1f)'%(al(d),ci(d,al,800)),end=' ')
    if w[0]>='2015-10':
        d=pd.concat([b.net,e,b.r,tr],axis=1,sort=True).dropna().values; print('; and E1 %.1f (%.1f); link with E1 %.2f'%(al(d),ci(d,al,800),np.corrcoef(d[:,0],d[:,1])[0,1]),end='')
    wk=b.net.resample('W').sum(); tot=wk.sum(); o=wk.sort_values()
    x=b.net.copy(); drop=lambda ix:x[~x.index.to_period('W').isin(pd.PeriodIndex(ix.to_period('W')))]
    print('\n   weeks',len(wk),'sum %.2f top10 %.2f; Sharpe without best 10 %.2f; without best 10 and worst 10 %.2f'%(tot,o[-10:].sum(),sh(drop(o.index[-10:])),sh(drop(o.index[-10:].append(o.index[:10])))), 'top weeks',[d.strftime('%y-%m-%d') for d in o.index[-10:]])
    bw=b.r.resample('W').sum().sort_values(); print('   same drop for plain holding: %.2f -> %.2f'%(sh(b.r),sh(b.r[~b.r.index.to_period('W').isin(pd.PeriodIndex(bw.index[-10:].to_period('W')))])))
    print('   by year',{k:round(float(sh(z)),2) for k,z in b.net.groupby(b.net.index.year)})
# thirds of W: next 5 day move
y=lp.shift(-5)-lp
for w in(E1_,E2_):
    q=pd.DataFrame(dict(x=W.shift(1),y=y)).loc[w[0]:w[1]].iloc[:-5].dropna(); g=pd.cut(q.x,[-4,-1,-.5,.5,1,4]); print(w[0][:4],'mean next-5-day move % by W bin',(q.groupby(g,observed=True).y.mean()*100).round(2).tolist(),g.value_counts(sort=False).tolist())
# family over my grid, exam window: joint shifts
b_=obm('spent_value_age_band_btc',None); c=[x for x in b_ if x.startswith('spent')]; om=b_[[z for z in c if any(u in z for u in('2y_3y','3y_5y','5y_7y','7y_10y','10y_plus'))]].sum(axis=1)
age={'1y':S,'155d':obm('spent_value_ge155d_btc'),'2y':om,'6m-1y':b_.spent_value_6m_1y_btc}
m30=lp.diff(30)
for w in(E1_,E2_):
    o,N=[],[]
    ix=None
    for a,x in age.items():
        for k in(14,3,7):
            for h in(1,5,10,20):
                d=pd.concat([zlog(x,s,k).shift(1),lp.shift(-h)-lp,m30,Y.shift(1)],axis=1).loc[w[0]:pd.Timestamp(w[1])-pd.Timedelta(days=20)].dropna(); ix=d.index if ix is None else ix; d=d.reindex(ix).ffill().bfill().values; l=plink(d[:,0],d[:,1],d[:,2:]); n=shiftnull(d[:,0],d[:,1],d[:,2:],step=7); o.append(l/n.std()); N.append(n/n.std())
    mx=np.abs(np.array(N)).max(0); print(w[0][:4],'grid 48 forms: max t %.2f, share of shifts whose best form beats it %.3f; planned form t %.2f; share of forms positive %.2f'%(max(o),(mx>=max(o)).mean(),o[9],np.mean(np.array(o)>0)))
for n,t_ in(('mine',2.90),('info',.104/.037)):
    q=2*norm.sf(t_); print(n,'two-sided p %.4f; x16 %.3f; Sidak %.3f; if 2 more tries per idea (sign, second design) x32 %.3f'%(q,16*q,1-(1-q)**16,32*q))
# biggest single old-coin days
z=(S.rolling(1).sum()/s).loc['2013':].sort_values()[-15:]; print('biggest days % of supply',{k.strftime('%Y-%m-%d'):round(float(q)*100,2) for k,q in z.items()})
x2=(S.where(S<S.rolling(365).quantile(.98).shift(1),S.rolling(365).median())); 
for w in(E1_,E2_): print('days over the past-365-day 98% point set to the median:',{k:round(float(q),3) for k,q in test(zlog(x2,s).shift(1),y,[m30,Y.shift(1)],*w,B=0,step=3).items()})
