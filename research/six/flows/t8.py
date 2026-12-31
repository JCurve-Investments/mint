# description after both openings; nothing chosen here
from t4 import *; from t6 import T; import t3,json
rb=F(b.o,D,960)[S:]; print('B1 momentum hour, even',m(rb.mom[~odd(rb.index)]),'both weeks',m(rb.mom),link(rb),'since Jan 24',m(rb.mom['2024-01-11':]))
al=T(D[D>='2017-08-18']); 
def pth(d,a,c,x): return pd.Series(np.sign(x.reindex(d).values)*np.log(at(b.o,d,c)/at(b.o,d,a)),d)
for a_,b_ in (('2017-08-18','2020-12-31'),('2021-01-01','2023-06-26'),('2023-06-27','2024-01-10'),('2024-01-11','2024-12-31'),('2025-01-01','2025-06-30')):
    q=al[a_:b_]; print(a_,len(q),'push 15:55-16:00',m(pth(q.index,955,960,q.x)),'fade 16:01-17:00',m(q.g),'first 5 min back',m(-pth(q.index,960,965,q.x)))
q=al[S:]; pr=al[:'2023-06-26']; sc=lambda q:q.g/q.y.std()*.005
print('in equal swings: before',m(sc(pr)),'after',m(sc(q)))
g=q.g; print('without best 5 days',m(g.sort_values()[:-5].sort_index()),'break-even round trip bp %.1f, two-error floor %.1f'%(1e4*g.mean(),1e4*(g.mean()-2*g.std()/len(g)**.5)),'won',(g>0).mean().round(2),'after rises',m(g[q.x>0]),'after falls',m(g[q.x<0]))
c=al.y[S:]; print('plain drift 16:01-17:00',m(c))
Z=dw[(dw.abs()>1e-9)&(dw.index>='2017-08-18')&(dw.index<'2025-06-30')&(dw.index.hour==18)]; to=pd.DatetimeIndex(Z.index.normalize()+pd.Timedelta(hours=17)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None); s=pd.Series(-Z.values*np.log(b.o.reindex(to,method='ffill').values/P(Z.index,0)),Z.index)
for n,k in (('before',s.index<S),('odd',(s.index>=S)&odd(s.index)),('even',(s.index>=S)&~odd(s.index)),('since June 23',s.index>=S)): y={'before':5.86,'odd':1.005,'even':1.005,'since June 23':2.01}[n]; print('O2',n,'%.2f (%.2f)'%(100*s[k].sum()/y,100*(s[k]**2).sum()**.5/y),end=' | ')
v=b.v[S:]; ny=v.index.tz_localize('UTC').tz_convert('America/New_York'); hm=ny.hour*60+ny.minute; wk=ny.dayofweek<5; f=v.groupby([wk,hm]).mean(); print('\nvolume of the minute over the day mean, weekdays / weekends',{k:(round(f[True][t]/f[True].mean(),2),round(f[False][t]/f[False].mean(),2)) for k,t in (('15:30',930),('15:55',955),('15:58',958),('15:59',959),('16:00',960),('16:01',961),('16:30',990))})
