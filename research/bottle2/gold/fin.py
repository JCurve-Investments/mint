import sys; from i1b import *
g=px('GLD'); o=np.log(g.open.reindex(d)); cl=np.log(g.close.reindex(d)); ni=(np.exp(o.shift(-1)-cl)-1).values; T=len(b); X=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True).reindex(d[:T]); ir=W['ir'][:T]/252
B0=pd.Series(b-ir,d[:T]); night=lambda k:pd.Series(np.nan_to_num(e[:T]*ni[:T])-2*k*e[:T]-ir*e[:T]*.7,d[:T]); p5=pr.rolling(5).mean(); z=p5-pr.rolling(250,min_periods=120).median(); Pm=pd.Series(money(z)[:T]-ir,d[:T]); Fl=pd.Series(m[:T]-ir,d[:T])
J=I[:T]; mk=lambda r:r[J]; s_=lambda r:r.mean()/r.std()*252**.5
print('=====',part)
def diff(nm,r):
    q=mk(r);b0=mk(B0); q=q*b0.std()/q.std(); k=np.asarray(q.index.year*4+q.index.quarter); u=np.unique(k); G_=[np.flatnonzero(k==a) for a in u]; D=[]
    for _ in range(600): j=np.concatenate([G_[i] for i in R.integers(0,len(u),len(u))]); D.append(s_(q.iloc[j])-s_(b0.iloc[j]))
    f=.08/(b0.std()*252**.5); print('%-26s gain in points at 8%% swing %+.2f (%.2f)'%(nm,8*(s_(q)-s_(b0)),8*np.std(D)),{c_:'%+.1f vs %+.1f'%(25200*f*q[mk(X[c_]).fillna(False).astype(bool)].mean(),25200*f*b0[mk(X[c_]).fillna(False).astype(bool)].mean()) for c_ in('sideways','false','rally_decline')})
for k in(0,.00003,.00005,.0001): diff('E1 nights only %.3f%%'%(100*k),night(k))
diff('E1 half nights .003%',.5*night(.00003)+.5*B0); diff('E1 with premium R1',Pm); diff('E1 with bar flow',Fl)
n=np.log(g.open/g.close.shift(1)); dd=np.log(g.close/g.open); x=(n-dd)[lo:hi]; mm=x.groupby(x.index.to_period('M')).sum(); print('night less day %.1f (%.1f) points a year'%(1200*mm.mean(),1200*mm.std()/len(mm)**.5))
u_=(n.rolling(20).sum()-dd.rolling(20).sum()); q=[]
for t in(.1,.2):
    k=0
    for s in range(30): Dd=sel(pd.DataFrame(dict(u=u_,y=fwd(c,20,1))).dropna()); L_=int(R.integers(250,len(Dd)-250)); y_=np.roll(Dd.y.values,L_); Dd['y']=y_+t*y_.std()*(Dd.u/Dd.u.std()).clip(-3,3).values; fn=lambda q:rc(q.u,q.y); k+=fn(Dd)>2*boot(fn,Dd,20,60)
    q.append((t,k/30))
print('I4 planted found',q)
