"""After the exam, description only: why crowding did not lead."""
import warnings; warnings.filterwarnings('ignore'); from lib import *
x=cot(); G=x.drop_duplicates('m').set_index('m').g; W=pd.date_range('1988-01-04','2025-06-23',freq='W-MON'); Z=pd.DataFrame({t:snap(x,t).z for t in W}).T; A=Z.abs()
C=pd.Series({t:gmean(A.loc[t],G) for t in W}); print('C memory after 4,8,13,26,52 weeks',[round(C.autocorr(k),2) for k in(4,8,13,26,52)]); print('C mean by period',C[:'1999'].mean().round(3),C['2000':'2012'].mean().round(3),C['2013':].mean().round(3))
def pc(D,step=13):
    c=D.iloc[::step].corr(min_periods=30).values; g=G.reindex(D.columns).values; i,j=np.triu_indices(len(c),1); s=g[i]==g[j]; return np.nanmean(c[i,j][~s]).round(3),np.nanmean(c[i,j][s]).round(3)
print('link of |z| between markets, other group / same group',pc(A)); 
v=C.iloc[::13].var(); sh=[]; rng=np.random.default_rng(1)
for _ in range(100):
    B=A.copy()
    for m in B: a=B[m].dropna(); B.loc[a.index,m]=np.roll(a.values,int(rng.integers(52,len(a)-52)))
    gm=B.T.groupby(G).mean().T.mean(axis=1); sh.append(gm.iloc[::13].var())
print('variance of C / variance if markets had nothing in common',round(v/np.mean(sh),2),'range',np.round(np.quantile(sh,[.05,.95])/np.mean(sh),2))
net,T,inc,YG=own(); T=T.rename(columns=lambda m:NM.get(m,m.replace('=F',''))); Tw=T.reindex(W,method='ffill'); ks=[k for k in Z if k in Tw]
f=lambda a,b:np.nanmean([a[k].corr(b[k]) for k in ks]).round(3)
print('positions z against trend: now',f(Z,Tw),'| z now, trend 13w later',f(Z,Tw.shift(-13)),'| trend now, z 13w later',f(Z.shift(-13),Tw)); print('dz over 4w against T change over same 4w',f(Z.diff(4),Tw.diff(4)))
D=pd.read_pickle('/tmp/crowd/D.pkl'); nc=D.C.shift(-1)-D.C; print('same quarter: change of C against Y %+.3f (%.3f) n %d'%link(nc,D.Y),'| level at end against Y %+.3f (%.3f) n %d'%link(D.C.shift(-1),D.Y))
t=pd.Series(np.arange(len(D)),D.index); print('C with time taken off, all: %+.3f (%.3f) n %d'%link(D.C,D.Y,ctl=pd.DataFrame(dict(t=t)))); print('C against time %+.2f, Y against time %+.2f'%(D.C.corr(t,method='spearman'),D.Y.corr(t,method='spearman')))
print('F4 with time off, AQR: %+.3f (%.3f) n %d'%link(D.F4,D.Y,ctl=pd.DataFrame(dict(t=t))))
e=D['2013':]; 
for a in('2013','2020'): d=D[a:{'2013':'2019','2020':'2025'}[a]]; print(a,'C>Y %+.3f (%.3f) n %d'%link(d.C,d.Y))
h=D[D.C>=D.C.quantile(.8)]; print('most crowded fifth, mean Y',h.Y.mean().round(2),(h.Y.std()/len(h)**.5).round(2),'others',D.Y[D.C<D.C.quantile(.8)].mean().round(2)); print('most crowded 12',[(f'{q.year}Q{q.quarter}',round(y,1)) for q,y in D.nlargest(12,'C').Y.items()])
b=x[0:0]; y=pd.read_parquet(R+'legacy.parquet'); y=y[y.g=='btc']; print('Bitcoin reports',len(y),y.d.min().date())
