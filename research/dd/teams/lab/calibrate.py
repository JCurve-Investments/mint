import sys;sys.path.insert(0,"/home/user/mint/research/dd/teams/lab")
import lab;from lab import *
def st(M,x):
  z=pd.Series(M.r6.reshape(-1,4).sum(1)[-1460:]);y=z.abs();v=z.rolling(60).std()*19.1;i=np.flatnonzero(M.dec);g=pd.Series(np.diff(np.log(M.pg[i])));c=rf(M).values;x=np.asarray(x);w=mint(M)
  return dict(ret=100*cagr(x),sharpe=x.mean()/x.std()*365**.5,fall=100*mdd(x),vol=x.std()*1910.5,btcvol=z.std()*19.1,kurt=z.kurt(),k6=pd.Series(M.r6).kurt(),a1=y.autocorr(1),a5=y.autocorr(5),a20=y.autocorr(20),a60=y.autocorr(60),VR60=z.rolling(60).sum().var()/60/z.var(),v05=v.quantile(.05),v95=v.quantile(.95),btcret=np.log(M.p6[-1]/M.p6[-5841])/4,gret=np.log(M.pg[-1]/M.pg[-1461])/4,gvol=g.std()*252**.5,gkurt=g.kurt(),ga5=g.abs().autocorr(5),gVR=g.rolling(60).sum().var()/60/g.var(),holdb=w["wb"].mean(),holdg=w["wg"].mean(),fund=M.fund.mean(),worstday=-100*x.min(),rpf=(np.log1p(x).mean()-np.log1p(c).mean())*365/mdd(x),turn=np.abs(np.diff(w["wb"])).sum()/M.n*365/2)
R=dd.real();rows=[]
def cut(a):
  from types import SimpleNamespace as NS
  return NS(p6=R.p6[4*a:4*(a+N)+1],t6=R.t6[4*a:4*(a+N)+1],pg=R.pg[a:a+N],dec=R.dec[a:a+N],ir=R.ir[a:a+N],fund=R.fund[a:a+N],n=N,days=R.days[a:a+N],r6=R.r6[4*a:4*(a+N)],name="cut")
for a in range(0,R.n-N+1,60): M=cut(a);rows.append(st(M,account(M,mint(M),start=M.days[WARM]).values))
re=pd.DataFrame(rows);n=int(sys.argv[1]);cs=sys.argv[2].split(",") if len(sys.argv)>2 else ["0 base"]
T=pd.DataFrame({"r10":re.quantile(.1),"r50":re.median(),"r90":re.quantile(.9)})
for c in WORLDS:
  if any(c.startswith(k+" ") for k in cs):
    q=pd.DataFrame([st(M,acct(M,mint(M)).values) for M in (world(c,1000000+i) for i in range(n))])
    T[c[:2]+"50"]=q.median()
    if len(cs)<3: T[c[:2]+"10"]=q.quantile(.1);T[c[:2]+"90"]=q.quantile(.9);T["mean"]=q.mean()
print(T.round(3).to_string())
