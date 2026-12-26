"""Is the chain record usable? order of prices inside a transaction, same wallets on both sides, reversals between transactions of a block, settlement after the fill, both legs."""
from poly import *
m,t=load();f=pd.read_parquet(RUN+'f.parquet');i=f.ix.astype(int).values;d=t.iloc[i]
print('settled after the fill',(pd.to_datetime(f.settled)>pd.to_datetime(f.t0,unit='s')).mean(),'taker=maker',(d.tk.values==d.mk.values).sum())
pr=pd.Series(1,index=pd.MultiIndex.from_arrays([t.tk,t.mk])).groupby(level=[0,1]).size();n=pr.reindex(pd.MultiIndex.from_arrays([d.tk,d.mk])).values;n2=pr.reindex(pd.MultiIndex.from_arrays([d.mk,d.tk])).fillna(0).values
print('wallet pair met more than 20 times',(n>20).mean(),'and also the other way round',(n2>0).mean());line('pair never traded the other way',f[n2==0]);line('pair met at most 5 times',f[n<=5])
x=t.sort_values(['g','blk','log']);x['prev']=x.groupby(['g','tx']).yes.shift();z=x[x.prev.notna()&(x.up)];print('inside one buying transaction price goes: up',(z.yes>z.prev).mean(),'same',(z.yes==z.prev).mean(),'down',(z.yes<z.prev).mean())
# the whole first transaction: prints, levels, size before reaching our price
a=t[t.tx.isin(d.tx.values)];A=a.merge(f[['g','bid']].assign(tx=d.tx.values),on=['g','tx']);A['thru']=A.yes>100-A.bid;G=A.groupby(['g','tx']);b=G.apply(lambda r:pd.Series(dict(total=r.n.sum(),before=r.n[~r.thru].sum(),lv=r.yes.nunique())),include_groups=False)
print('order total, size eaten before our price, levels: median',b.median().round(1).to_dict(),'90%',b.quantile(.9).round(0).to_dict());print('share of orders that ate over 1,500 before our price',(b.before>1500).mean(),'over 16,000',(b.before>16000).mean())
# same for Kalshi (order = one side within a second)
K=np.load('/home/user/w/run/r2/review_n/tape_all.npz');g,ts,p,n,y=[K[k] for k in('g','ts','p','n','y')];k=pd.read_parquet(RUN+'k.parquet').query('t0>=1719792000');B=[]
for j,b_ in zip(k.ix.astype(int),k.bid):
    s=0.;q=j-1
    while q>=0 and g[q]==g[j] and y[q] and ts[j]-ts[q]<=1: s+=n[q];q-=1
    B.append(s)
B=np.array(B);print('Kalshi: eaten before our price, median, 90, 99%, largest',np.quantile(B,[.5,.9,.99,1]),'over 500',(B>500).mean(),'over 1500',(B>1500).mean(),'over 5000',(B>5000).mean())
u=np.minimum(100,.5*k.v0.values)*k.pnl.values/100;print('dollars of the year by what was eaten: to 500',u[B<=500].sum(),'500-1500',u[(B>500)&(B<=1500)].sum(),'more',u[B>1500].sum())
