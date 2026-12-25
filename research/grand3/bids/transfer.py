"""Model trained on Kalshi fills only (features without class or series), applied to Polymarket. usage: transfer.py A|B   (B only after FROZEN.md is committed)"""
import pandas as pd,numpy as np,sys,json,warnings;warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingRegressor as GB
import eng,panel as PN
H={'A':0,'B':1}[sys.argv[1]];RUN=eng.MY;D='/home/user/w/data/r3/bids/poly/'
def prep(d):
    d['hod']=(d.h//3600%24);d['adj']=d['last']-d.med;d['own']=(d['last']-d.p1);d['lv']=np.log1p(d.vol24);d['ln']=np.log1p(d.no24);d['ls']=np.log1p(d.since);d['la']=np.log1p(d.age.clip(0));d['lt']=np.log1p(d.toend);d['lu']=np.log1p(d.u1);d['spr']=d.spr.clip(-20,60).fillna(0);d['excl']=(d.nsib>=2)*(d.sump-100).clip(-60,100);return d
X='bid adj own rng lv ln ls la lt lu spr smv nsib excl hod'.split();gb=dict(max_iter=120,learning_rate=.04,max_leaf_nodes=6,min_samples_leaf=60,l2_regularization=5.)
k=pd.read_parquet(RUN+'panel_kalshi.parquet');k=prep(k[(k.bid>=1)&k.v.notna()].copy());kf=k[k.fill==1];net=GB(**gb).fit(kf[X],kf.pnl)
s=pd.concat([kf,k[k.fill==0].sample(200000,random_state=1)]);haz=GB(loss='poisson',max_iter=150,learning_rate=.05,max_leaf_nodes=8,min_samples_leaf=200,l2_regularization=5.).fit(s[X],s.fill,sample_weight=np.where(s.fill==1,1,(k.fill==0).sum()/200000));del k
z=np.load(RUN+'poly_use.npz');m=pd.read_parquet(D+'markets2.parquet');yn=m.yn.values&(m.half.values==H);kk=(z['p']>0)&(z['p']<100)&(z['n']>0)&yn[z['g']];nd=np.where(m.nday.notna(),pd.to_datetime(m.nday).values.astype('datetime64[s]').astype('i8'),-1).astype('f8')
d=pd.DataFrame(PN.panel(*[z[c][kk] for c in('g','ts')],np.round(z['p'][kk],4),z['n'][kk],z['y'][kk],nd,40.),columns=PN.CO).drop(columns='zz');g=d.g.astype(int).values;d=PN.sib(d,m.event.values[g]);d['event']=m.event.values[g];d['v']=m.v.values[g];d['day']=m.nday.values[g];d=prep(d[d.bid>=1].copy());d['pnl']=100*(1-d.v)-d.bid;d['net']=net.predict(d[X]);d['haz']=haz.predict(d[X])
f=d[d.fill==1].copy();f['q']=pd.to_datetime(f.h,unit='s').dt.to_period('Q').astype(str);out={'fills':len(f),'events':int(f.event.nunique())}
def put(l,r,s=None): a=eng.two(r);b=eng.two(r,s if s is not None else np.minimum(100,.5*r.vh));out[l]=dict(n=len(r),count=round(float(a[0]),1),count_se=round(float(a[1]),1),size=round(float(b[0]),1),size_se=round(float(b[1]),1),usd=round(float(((s if s is not None else np.minimum(100,.5*r.vh))*r.pnl).sum()/100)));print(l,out[l])
put('rule N, cap 100, hour',f)
for cap in(100,1000,3000):
    for c in('vs','v1','vh'): put(f'cap {cap} {c}',f,np.minimum(cap,.5*f[c]))
def boot(fn,n=2000):
    ev=f.day.astype(str);u=ev.unique();ix={e:i for e,i in f.groupby(ev).indices.items()};rng=np.random.default_rng(1);b=[]
    A=fn(f);C_=f[['vs','vh','pnl','net']]
    for _ in range(n): r=C_.take(np.concatenate([ix[e] for e in rng.choice(u,len(u))]));b.append(fn(r))
    b=np.array(b);return dict(value=round(float(A),2),se=round(float(b.std()),2),p=float((b<=0).mean()),z=round(float(A/b.std()),2))
w=lambda r,s:(s*r.pnl).sum()/s.sum()
out['B2 cents by size, first order less whole hour, cap 1000']=boot(lambda r:w(r,np.minimum(1000,.5*r.vs))-w(r,np.minimum(1000,.5*r.vh)));out['B2 dollars, same']=boot(lambda r:((np.minimum(1000,.5*r.vs)-np.minimum(1000,.5*r.vh))*r.pnl).sum()/100)
def gap(r): md=np.median(f.net);return r.pnl[r.net>=md].mean()-r.pnl[r.net<md].mean()
out['B4 count, upper less lower half by predicted net cents']=boot(gap);q=pd.qcut(f.net,3,labels=['low','mid','high'])
for l in('low','mid','high'): put('predicted '+l,f[q==l],np.minimum(1000,.5*f.vs[q==l]))
hq=pd.qcut(d.haz.rank(method='first'),5,labels=False);out['fills by fifth of predicted chance']=d.fill.groupby(hq).sum().astype(int).tolist();out['mean waiting cash at 100, dollars']=round(float(d.bid.sum()/d.h.nunique()));out['rank corr net']=round(float(f.net.corr(f.pnl,method='spearman')),3)
for a,r in f.groupby('q'):
    if len(r)>=40: put('first order cap 1000 '+a,r,np.minimum(1000,.5*r.vs))
for l in list(out)[-30:]: print(l,out[l])
d.to_parquet(RUN+f'panel_poly_{sys.argv[1]}.parquet');json.dump(out,open(f'out/transfer_{sys.argv[1]}.json','w'),indent=1)
