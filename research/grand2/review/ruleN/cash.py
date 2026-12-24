"""cash for all live bids, order changes, rivals on the tape, overlap with R3, coverage of names"""
from engine import *
inv=pd.read_parquet(RUN+'inv_all.parquet').t.values;H=pd.read_parquet(RUN+'hours_all.parquet');m=mk().set_index('ticker');z=np.load(RUN+'tape_all.npz');nd=z['nd']
has=np.isin(inv,m.index);ds=pd.to_datetime(nd,unit='s')
for a,b in(('2024-07-01','2025-01-01'),('2025-01-01','2025-06-25'),('2025-06-25','2025-07-01')):
    q=(ds>=a)&(ds<b);print('day-named contracts',a,b,q.sum(),'without outcome',(q&~has).sum(),pd.Series(inv[q&~has]).str.split('-').str[0].value_counts().head(5).to_dict())
g=H.g.astype(int).values;cl_=pd.Series(inv[g]).map((m.close-pd.Timestamp(0)).dt.total_seconds()).values
H['ev']=pd.factorize(pd.Series(inv).str.rsplit('-',n=1).str[0])[0][g]
for lab,x in(('every live name',H[H.h>=pd.Timestamp('2024-07-01').timestamp()]),('less those already closed',H[(H.h>=pd.Timestamp('2024-07-01').timestamp())&~(H.h>=cl_)])):
    x=x.sort_values(['g','h']);c=x.groupby('h').agg(cash=('bid','sum'),n=('bid','size'),ev=('ev','nunique'));mx=x.groupby(['h','ev']).bid.max().groupby('h').sum()
    ch=~((x.g==x.g.shift())&(x.h==x.h.shift()+3600)&(x.bid==x.bid.shift()));o=ch.groupby(x.h).sum()
    for a,b in(('2024-07-01','2025-01-01'),('2025-01-01','2025-07-01')):
        i=(c.index>=pd.Timestamp(a).timestamp())&(c.index<pd.Timestamp(b).timestamp());print(lab,a,'bids live mean/max',round(c.n[i].mean()),c.n[i].max(),'cash $ mean/99%/max',*[round(v) for v in(c.cash[i].mean(),c.cash[i].quantile(.99),c.cash[i].max())],'| if one stake per event covered all',round(mx[i].mean()),round(mx[i].max()),'| new or changed bids an hour mean/99%/max',round(o[i].mean()),round(o[i].quantile(.99)),o[i].max())
# held positions
f=pd.read_parquet(RUN+'fills_all.parquet');f=f[f.v.notna()&(f.t>='2024-07-01')];f['s']=np.minimum(100,f.vh/2);t=pd.date_range('2024-07-01','2025-06-30',freq='6h');a=[(f.s*f.bid/100)[(f.t<=q)&(f.close>q)].sum() for q in t];print('money in held positions mean/max',round(np.mean(a)),round(max(a)))
# rivals: orders buying YES that take NO at 31 or more under fair; how many go on past our 40?
@njit
def reach(G,h0,F,g,ts,p,n,y,st):
    o=[]
    for a in range(len(G)):
        i=st[G[a]];j=st[G[a]+1];lo=i+np.searchsorted(ts[i:j],h0[a]+1);q=lo;m=1e9;v=0.
        while q<j and ts[q]<h0[a]+3600:
            if y[q]:
                r=100-p[q]
                if r<=F[a]-30: 
                    if r<m: m=r
            q+=1
        if m<1e8: o.append((h0[a],F[a],m))
    return np.array(o)
st=np.searchsorted(z['g'],np.arange(len(inv)+1))
r=reach(g,H.h.values,H.fair.values,z['g'],z['ts'],z['p'],z['n'],z['y'],st);r=pd.DataFrame(r,columns=['h','F','low']);r['d']=r.F-r.low;t=pd.to_datetime(r.h,unit='s');r['half']=t.dt.year.astype(str)+'H'+((t.dt.month>6)+1).astype(str)
r=r[r.F>=55]
print(r.groupby('half').d.agg(n='size',past40=lambda x:(x>41).mean(),stop31_40=lambda x:(x<=40).mean(),past55=lambda x:(x>54).mean()).round(3).to_string())
hh=pd.to_datetime(H.h,unit='s');cnt=(hh.dt.year.astype(str)+'H'+((hh.dt.month>6)+1).astype(str)).value_counts();print('contract-hours',cnt.to_dict())
# R3 from the reviewer's tape of 98/99 prints
T=pd.read_parquet('/home/user/w/run/r2/review_r3/T98.parquet');T=T[T.s99>0].sort_values('ts',kind='stable');T['a']=T.s99;q=T.groupby(['ticker','buy'],sort=False).agg(a=('a','sum'),t0=('ts','min'),pay=('pay','first'),event=('event','first'),close=('close','first')).reset_index();q['t0']=q.t0.dt.tz_localize(None);q['close']=q.close.dt.tz_localize(None);q['k']=np.minimum(100,q.a/2);q=q[q.t0>='2024-07-01']
q['usd']=q.k*(q.pay-2-np.where(q.t0>='2025-04-01',.0343,0))/100;f['usd']=f.s*f.pnl/100
for lab,a,b in(('fresh',q[fresh(q.t0)],f[fresh(f.t)]),('H1 2025',q[q.t0>='2025-01-01'],f[f.t>='2025-01-01']),('year',q,f)):
    same=b.ticker.isin(a[a.buy].ticker);ev=b.event.isin(a.event)
    j=b.merge(a[a.buy][['ticker','t0','a','usd','pay']],on='ticker',suffixes=('','3'));j=j[(j.t03-j.t).dt.total_seconds().abs()<60];red=np.minimum(100,np.maximum(0,(j.a-j.s*2)/2)) ;lost=((np.minimum(100,j.a/2)-red)*(j.pay-2)/100).sum()
    da=a.groupby(a.close.dt.date).usd.sum();db=b.groupby(b.close.dt.date).usd.sum();dd=pd.concat([da,db],axis=1).fillna(0);tot=dd.sum(axis=1).cumsum()
    print(lab,'R3 $',round(a.usd.sum()),'N $',round(b.usd.sum()),'N fills in an event R3 also fills',f'{ev.mean():.0%}','same contract NO',f'{same.mean():.0%}','same minute',len(j),f"N$ from same minute {j.usd.sum():.0f}",'R3 $ given up to N',round(lost),'both $',round(a.usd.sum()+b.usd.sum()-lost),'daily corr',round(dd.corr().iloc[0,1],2),'worst fall both',round((tot-np.maximum(tot.cummax(),0)).min()))
