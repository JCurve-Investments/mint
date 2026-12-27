import sys;sys.dont_write_bytecode=True
import numpy as np,pandas as pd,json
from scipy import stats
from mine import DAYS,J
D='/home/user/w/data/r3/kraken/';r=pd.read_parquet('/home/user/w/run/r3/rev_kraken/fills.parquet');K=pd.read_parquet(D+'fills.parquet');BK=pd.read_parquet(D+'fills_bin.parquet');O={}
dd=pd.to_datetime(DAYS);ep=np.cumsum(np.r_[True,np.diff(dd)>=np.timedelta64(3,'D')]);print('episodes',ep.max(),'days by year',pd.Series(dd.year).value_counts().sort_index().to_dict())
def bucket(sec): return np.searchsorted(dd.values,pd.to_datetime(sec,unit='s').values,side='right')-1
def test(sec,v,key=ep):
    s=np.bincount(bucket(sec),weights=np.asarray(v,float),minlength=len(dd));e=np.bincount(key,weights=s)[np.unique(key)]*100;N=len(e);t=e.mean()/e.std(ddof=1)*N**.5
    g=np.random.default_rng(4).choice([-1,1],(200000,N));f=((g*e).sum(1)>=e.sum()-1e-12).mean();o=np.sort(e)[::-1];w=o[3:]
    return dict(sum=round(e.sum(),2),se=round(e.std(ddof=1)*N**.5,2),t=round(t,2),p_t=round(float(stats.t.sf(t,N-1)),4),p_flip=round(float(f),5),n=N,without3=round(w.sum(),2),t3=round(w.mean()/w.std(ddof=1)*len(w)**.5,2),up=int((e>1e-9).sum()),down=int((e<-1e-9).sum())),e
