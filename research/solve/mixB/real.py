from sim import *
p=pd.read_csv(R+'solve/payer/daily_parts.csv',index_col=0,parse_dates=True).loc['2015-10-01':END]
f=pd.read_csv(R+'solve/funding/daily_pair.csv',index_col=0,parse_dates=True)['T1_0.4'].loc[:END]/.4
t=pd.read_csv(R+'solve/monthend/daily_TLT_rule.csv',index_col=0,parse_dates=True).iloc[:,0].loc['2015-10-01':END]
M=.5*(XB+XG);held=pd.Series(.5*(HB+HG),index=p.index)
I=p.disaster.values;P=f.reindex(p.index).fillna(0).values;T=t.reindex(p.index).fillna(0).values
print('lost rows in joining',abs(f.sum()-P.sum()),abs(t.sum()-T.sum()),'MINT check',abs(M-p.MINT.values).max())
tb=b.tb.values;on=(T!=0)
def mix(m=.5,wi=.15,wp=.25,cap=.4):
    w=np.clip(1-wi-wp-m*held.values,0,cap)*on
    return wi*I,wp*P,w*T,w
a,q,c,w=mix();pay=a+q+c;print('bond sleeve mean %.3f min %.3f'%(w[on].mean(),w[on].min()))
mo=lambda x:pd.Series(x,index=p.index).resample('ME').sum()
mm=mo(M);worst=mm.sort_values().index[:10]
T_=pd.DataFrame({'MINT full':mm,'disaster':mo(a),'pair':mo(q),'month end':mo(c),'together':mo(pay)})*100
print(T_.loc[worst].round(2));print('sum',T_.loc[worst].sum().round(2).to_dict())
sw=T_.std()*12**.5;print('real yearly swing',sw.round(2).to_dict());print('links by month',T_.corr().iloc[0].round(2).to_dict())
print('loss/swing',(T_.loc[worst].sum()/sw).round(2).to_dict(),'allowed -.5; on own money:',{n:round(100*mo(x)[worst].sum(),2) for n,x in dict(d=I,p=P,b=T).items()})
print('payers together reward real',round((pay.mean()*365)/(mo(pay).std()*12**.5),2),'yearly',round(36500*pay.mean(),2))
w18=p.index>='2018-01-01'
m2=mm[mm.index>='2018-01-01'].sort_values().index[:10];print('since 2018 only: sum',T_.loc[m2].sum().round(2).to_dict(),'swing',(T_[T_.index>='2018-01-01'].std()*12**.5).round(2).to_dict())
yrs=len(p)/365.25
def stat(x):
    v=np.cumprod(1+x+tb);return v[-1]**(1/yrs)-1,(1-v/np.maximum.accumulate(np.r_[1,v])[1:]).max()
rng=np.random.default_rng(5)
def gain(x,y): return (x.mean()-x.std()/y.std()*y.mean())*36500
for nm,k in {'MAIN':{},'no disaster':dict(wi=0),'no pair':dict(wp=0),'no month end':dict(cap=0)}.items():
    a,q,c,_=mix(**k);x=.5*M+a+q+c;n=len(x);L=91;bo=[]
    for _ in range(4000):
        s=rng.integers(0,n,n//L+1);ix=((s[:,None]+np.arange(L))%n).ravel()[:n];bo.append(gain(x[ix],M[ix]))
    r,d=stat(x);ms=brentq(lambda m:stat(m*M)[0]-r,.1,1.5)
    yy=pd.Series(x+tb,index=p.index).groupby(p.index.year).sum();ym=pd.Series(ms*M+tb,index=p.index).groupby(p.index.year).sum()
    print(f'{nm}: {100*r:.1f}% a year, fall {100*d:.1f}; MINT {ms:.2f} same return fall {100*stat(ms*M)[1]:.1f}; gain at the mix swing {gain(x,M):+.2f} ({np.std(bo):.2f}); at this swing MINT size {x.std()/M.std():.3f}; losing years {int((yy<0).sum())} / {int((ym<0).sum())}')
