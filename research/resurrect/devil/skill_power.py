"""Own power, ceilings and p-value map. best.parquet for the account; price from CoinMetrics daily; own trade segments (30-day rule)."""
import numpy as np,pandas as pd
from scipy import stats as st
rng=np.random.default_rng(5)
b=pd.read_parquet('/tmp/e8/raw/t3/best.parquet').fillna(0)['2015-07-20':]; assert b.index.max()<pd.Timestamp('2025-07-01')
a=pd.read_csv('/tmp/e8/raw/e1/inv1/cm.csv',usecols=['asset','time','PriceUSD']); a=a[a.asset=='btc']; p=pd.Series(a.PriceUSD.values,pd.to_datetime(a.time.str[:10])).dropna(); assert p.index.max()<pd.Timestamp('2025-07-01')
r=p.pct_change(); v=np.sqrt((r**2).ewm(alpha=.06).mean()); on=(p>p.shift(30)); size=(.4/(v*365**.5)).clip(upper=.85)
idx=b.index; R=r.reindex(idx).fillna(0).values; hold=(b.btc!=0).values; o=on.shift(1).reindex(idx).fillna(False).values.astype(bool); S=size.shift(1).reindex(idx).bfill().values
n=len(idx); base=b.best.values; print('years',n/365,'corr own rule with btc part',np.corrcoef(o*S*R,b.btc.values)[0,1],'sharpe',base.mean()/base.std()*365**.5)
L=91;BB=rng.integers(0,n-L+1,(1500,n//L))
def G(x,y):
    q=lambda z:(lambda c:(c[BB+L]-c[BB]).sum(1)/(BB.shape[1]*L))(np.r_[0,np.cumsum(z)]); f=lambda mx,xx,my,yy:36500*(my/np.sqrt(yy-my*my)*np.sqrt(xx-mx*mx)-mx)
    g=f(x.mean(),(x*x).mean(),y.mean(),(y*y).mean()); s=f(q(x),q(x*x),q(y),q(y*y)); return g,s.std()
gain=lambda y:36500*(y.mean()/y.std()*base.std()-base.mean())
btc=b.btc.values
def segs(o): d=np.diff(np.r_[0,o.astype(int),0]); return list(zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)))
# trades: spans when the real Bitcoin part is active; split by own rule
act=pd.Series(hold).rolling(3,center=True,min_periods=1).max().values>0; sg=segs(act); sg2=segs(o); print('spans of real book',len(sg),'own rule trades',len(sg2))
tid=np.full(n,-1); 
for i,(x,y) in enumerate(sg2): tid[x:y]=i
# days of the real book outside own trades go to the nearest previous trade
t=pd.Series(tid).where(tid>=0).ffill().fillna(0).astype(int).values; K=t.max()+1
for sp in(.25,.5):
    Z=[]
    for _ in range(300):
        m=1+rng.choice([-sp,sp],K)
        y=base+.5*(m[t]-1)*btc; Z.append(G(base,y))
    Z=np.array(Z); print(f'+-{sp:.0%} by trade: error blocks {np.median(Z[:,1]):.2f} draws {Z[:,0].std():.2f} mean gain {Z[:,0].mean():.2f} mean z {(Z[:,0]/Z[:,1]).mean():.2f}; share below 0 {(Z[:,0]<0).mean():.2f}')
    m1=1-sp; 
for sp in(.25,.5): # daily, 21-day persistent noise
    Z=[]
    for _ in range(200):
        e=pd.Series(rng.standard_normal(n+200)).ewm(halflife=15).mean().values[200:]; e=e/e.std(); y=base+.5*sp*np.clip(e,-2,2)*btc; Z.append(G(base,y))
    Z=np.array(Z); print(f'slow daily tilt sd {sp}: err {np.median(Z[:,1]):.2f} mean z {(Z[:,0]/Z[:,1]).mean():.2f}')
