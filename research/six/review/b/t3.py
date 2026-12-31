import sys
from y import *
Q=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj']); Q['d']=pd.to_datetime(Q.date).values.astype('datetime64[ns]'); Q=Q[Q.d<='2025-06-30']
def ser(m,c='c'): s=Q[Q.m==m].set_index('d')[c].sort_index(); return s[~s.index.duplicated()].dropna()
tt=pd.read_csv('/tmp/ext/dtb3.csv'); bill=pd.to_numeric(tt.iloc[:,1],errors='coerce'); bill.index=pd.to_datetime(tt.iloc[:,0]); bill=(bill/100).ffill()
irx=ser('^IRX')/100
def rf(i): return bill.reindex(i,method='ffill').fillna(irx.reindex(i,method='ffill')).fillna(.03)/252
def eng(c,tr,trend=True):   # own: daily rebalanced, no buffer, cost 5bp
    v=tr.ewm(halflife=20,min_periods=60).std()*252**.5; h=(.10/v).clip(upper=1)
    if trend: h=h*np.where(c>c.rolling(200).mean(),1,.5)
    h[:200]=0; h=h.fillna(0); H1=h.shift(1).fillna(0); return H1*tr-H1.diff().abs().fillna(0)*.0005-H1*rf(c.index),H1
sh=lambda x:x.mean()/x.std()*252**.5
R=[];E={};S0={}
for m in ['^GSPC','^FTSE','^GDAXI','^N225','^HSI','^AXJO','^FCHI','^AEX','^SSMI','^IBEX','^KS11','^TWII','^KLSE','^STI','^GSPTSE']:
    c=ser(m); r=(c.pct_change()+{'^GDAXI':0,'^GSPC':.035}.get(m,.025)/252).fillna(0); x,h=eng(c,r); s=r-rf(c.index)
    for lab,z in(('all to 2014',slice(None,'2014-12-31')),('2015 on',slice('2015','2025-06-30')),('1988-2014',slice('1988','2014-12-31'))):
        a,q=x[z][250:] if lab!='2015 on' else x[z],s[z][250:] if lab!='2015 on' else s[z]; R.append((m,lab,sh(a),sh(q),len(a)/252))
    E[m]=x
D=pd.DataFrame(R,columns=['m','w','E3a','steady','yrs']); print(D.pivot(index='m',columns='w',values=['E3a','steady','yrs']).round(2).to_string()); f=D[D.m!='^GSPC']; print('14 foreign mean',f.groupby('w')[['E3a','steady']].mean().round(2)); 
P=pd.DataFrame(E)['1988':'2014'].resample('W-FRI').sum(); C=P.corr().values; n=len(C); print('mean link weekly',((C.sum()-n)/n/(n-1)).round(2),'effective number',(n/(1+(n-1)*(C.sum()-n)/n/(n-1))).round(1))
pool=P.drop(columns='^GSPC').mean(1); s=pool.mean()/pool.std()*52**.5; print('pooled 14, 1988-2014 reward',s.round(2),'error',(1/27**.5).__round__(2))
c,a=ser('SPY'),ser('SPY','adj'); x,h=eng(c,a.pct_change().fillna(0)); print('SPY E3a', {k:round(sh(x[k:q]),2) for k,q in(('1994','2005'),('2006','2019'),('2015-10','2019'),('2020','2025'))},'swing 06-19',round(x['2006':'2019'].std()*252**.5,3),'15-25',round(x['2015-10':].std()*252**.5,3))
e=x.reindex(I).fillna(0).values; H3=h.reindex(I).ffill().values
M=pd.DataFrame(dict(b=xb,g=xg,e=e),I).resample('W-FRI').sum(); print('links 2015-25',M.corr().round(2).values.tolist(),' 2015-19',M[:'2019'].corr().round(2).values.tolist(),' 20-25',M['2020':].corr().round(2).values.tolist())
sw=.084
for lab,k in {'base':{},'30d':dict(mean=30),'365d':dict(mean=365),'gold 4.5':dict(gold=.045)}.items():
    w=W(**k); _,d=w.match(.5,.5); p(lab+' fused',d); _,d=w.match(.23,.41); p('  split',d)
    for rew in(.2,.3,.4,.5):
        ex=lambda c:(.25*c,e,rew*x['2006':'2019'].std()*252**.5,.3*x['2006':'2019'].std()*252**.5)
        for q in((.20,.41,.25),(.24,.24,.25)):
            lo,hi=.3,2.
            for _ in range(11):
                c=(lo+hi)/2; d=w.run(q[0]*c,q[1]*c,extra=(q[2]*c,)+ex(1)[1:]); lo,hi=(c,hi) if d['ret']<10.05 else (lo,c)
            p(f'  third reward {rew} {q[0]*c:.2f}/{q[1]*c:.2f}/{q[2]*c:.2f}',d)
# real
t=tb.values
acc=lambda a,q,s:a*(xb+ib*t)+q*(xg+ig*t)+(1-a-q)*t+s*e
A={'fused':acc(.26,.26,0),'split':acc(.23,.41,0),'third':acc(.20,.41,.25),'fused+sh':acc(.24,.24,.25)}
def fall(z): c=np.cumprod(1+z); return 100*(1-c/np.maximum(np.maximum.accumulate(c),1)).max()
rng=np.random.default_rng(1)
for lab,k in(('2015-19',I<'2020'),('2020-25',I>='2020')):
    B={n:z[k]-t[k] for n,z in A.items()}; y=B['fused']; g_=lambda a,b:(a.mean(-1)/a.std(-1)-b.mean(-1)/b.std(-1))*y.std()*36500; J=(rng.integers(0,k.sum(),(1500,k.sum()//91+1))[:,:,None]+np.arange(91)).reshape(1500,-1)[:,:k.sum()]%k.sum()
    for n in A: print(lab,n,'sharpe',round(B[n].mean()/B[n].std()*365**.5,2),'fall',round(fall(A[n][k]),1),'fall at equal swing',round(fall(t[k]+B[n]*y.std()/B[n].std()),1),'gain',round(g_(B[n],y),2),round(g_(B[n][J],y[J]).std(),2),'fall without 19Feb-31Mar2020',round(fall(A[n][k&~((I>='2020-02-19')&(I<='2020-03-31'))]),1))
