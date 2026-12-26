# what the calendar book adds to the refined CORE and full trend + crash orders at equal typical fall; planning levels
import sys; sys.path.insert(0,'/home/user/mint/research/round4/review_b/code')
from launch import *
raw=pd.read_parquet(R+'cal.parquet'); b=pd.read_csv('/home/user/mint/research/refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True); rf=b['T-bills']; a='2022-01-01'; z='2025-06-26'
def md(E): e=np.cumprod(1+E,1); pk=np.maximum.accumulate(np.c_[np.ones(len(e)),e],1)[:,1:]; return (1-e/pk).max(1)
def ca(E): return np.expm1(np.log1p(E).mean(1)*365)
rg=np.random.default_rng(4)
def go(base,add,win,Bn=1500,yrs=5.5):
    b0=base[win].values; c=rf[win].values; x=add[win].values; n=len(b0); m=int(yrs*365//91); st=rg.integers(0,n,(Bn,m)); j=((st[...,None]+np.arange(91))%n).reshape(Bn,-1)
    f0=np.median(md(b0[j])); g0=np.median(ca(b0[j])); lo,hi=.1,2
    for _ in range(18):
        k=(lo+hi)/2; y=c+k*(b0-c+x); lo,hi=(k,hi) if np.median(md(y[j]))<f0 else (lo,k)
    y=c+k*(b0-c+x); d=ca(y[j])-ca(b0[j]); return 100*g0,100*f0,100*np.median(d),100*np.quantile(d,[.05,.95]),k
def level(base,L,win): x=base-rf; y=base[win]; t=np.log1p(L)/365; k=np.log1p(y).mean()-t; return base-k*(x[win].abs()/x[win].abs().mean()).reindex(base.index).fillna(1)
def shift(book,mean,win): # keep moves, set the mean per contract
    act=raw.n[win]; k=(book[win].sum()-mean*(B.d0.between(win.start,win.stop)).sum())/act.sum(); return book-k*raw.n
B=pd.read_parquet(R+'ev.parquet'); 
full=slice('2020-02-01',z)
for nm,L in (('Refined CORE',.08),('Full trend + crash orders',.13)):
    for win in (slice(a,z),full):
        base=b[nm]; pl=level(base,L,win); cor=[base[win].corr(raw[k][win]) for k in ('btc','alt')]; mo=lambda s:s[win].resample('ME').sum(); cm=[mo(base).corr(mo(raw[k])) for k in ('btc','alt')]; print(nm,win.start,'link day btc/alt %.3f %.3f month %.2f %.2f'%tuple(cor+cm))
        for st in (.0025,.005):
            for hn in ('btc','alt'):
                r=go(base,st*raw[hn],win); print('  past',hn,st,'base %.1f fall %.1f gain %.2f [%s] size %.2f'%(r[0],r[1],r[2],np.round(r[3],1),r[4]),end=' | ')
                for mean in (.05,.034,.0,-.03): r=go(pl,shift(st*raw[hn],st*mean,win),win); print('plan %.1f%%: %+.2f'%(100*mean,r[2]),end='  ')
                print()
# most contracts open and the stress
cum=raw.n; print('open: max ever',cum.max(),'95% day',cum['2023':].quantile(.95)); 
for st in (.25,.5): print(f'{st}% stakes: every open contract doubles at once, median/95%/max open: ',[round(st*q,1) for q in (cum['2023':].median(),cum['2023':].quantile(.95),cum.max())],'points; 5 contracts x5 at once',5*4*st)
x=raw.btc['2023':]; q=raw.btc['2023':].sum()/((B.d0>='2023').sum()); sd=raw.btc['2023':].groupby((np.arange(len(x))//91)).sum().std(); evq=130/4
for tr in (.10,.05,.034): 
    for k,t in (('btc',raw.btc),('alt',raw.alt)):
        s=t['2023':].groupby((np.arange(len(x))//91)).sum().std(); eff=tr*evq; print('true %.1f%% a contract (%s): years until expected 2 errors %.1f, for 80%% power one-sided 5%% %.1f'%(100*tr,k,(2*s/eff)**2/4,(2.49*s/eff)**2/4))