mon=pd.factorize(dd.strftime('%Y-%m'))[0]
for f in('C','R1'):
    k=K[K.form==f]
    for c in(.0085,.012): print('theirs',f,c,len(k),test(k.tf,k.w*(k.raw-c))[0])
    for v in r['var'].unique():
        y=r[(r['var']==v)&(r.form==f)]
        for c in((.0085,.012) if v=='plan' else (.012,)):
            q=test(y.tf,y.w*(y.raw-c))[0];O[f'{f} {v} {c}']=dict(q,fills=len(y),raw=round(100*y.raw.mean(),2));print('mine',f,v,c,len(y),round(100*y.raw.mean(),2),q)
    y=r[(r['var']=='plan')&(r.form==f)];a=set(zip(y.k,y['at'],y.leg));b=set(zip(k.k.astype(str),k.t,k.leg));print('same fills',len(a&b),'only mine',len(a-b),'only theirs',len(b-a),sorted(a-b)[:4],sorted(b-a)[:4])
    m=y.set_index(['k','at','leg']);n=k.assign(k=k.k.astype(str)).set_index(['k','t','leg']);j=m.join(n,rsuffix='_t',how='inner',lsuffix='',on=None) if 0 else pd.merge(y,k.assign(k=k.k.astype(str),at=k.t),on=['k','at','leg'],suffixes=('','_t'));print('entry/exit differ',int((abs(j.e/j.e_t-1)>1e-6).sum()),int((abs(j.px/j.px_t-1)>1e-6).sum()))
    print('by month',test(y.tf,y.w*(y.raw-.012),mon)[0]);O[f+' by month']=test(y.tf,y.w*(y.raw-.012),mon)[0]
    yr=pd.to_datetime(y.tf,unit='s').dt.year;print('by year',(100*y.w*(y.raw-.012)).groupby(yr).sum().round(2).to_dict());no21=dd.year!=2021
    s=np.bincount(bucket(y.tf),weights=y.w*(y.raw-.012),minlength=len(dd));e=np.bincount(ep[no21],weights=s[no21]*100);e=e[np.unique(ep[no21])];print('without 2021',round(e.sum(),2),'se',round(e.std(ddof=1)*len(e)**.5,2),'t',round(e.mean()/e.std(ddof=1)*len(e)**.5,2),'episodes',len(e));O[f+' without 2021']=[e.sum(),e.std(ddof=1)*len(e)**.5,len(e)]
    # size: share of fills, order against what traded below
    print('traded below, $ quantiles',y.below.quantile([.05,.1,.25,.5]).round().tolist(),'raw by thirds of below',(100*y.raw).groupby(pd.qcut(y.below,3,labels=False)).mean().round(1).tolist())
    # exits: target or time
    # scaling with joint error over all Binance episodes
    b=BK[(BK.form==f)];bs=pd.to_datetime(b.t*60,unit='s').dt.strftime('%Y-%m-%d').values;v=100*(b.w*(b.raw-.012)).values;al=sorted(set(bs)|set(DAYS));ad=pd.to_datetime(al);ge=np.cumsum(np.r_[True,np.diff(ad)>=np.timedelta64(3,'D')])
    tot=pd.Series(v).groupby(bs).sum().reindex(al,fill_value=0.).values;ins=np.array([d in DAYS for d in al]);km=pd.Series(s*100,index=[str(x.date()) for x in dd]).reindex(al,fill_value=0.).values
    G=ge.max();A=np.bincount(ge,weights=tot)[1:];Bi=np.bincount(ge,weights=tot*ins)[1:];Kk=np.bincount(ge,weights=km)[1:];g=np.random.default_rng(5);X=[]
    for _ in range(20000): h=g.integers(0,G,G);X.append((Kk[h].sum()/Bi[h].sum()*A[h].sum()/4.91,A[h].sum()/Bi[h].sum(),Kk[h].sum()/Bi[h].sum()) if Bi[h].sum()>0 else (np.nan,)*3)
    X=np.array(X);q=dict(points=round(Kk.sum()/Bi.sum()*A.sum()/4.91,2),se=round(np.nanstd(X[:,0]),2),ci=np.nanpercentile(X[:,0],[2.5,97.5]).round(2).tolist(),factor=round(A.sum()/Bi.sum(),2),factor_ci=np.nanpercentile(X[:,1],[2.5,97.5]).round(2).tolist(),ratio=round(Kk.sum()/Bi.sum(),2),ratio_ci=np.nanpercentile(X[:,2],[2.5,97.5]).round(2).tolist());print('scaled',q);O[f+' scaled']=q
    by=pd.Series(v).groupby([x[:4] for x in bs]).sum().round(2);print('Binance same coins at 1.20 by year, all days',by.to_dict());O[f+' binance by year']=by.to_dict()
    # chosen-60 days and others
    in60=np.array([x in J['gate'] for x in bs]);tk=np.array([x in DAYS for x in bs]);print('raw a fill: 32 days',round(100*b.raw[tk].mean(),2),'28 not fetched',round(100*b.raw[in60&~tk].mean(),2),'other days',round(100*b.raw[~in60].mean(),2),'sums',v[tk].sum().round(2),v[in60&~tk].sum().round(2),v[~in60].sum().round(2),'fills',tk.sum(),(in60&~tk).sum(),(~in60).sum())
    o=~in60;d_=pd.Series(v[o]).groupby(bs[o]).sum();u=sorted(d_.index);
    for c in(.012,.015,.02): print('   all days Binance at cost',c,round(100*float((b.w*(b.raw-c)).sum())/4.91,2),'since 2022',round(100*float((b.w*(b.raw-c))[(b.t*60>=1640995200)].sum())/3.5,2),'since 2023',round(100*float((b.w*(b.raw-c))[(b.t*60>=1672531200)].sum())/2.5,2))
# tail: how much one dead coin or one dead market costs
y=r[(r['var']=='plan')&(r.form=='C')].sort_values('tf');print('worst fills',(100*y.raw).nsmallest(5).round(1).tolist(),'marks',(100*y.low).nsmallest(5).round(1).tolist());
op=[int(((y.tf<=t)&(y.tf+0>=t-3600)).sum()) for t in y.tf];print('most C fills inside one hour',max(op))
json.dump(O,open('../out/kraken.json','w'),indent=1,default=float)