# ceilings
f5=(p.shift(-5)/p-1)/(v*5**.5); y5=f5.shift(1).reindex(idx).fillna(0).values   # decision at the close before the day; next five days
yn=st.norm.ppf((st.rankdata(y5)-.5)/n)
ar=lambda: (lambda e:(e-e.mean())/e.std())(pd.Series(rng.standard_normal(n+50)).rolling(5).sum().values[50:])
def overlay(link,long,Ks=(.05,.1,.2,.35,.5,.75,1.),N=40,cost=.001):
    o_=np.zeros((N,len(Ks)))
    for i in range(N):
        s=link*yn+(1-link**2)**.5*ar()
        for j,k in enumerate(Ks):
            if long: d=np.clip(k*s,-1,.85/np.maximum(S,.05)-1)*btc; tr=np.abs(np.diff(np.clip(k*s,-1,2)*S*(btc!=0),prepend=0)); d=d-cost*tr
            else: h=np.clip(k*s,-1,1)*S; d=h*R-cost*np.abs(np.diff(h,prepend=0))
            o_[i,j]=gain(base+.5*d)
    m=o_.mean(0); return m.max(),Ks[m.argmax()]
for lab,lg in(('own long/short daily bet',0),('tilt within trend',1)):
    print(lab,{l:tuple(np.round(overlay(l,lg),2)) for l in(0,.03,.05,.07,.09,.12,.15,.2)})
res=np.array([btc[t==i].sum() for i in range(K)]); ent=np.array([S[np.flatnonzero(t==i)[0]] if (t==i).any() else np.nan for i in range(K)]); ym=np.nan_to_num(res/np.where(ent>0,ent,np.nan)); ok=(res!=0); print('trades with money',ok.sum())
win=ok&(ym>=np.quantile(ym[ok],.9)); los=ok&(ym<0); print('winners',win.sum(),'losers',los.sum())
def cl(target,sgn,auc,N=300):
    d=2**.5*st.norm.ppf(auc); best=-9
    for k in(0,.1,.2,.35,.5,.75,1.,1.5):
        g=[]
        r2=np.random.default_rng(3)
        for _ in range(N):
            x=d*target+r2.standard_normal(K); x=(x-x.mean())/x.std(); m=np.clip(1+sgn*k*x,0,2.5); g.append(gain(base+.5*(m[t]-1)*btc))
        best=max(best,np.mean(g))
    return best
print('winners AUC',{u:round(cl(win,1,u),2) for u in(.5,.55,.58,.6,.62,.65,.7,.8)}); print('losers AUC',{u:round(cl(los,-1,u),2) for u in(.5,.55,.58,.6,.62,.65,.7,.8)})
# p-value map
q=pd.read_csv('/home/user/wt/res/research/resurrect/audit/out/pvalues.csv'); q['z']=st.norm.isf(q.p.clip(1e-4,1-1e-4)).clip(-3,3)
for k,g in q.groupby('kind'):
    g=g[g.directed==True]; s=g.groupby('study').z.agg(['mean','size','median']); bs=[g.z.mean() for _ in[0]]; ss=[x.values for _,x in g.groupby('study').z]; B=[np.concatenate([ss[i] for i in rng.integers(0,len(ss),len(ss))]).mean() for _ in range(5000)]; m=s['mean']; bm=[rng.choice(m.values,len(m)).mean() for _ in range(5000)]
    med=s['median']; print(k,'n',len(g),'studies',len(s),'mean z',round(g.z.mean(),3),np.round(np.quantile(B,[.05,.95]),2),'| one per study',round(m.mean(),3),np.round(np.quantile(bm,[.05,.95]),2),'median-of-study',round(med.mean(),2),'share studies <0',round((m<0).mean(),2),'t',round(m.mean()/(m.std()/len(m)**.5),2))
    if k=='change': print(s.sort_values('size',ascending=False).round(2).to_string())
print('duplicates (study,test)',q.duplicated(['study','test']).sum(),'same study and p',q[(q.p>0)&(q.p<1)].duplicated(['study','p']).sum(),'same p anywhere (4+ digits)',q[(q.p>0)&(q.p<1)].duplicated(['p']).sum())
c=q[q.kind=='change']; cl_=c.study.str.contains('CLONE|clone',regex=True); print('clone studies',c[cl_].study.unique(),cl_.sum(),'mean without',round(c[~cl_].z.mean(),3),'with only',round(c[cl_].z.mean(),3))
