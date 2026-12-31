"""after the exam ('seen'): what is the fund-premium clue, does it pay"""
import sys
from i1b import *
print('======= R1 diagnosis',part)
p5=pr.rolling(5).mean(); z=p5-pr.rolling(250,min_periods=120).median(); zz=z/pr.rolling(250,min_periods=120).std()
for nm,a in(('level',p5),('minus year median',z),('rank-like z',zz),('1 day',pr),('3',pr.rolling(3).mean()),('10',pr.rolling(10).mean()),('20',pr.rolling(20).mean())): print(' ',nm,'next1',link(a,c,1),'next5',link(a,c,5),'days 6-10',link(a,c,5,6))
print('  net of last day',part_(z,r,5),'net of last 5 days',part_(z,r.rolling(5).sum(),5),'net of flow',part_(z,f.rolling(5).sum(),5))
for s in('SLV','GDX','GCF','SPY'): print('  on',s,link(z,px(s).close.reindex(c.index).ffill(),5))
yr=pd.DataFrame(dict(u=z,y=fwd(c,5,1))).dropna(); print('  by year',{y:round(rc(q.u,q.y),2) for y,q in yr.groupby(yr.index.year) if len(q)>60})
m=money(z); ix=np.linspace(300,len(z)-300,100).astype(int)
for l in(1,2):
    m=money(z,l); off=[S(money(pd.Series(np.roll(z.values,k),index=z.index),l)) for k in ix]; print('  E1 x(1.25/.75) lag',l,'%.3f -> %.3f'%(S(b),S(m)),'points at 8%% swing %+.2f'%(8*(S(m)-S(b))),'share of shifted as good %.2f'%np.mean(np.array(off)>=S(m)))
q=pd.DataFrame(dict(u=z.shift(1),y=r.shift(-1)-.0001*0)).dropna(); q=q[(q.index>=lo)&(q.index<hi)]; pos=(q.u>0).astype(float); print('  long gold only if premium above normal: gross a day bp %.1f vs %.1f'%(1e4*q.y[pos>0].mean(),1e4*q.y[pos==0].mean()),'switches a year',round(pos.diff().abs().mean()*252))
