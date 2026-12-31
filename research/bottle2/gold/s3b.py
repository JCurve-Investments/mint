import sys; from s3 import *
from scipy.stats import rankdata
def up(k):
    o=O[k]; b=(vol(g)/vol(o)).clip(.1,4); L=np.log1p((g-b.shift(1)*o).clip(-.5,.5).fillna(0)).cumsum(); s=(L.rolling(50).mean()>L.rolling(200).mean()).astype(float); s[L.rolling(200).mean().isna()|(o.notna().cumsum()<200)]=np.nan; return s
br=pd.concat([up(k) for k in O],axis=1).mean(axis=1); z=br-br.rolling(504,min_periods=250).median()
w,V=weights(W); I=(d>=lo)&(d<=hi)
def mon(zz,lag=0): r=one(W,np.minimum(w['E1']*(1+.25*np.sign(np.nan_to_num(zz.shift(lag).reindex(d).values))),1.),V)[0]; r=r-W['ir'][:len(r)]/252; return pd.Series(r,d[:len(r)])
S=lambda r:sr(r[lo:hi]); b0=S(mon(z*0)); m=S(mon(z)); off=[S(mon(pd.Series(np.roll(z.values,k),z.index))) for k in np.linspace(300,len(z)-300,100).astype(int)]
print(part,'R7 E1 %.3f with breadth %.3f, a day later %.3f; at 8%% swing %+.2f; shifted copies %.3f sd %.3f as good %.2f'%(b0,m,S(mon(z,1)),8*(m-b0),np.mean(off),np.std(off),np.mean(np.array(off)>=m)))
y20=np.log(G).shift(-21)-np.log(G).shift(-1); j=X.join(pd.DataFrame(dict(br=br,y=y20))).loc[lo:hi].dropna(subset=['br','y']); 
for nm,q in(('all days',j),('E1 holds',j[j.held>.05])):
    f=lambda q:np.corrcoef(rankdata(q.br),rankdata(q.y))[0,1]; k=(q.index.year*4+q.index.quarter); u=k.unique(); G_={a:q[k==a] for a in u}; bs=np.std([f(pd.concat([G_[u[i]] for i in R.integers(0,len(u),len(u))])) for _ in range(400)]); print('  link breadth -> next 20 days,',nm,'%+.3f (%.3f)'%(f(q),bs))
h=X.held>.05; s=(h!=h.shift()).cumsum(); T=pd.DataFrame([dict(start=q.index[0],false=bool(q.false.iloc[0]),br=br.get(q.index[0],np.nan),br20=br.reindex(q.index[:20]).mean()) for _,q in X[h].groupby(s[h])]).dropna(); T=T[(T.start>=lo)&(T.start<=hi)]
for c in('br','br20'): a,b=T[c][~T.false],T[c][T.false]; print('  spells',c,'good %.2f false %.2f right order %.2f (n %d, %d)'%(a.mean(),b.mean(),np.mean([(x>y)+.5*(x==y) for x in a for y in b]),len(a),len(b)))
