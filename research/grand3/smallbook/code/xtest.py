"""X1 and X2: points a year, errors, Holm. usage: xtest.py TAG START END MONTHS_LEFT_OUT(,)|- """
import sys;sys.dont_write_bytecode=True
import pandas as pd,numpy as np,json
from scipy import stats
D='/home/user/w/data/r3/smallbook/';OUT='/home/user/w/r/research/grand3/smallbook/out/'
SP='2020-09 2020-12 2021-03 2021-07 2022-02 2022-06'.split()
def dayser(x,A,ms,col='net',flow='flow',extra=0.):
    ix=pd.DatetimeIndex(np.concatenate([pd.date_range(m+'-01',pd.Timestamp(m+'-01')+pd.offsets.MonthEnd(0)).values for m in ms]));a=np.minimum(x.w*A,.5*x[flow])/A;return (100*a*(x[col]-extra)).groupby(pd.to_datetime(x.t*60,unit='s').dt.floor('D')).sum().reindex(ix,fill_value=0.)
def tst(s):
    m=s.groupby(s.index.to_period('M')).sum();y=len(s)/365.25;t=min(s.mean()/s.std()*len(s)**.5,m.mean()/m.std()*len(m)**.5) if s.std()>0 else 0
    p=max(stats.t.sf(s.mean()/s.std()*len(s)**.5,len(s)-1),stats.t.sf(m.mean()/m.std()*len(m)**.5,len(m)-1)) if s.std()>0 else 1.
    return dict(points=round(s.sum()/y,2),se=round(abs(s.sum()/y/t),2) if t else 0,t=round(t,2),p=float(p),worst_day=round(s.min(),2),without_best5=round((s.sum()-s.nlargest(5).sum())/y,2),months=len(m),months_up=int((m>0).sum()))
def main(tag,ms):
    r=pd.read_parquet(D+f'fills_{tag}.parquet');r=r[r.m.isin(ms)&r.net.notna()];O={};S={}
    for mode in r['mode'].unique():
        for f in('C','base'):
            x=r[(r['mode']==mode)&(r.form==f)]
            for A in((10000,25000,100000,250000) if mode in('quote','usdt') else (10000,)):
                s=dayser(x,A,ms);S[mode,f,A]=s;c=x.cost;q=tst(s);q['double_cost']=tst(dayser(x.assign(net=x.net-c),A,ms))['points'];q|=dict(fills=len(x),days=int(x.t.floordiv(1440).nunique()),net=round(100*x.net.mean(),2),win=round(float((x.net>0).mean()),2),flow_median=round(x.flow.median()));O[f'{mode} {f} ${A}']=q
    x=r[(r['mode']=='quote')&(r.form=='C')]
    for n,k in(('USDT pair reached it too',x.both>0),('only the dollar pair',x.both==0),('thin: up to 3% of the busy pair',x.thin<=.03),('3 to 10%',(x.thin>.03)&(x.thin<=.1)),('over 10%',x.thin>.1),('8% deep',x.depth<.1),('16% deep',x.depth>.1)): O['C '+n]=dict(fills=int(k.sum()),net=round(100*x.net[k].mean(),2),points=round(dayser(x[k],10000,ms).sum()/len(S['quote','C',10000])*365.25,2),flow_median=round(x.flow[k].median()) if k.any() else 0)
    O['ratio to USDT, same coins, C']={A:round(O[f'quote C ${A}']['points']/O[f'usdt C ${A}']['points'],2) for A in(10000,25000,100000,250000)};O['daily link with USDT orders']=round(float(S['quote','C',10000].corr(S['usdt','C',10000])),2)
    O['coins with a pair, mean']=round(float(r[r['mode']=='quote'].groupby('m').sym.nunique().mean()),1);return O,S,r
if __name__=='__main__':
    tag,a,z,out=sys.argv[1:5];ms=[str(p) for p in pd.period_range(a,z,freq='M') if out=='-' or str(p) not in SP]
    O,S,r=main(tag,ms)
    if tag=='BUSD':
        p1,p2=O['quote C $10000']['p'],O['quote base $10000']['p'];lo,hi=sorted((p1,p2));O['Holm']=dict(X1=min(1,2*p1) if p1<=p2 else max(min(1,2*lo),p1),X2=min(1,2*p2) if p2<p1 else max(min(1,2*lo),p2))
    for k,v in O.items(): print(k,v)
    json.dump(O,open(OUT+f'crash_dollar_{tag}.json','w'),indent=1,default=float);pd.DataFrame({f'{a}_{b}_{c}':s for (a,b,c),s in S.items() if a in('quote','usdt')}).rename_axis('date').to_csv(OUT+f'crash_dollar_{tag}_daily.csv',float_format='%.5f')
