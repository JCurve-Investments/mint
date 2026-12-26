# Q3 of learn: is the one signal that made it (buy little-traded coins, sell heavily traded ones) usable on real contracts with funding?
import sys; sys.path.insert(0,'/home/user/mint/research/round4/review_b/code')
from launch import *
names=sorted(C.columns); A=set(names[::2])
def bk(cols,lo='2022-01-01',every=7,cost=.0015,drift=True,late=0):
    c=C[cols]; r=ret[cols].clip(-.9,2); v=QV[cols].rolling(30,min_periods=30).mean(); w=None; prev=pd.Series(0.,cols); o=[]
    for i,t in enumerate(c.index):
        if t<pd.Timestamp(lo)-pd.Timedelta(days=1): continue
        if w is not None: q=(w*r.loc[t].fillna(0)).sum()-(w*F[cols].loc[t]).sum()-k; o.append((t,q)); k=0; w=w*(1+r.loc[t].fillna(0)) if drift else w; prev=w
        if w is None or (i%every==0):
            z=v.iloc[i-late][c.loc[t].notna()].dropna().rank(pct=True); z=-(z-z.mean()); z/=z.abs().sum(); n=z.reindex(cols).fillna(0); k=cost*(n-prev).abs().sum(); prev=w=n
    x=pd.Series(dict(o)); s=x.std()*365**.5; x=x/s*.1; e=x.groupby((x.index-x.index[0]).days//91).sum(); return '%.1f (%.1f) points a year at a 10%% swing'%(100*x.mean()*365,100*e.std()*len(e)**.5/(len(x)/365)),x
for nm,cols in (('half A',[n for n in names if n in A]),('half B',[n for n in names if n not in A]),('all',names)):
    print(nm,len(cols),bk(cols)[0],'| 2020 on',bk(cols,'2020-06-01')[0],'| years',{y:round(100*bk(cols)[1][str(y)].sum(),1) for y in (2022,2023,2024,2025)} )
rg=np.random.default_rng(1); q=[]
for i in range(12): p=rg.permutation(names)[:len(names)//2]; q.append(float(bk(list(p))[0].split(' ')[0]))
print('random halves of the coins: mean %.1f, from %.1f to %.1f'%(np.mean(q),min(q),max(q)))

print('without drift (daily resets for nothing)',bk(names,drift=False)[0]); print('double cost',bk(names,cost=.003)[0]); print('monthly resets',bk(names,every=28)[0],'| two-weekly',bk(names,every=14)[0])
yng=[s for s in names if D0[s]<pd.Timestamp('2021-12-31')]; print('only contracts listed before 2022',len(yng),bk(yng)[0])
x=bk(names)[1]; print('link with Bitcoin',round(x.corr(RB[x.index]),2),'with old basket',round(x.corr(BK[x.index]),2),'best 91-day block share of the sum %.0f%%'%(100*x.groupby((x.index-x.index[0]).days//91).sum().max()/x.sum()))
C0=C.copy(); 
for a in (90,180,365):
    C=C0.where(age>=a); names2=names; print('contracts only once older than',a,'days',bk(names)[0])
C=C0
