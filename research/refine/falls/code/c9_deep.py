"""Correction cycle 2: 90-day puts 20% under the price on held coins (= deep calls held instead of coins), volatility 2% dearer than the smile file (real trades), and Ether as the second market."""
import re; from base import *
src=open('/home/user/mint/research/refine/falls/code/c8_calls.py').read(); head=src[:src.index("O={}; base=b[A:]")]; exec(head.split('"""',2)[2].split('\n',1)[1])
O={}; base=b[A:]; cc=c[A:]; J=boot(len(base),1000)
def same_fall_boot(x,z,cv):
    d=[]
    for j in J[:600] if len(x)>=J.shape[1] else []: q=lambda k:mdd(scale(z[j],cv[j],k)); k=solve(q,mdd(x[j])); d.append(100*(cagr(x[j])-cagr(scale(z[j],cv[j],k))))
    d=np.array(d); return dict(middle=float(np.median(d)),range90=[float(np.quantile(d,u)) for u in(.05,.95)],share_above_0=float((d>0).mean()))
def judge(h,base,cc):
    x=base+h; f=fair(x,base,cc,B=1000); n=len(x)//2; sf=lambda a,z,v:float(100*(cagr(a)-cagr(scale(z.values,v.values,solve(lambda k:mdd(scale(z.values,v.values,k)),mdd(a)))))); 
    return dict(net_a_year=float(36500*h.mean()),ret=float(100*cagr(x)),fall=float(100*mdd(x)),at_equal_swing=f['equal_vol_gain_pts'],se=f['equal_vol_se'],p_swing=float(.5*(1-erf(f['equal_vol_gain_pts']/f['equal_vol_se']/2**.5))),same_fall_past=sf(x,base,cc),same_fall_histories=same_fall_boot(x.values,base.values,cc.values),halves=[sf(x[s],base[s],cc[s]) for s in(slice(0,n),slice(n,None))])
for nm,k,t,f,hs in(('30 days at the money (main form of the plan)',1.,30,1.02,.01),('90 days, strike 80% (cycle 2)',.8,90,1.02,.01),('90 days, strike 80%, double option cost',.8,90,1.02,.02),('30 days, strike 80%',.8,30,1.02,.01),('90 days, strike 70%',.7,90,1.05,.01)):
    h,r,_=put(k,t,f,hs); O['MINT, '+nm]=judge(h,base,cc)|dict(payback=r); print(nm,clean(O['MINT, '+nm]))
# where did the 90-day form earn: by fall
h,_,_=put(.8,90,1.02); O['points the 90-day form added in each fall of 6% or more since 2019']={f'{base.index[i].date()} to {base.index[q].date()}':float(100*h.iloc[i:q+1].sum()) for i,q,j,d in episodes(base,.06)}; O['best 5 days of the put, share of nothing: sum of its best 5 days and of all days']=[float(100*h.nlargest(5).sum()),float(100*h.sum())]
print(clean(list(O.items())[-2:]))
# Ether: MINT's Bitcoin rule on ether, half the account, same gold half
e=pd.read_parquet(f'{RAW}/trend/coins_1h.parquet').ETH.dropna(); e=cutc(e); D=pd.date_range('2019-06-04','2025-06-30'); g6=pd.date_range('2019-01-02',END,freq='6h'); pe=e.reindex(e.index.union(g6)).ffill().reindex(g6).values; W,_,_=books(pe,ma=False); n6=len(pe)-1; r6=np.diff(pe)/pe[:-1]; wb=W.mean(0); v=np.zeros(n6)
for hh_ in range(4): s_=pe[:-1][hh_::4]; v[hh_::4]=ewsd(np.r_[np.nan,s_[1:]/s_[:-1]-1])
x6=.5*wb*r6-.5*np.abs(np.diff(wb,prepend=0.))*(.0008+.02*np.nan_to_num(v,nan=.05)); de=g6[:-1:4]; PA=account(M,m,parts=True,start=None); eb=pd.Series(x6.reshape(-1,4).sum(1),de)+(PA.gold+PA.gold_cost+PA.gold_cash+PA.funding).reindex(de); b2=eb.reindex(D); cc2=c.reindex(D)
q=cutc(pd.read_csv(f'{RAW}/volopt/skew_ETH.csv',index_col=0,parse_dates=True)); q=q.reindex(D).ffill().bfill(); p=pd.Series(pe[:-1:4],de); pn=pd.Series(pe[4::4],de); w=pd.Series(wb[::4],de); J=boot(len(b2),1000)
for nm,k,t in(('30 days at the money',1.,30),('90 days, strike 80%',.8,90)): h,r,_=put(k,t,1.02); O['Ether instead of Bitcoin, '+nm]=judge(h,b2,cc2)|dict(payback=r); print('ETH',nm,clean(O['Ether instead of Bitcoin, '+nm]))
json.dump(clean(O),open(OUT+'calls2.json','w'),indent=1)
