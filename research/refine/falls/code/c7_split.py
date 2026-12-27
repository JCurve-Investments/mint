"""Part 5, M1: one book for every hour of the day. Same hourly account for every version."""
from base import *
M=real(); m=mint(M); hh=hourly(); g=pd.date_range(M.days[0],END,freq='h'); ph=hh.c.copy(); ph.index+=pd.Timedelta('1h'); ph=ph.reindex(g).ffill().bfill().values; print('hourly marks equal the bench at 6-hour marks',np.abs(ph[::6]/M.p6-1).max())
rh=ph[1:]/ph[:-1]-1; n=M.n; PB=account(M,m,parts=True,start=None); GOLD=(PB.gold+PB.gold_cost+PB.gold_cash).values; pw=PB.wg.values; rg=PB.rg.values; sg=np.nan_to_num(gold_vol(M),nan=.01); c=rf(M)
def vols(p,step=24):
    o=np.zeros(len(p)-1)
    for h in range(step): q=p[:-1][h::step]; o[h::step]=ewsd(np.r_[np.nan,q[1:]/q[:-1]-1])
    return np.nan_to_num(o,nan=.04)
V=vols(ph)
def acct(w,mult=1.):
    tb=np.abs(np.diff(w,prepend=0.)); x=.5*w*rh-.5*tb*(.0008+.02*V)*mult+.5*(-(w-.75)*.03-.01)/8760; R=np.prod(1+x.reshape(n,24),1)-1
    rb=np.prod(1+rh.reshape(n,24),1)-1; wd=w[::24]; r_=.5*wd*rb+.5*pw*rg; kr=.5*np.abs(wd*(rb-r_))*(.0008+.02*V[::24])*mult+.5*np.abs(pw*(rg-r_))*(.0032+.02*sg)*mult*M.dec; return pd.Series(R+GOLD-kr,M.days)[START:]
O={}
def diff(a,b,cc,B=2000,seed=11):
    a,b,cc=a.values,b.values,cc.values; k=b.std()/a.std(); av=cc+k*(a-cc); J=boot(len(a),B,seed=seed); A,Q=av[J],b[J]; fa,fb=100*mdd(A),100*mdd(Q); d=36500*(A-Q).mean(1); return dict(return_gain=36500*float((av-b).mean()),se=float(d.std()),fall_smaller_by=float(np.median(fb-fa)),fall_90=[float(np.quantile(fb-fa,q)) for q in(.05,.95)],p_fall=float((fb<=fa).mean()),swing=[100*a.std()*365**.5,100*b.std()*365**.5])
for nm,ma in(('MINT',False),('MINT + 200-day',True)):
    W,_,_=books(ph,ma=ma,step=24); base=acct(W[[0,6,12,18]].mean(0)); 
    if not ma: b0=account(M,m); print('4 books on the hourly account against the bench',np.corrcoef(b0,base)[0,1],100*cagr(base),100*mdd(base),100*cagr(b0))
    R={}
    for N in(1,2,4,8,12,24):
        X=[acct(W[list(range(o,24,24//N))].mean(0)) for o in range(24//N)]; R[N]=dict(ret=[float(100*cagr(x)) for x in X],fall=[float(100*mdd(x)) for x in X]); q=lambda z:[round(float(f(z)),2) for f in(np.mean,np.min,np.max)]
        print(nm,N,'books: return mean/min/max',q(R[N]['ret']),'worst fall',q(R[N]['fall']))
    new=acct(W.mean(0)); d=diff(new,base,c); d2=diff(acct(W.mean(0),2.),acct(W[[0,6,12,18]].mean(0),2.),c); to=lambda w:float(.5*np.abs(np.diff(w)).sum()/(n/365)); O[nm]=dict(by_books={str(k):dict(ret=q(v['ret']),fall=q(v['fall'])) for k,v in R.items()},test_24_against_4=d,double_cost=d2,own_size=dict(ret=float(100*cagr(new)),fall=float(100*mdd(new))),base=dict(ret=float(100*cagr(base)),fall=float(100*mdd(base))),turnover=[to(W.mean(0)),to(W[[0,6,12,18]].mean(0))]); print(clean(O[nm]))
# ten coins
C=pd.read_parquet(f'{RAW}/trend/coins_1h.parquet'); C=cutc(C); Z={}
for k in C:
    s=C[k].dropna(); a=s.index[0].ceil('D'); q=s.reindex(pd.date_range(a,C.index[-1].floor('D'),freq='h')).ffill(); p=q.values; N=(len(p)-1)//24; p=p[:24*N+1]; r=p[1:]/p[:-1]-1; v=vols(p); W,_,_=books(p,ma=False,step=24); f=lambda w:pd.Series(np.prod(1+(w*r-np.abs(np.diff(w,prepend=0.))*(.0008+.02*v)).reshape(N,24),1)-1); x,y=f(W.mean(0)),f(W[[0,6,12,18]].mean(0)); u=slice(31,None); z=diff(x[u],y[u],pd.Series(0.,x.index)[u],B=1000); Z[k]=dict(fall_smaller_by=z['fall_smaller_by'],fall_4=float(100*mdd(y[u])),return_gain=z['return_gain'],se=z['se'],days=N)
O['coins']=Z; print(pd.DataFrame(Z).T.round(2)); print('coins with smaller fall',sum(v['fall_smaller_by']>0 for v in Z.values()))
# future blind and planted: a planted 4-hour stagger that only hour 3 would catch is not needed; change later prices
p2=ph.copy(); p2[50000:]*=1.5; W2,_,_=books(p2,step=24,ma=False); W,_,_=books(ph,ma=False,step=24); print('future blind',np.abs(W[:,:50000]-W2[:,:50000]).max())
json.dump(clean(O),open(OUT+'split.json','w'),indent=1)
