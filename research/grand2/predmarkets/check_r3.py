"""R3 checked three ways: (1) own re-count with plain loops for one series; (2) value of the bought side at the next trade a minute or more later, no outcome used; (3) comparison bets: same contracts, 2 cents paid as a taker."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from r3b import *
import glob
from collections import defaultdict
out={}
for which,a,b in(('design','2021-01-01','2024-06-30'),('late','2024-07-01','2025-06-30')):
    t=cached(which);f=frozenR3(t);n=f.g-mfee(f.q,f.ts)
    h=f[f.series.astype(str)=='HIGHNY']
    M={};D0,D1=('2021','2024-07-01') if which=='design' else ('2024-07-01','2025-07-01')
    for mf in glob.glob(D+'markets/*.parquet'):
        m=pd.read_parquet(mf);m=m[m.ticker.str.contains('HIGHNY')&~m.ticker.str.contains('HIGHNYD')&m.result.isin(['yes','no'])]
        for r in m.itertuples():
            if D0<=r.close<D1: M[r.ticker]=(r.result,pd.Timestamp(r.close).timestamp())
    first={};got={};pn=0
    for w in sorted(glob.glob(D+'trades/*.parquet')):
        x=pd.read_parquet(w);x=x[x.ticker.astype(str).isin(M.keys())&~x.block].sort_values('ts',kind='stable')
        for k,ts,p,side in zip(x.ticker.astype(str),x.ts,x.p,x.side):
            s=ts.timestamp()
            if s>=M[k][1] or not 0<p<100: continue
            first.setdefault(k,s); c=p if side=='yes' else 100-p
            if c>98 and (k,side) not in got: got[(k,side)]=(s>first[k]+60)
    # a side whose first 99 came inside the first minute is skipped by both versions
    v=[(100 if M[k][0]!=sd else 0)-2 for (k,sd),ok in got.items() if ok]
    print(which,'HIGHNY loops: fills',len(v),'mean %.3f'%np.mean(v),'| engine: fills',len(h),'mean %.3f'%h.g.mean())
    x=t.sort_values('ts')[['ticker','ts','c','yes']].copy();x['py']=np.where(x.yes,x.c,100-x.c);x['ticker']=x.ticker.astype(str)
    g=f[['ticker','ts','yes','day','size','win']].copy();g['tt']=g.ts+pd.Timedelta('1min');z=pd.merge_asof(g.sort_values('tt'),x[['ticker','ts','py']].rename(columns={'ts':'tn'}),left_on='tt',right_on='tn',by='ticker',direction='forward')
    val=np.where(z.yes,100-z.py,z.py);ok=~np.isnan(val);won=100*(~z.win.values);m,s,_=cl((val-2)[ok],np.ones(ok.sum()),z.day[ok]);m2,s2,_=cl((won-2)[ok],np.ones(ok.sum()),z.day[ok]);w=np.minimum(z['size'],100);m3,s3,_=cl((val-2)[ok],w[ok],z.day[ok])
    print('  worth at next trade less 2 cents: %.2f (%.2f), by size %.2f (%.2f), on %d fills with a later trade; the same fills held to the end %.2f (%.2f)'%(m,s,m3,s3,ok.sum(),m2,s2))
    big=val>=10;print('  fills where our side was worth 10 cents or more at the next trade: %.1f%% of fills, %.0f%% of profit (100 contracts)'%(100*np.nanmean(big[ok]),100*((won-2)*w)[ok&big].sum()/((won-2)*w).sum()))
    q=t[~t['cat'].isin(['Financials','Crypto'])&(t.c==2)].sort_values('ts').drop_duplicates(['ticker','yes']);m,s,_=cl(100*q.win-2,np.ones(len(q)),q.day);print('  comparison, 2 cents paid as a taker, first time a side: n %d, gross %.2f (%.2f), after fee about %.2f'%(len(q),m,s,m-tfee(2.)))
    d=(n*np.minimum(f['size'],100)/100).groupby(f.day).sum();print('  days with fills %d, best day $%.0f, worst $%.0f, days up %.0f%%'%(len(d),d.max(),d.min(),100*(d>0).mean()))
