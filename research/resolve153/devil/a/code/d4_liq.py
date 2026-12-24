"""Devil A: dollar liquidity (Fed assets - Treasury account - reverse repo), 13-week growth, Bitcoin held 63 days; and SCALE1-PROOF on shares and indexes. Own code."""
from d2_cash import *; from d3_pool import chance
q=lambda n:pd.to_numeric(pd.read_csv(f"/tmp/e8/raw/income/fred_{n}.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()
W,G,O=q("WALCL"),q("WTREGEN"),q("RRPONTSYD"); d=pd.date_range("2008-01-01","2025-06-30"); u=lambda s,k:s.groupby(s.index+pd.Timedelta(days=k)).last().reindex(d).ffill()
s=1000. if W.median()>1e5 and O.median()<1e4 else 1.; L=(u(W,1)-u(G,1)*(1000. if G.median()<1e4 else 1.)-u(O,1).fillna(0)*s); M=X.best; px=PX.btc.reindex(ix).fillna(0); v=(px**2).ewm(halflife=20,min_periods=20).mean()**.5
def bookb(w,extra=0):
    x=np.log(L).diff(7*w); z=((x-x.shift(1).rolling(730,min_periods=250).mean())/x.shift(1).rolling(730,min_periods=250).std()).clip(-2.5,2.5).reindex(ix); h=(z.rolling(21,min_periods=1).mean()*.1/365**.5/v).clip(-1.5,1.5).fillna(0); h=h.where(np.arange(len(h))%21==0).ffill().fillna(0).shift(1+extra).fillna(0); return h*px-h.diff().abs().fillna(0)*.001
def acc(b): return M+b*min(1,.2*M.std()/b.std())
for w in (4,6,8,10,13,16,20,26,39,52): b=bookb(w); print(w,"weeks: alone",round(b.mean()/b.std()*365**.5,2),"beside MINT",gain(acc(b),M,"2015-09-19"))
b=bookb(13); print("halves of 13 weeks",gain(acc(b),M,"2015-09-19","2020-06-30"),"|",gain(acc(b),M,"2020-07-01")); print("chance with the average neighbour instead of the best-looking 13:",chance(.05,.17))
import sys; sys.path.insert(0,"."); from d1_mom import load,fix
O_,K=load(); D_=[]
for m,p in O_.items():
    p=fix(p).ffill(); l=np.log(p); r=l.diff().clip(-.3,.3).fillna(0); on=(p.rolling(50).mean()>p.rolling(200).mean()).values; v6=(r**2).rolling(60,min_periods=20).mean().values**.5*10**.5; vv=(r**2).ewm(halflife=20,min_periods=20).mean()**.5; f=np.zeros(len(p)); st=False;ar=False;p0=mm=0.; lv=l.values
    for i in range(200,len(p)):
        if not on[i]: st=ar=False; continue
        if not st: st=True; p0=lv[i]; mm=v6[i]; ar=False; f[i]=.5; continue
        ar=ar or lv[i]-p0>=mm; f[i]=1. if ar else .5
    sz=(.12/252**.5/vv).clip(upper=1).fillna(0); g=lambda F:(lambda h:h*r-h.diff().abs().fillna(0)*.0005)((sz*F).shift(2).fillna(0)); a,c=g(pd.Series(f,p.index)),g(pd.Series(on.astype(float),p.index)); a,c=a[250:],c[250:]; D_.append((a.mean()/a.std()-c.mean()/c.std())*252**.5)
D_=np.array(D_); print("SCALE1-PROOF, 50/200 half, foreign shares and indexes; theirs -.003 (.007) on both rules:",round(np.nanmean(D_),3),"markets",len(D_))
