"""Engines and statistics for B1-B4. Paper research; nothing dated 1 July 2025 or later is read.
Clock: exchange form 00:00 UTC, regulated form 16:00 New York; all series are daily returns."""
import sys, io, contextlib; sys.dont_write_bytecode=True
G='/home/user/w/r/research/'; sys.path[:0]=[G+'grand/review2']
import engine as X, numpy as np, pandas as pd, importlib.util
from engine import btc_hold,gold_hold,mint,tbill,DAYS,ew,gld,btc
T=pd.Timestamp; END=T('2025-06-30'); D20=pd.date_range('2020-01-01',END); TB=tbill()
_s=importlib.util.spec_from_file_location('reg',G+'grand2/review/challenger/code/eng.py'); R=importlib.util.module_from_spec(_s); _s.loader.exec_module(R)
SPEEDS=(15,30,60,120)
def shift(x,t,lvl):                      # same daily shape, average above bills set to lvl points a year
    e=x-t; return t+e-e['2020':].mean()+lvl/36500
# ---------- trend, exchange form: list of speeds -> stacked holdings (traded net)
def W_ex(looks=(30,),ma=200,**k): return np.vstack([btc_hold(look=l,ma=ma,**k) for l in looks])
# ---------- trend, regulated form (fund at 16:00 New York, share-market days)
def reg_w(look=30,ma=200,h=16):
    s=R.at(h-1); f=R.at(h).values; days=R.CAL.isin(R.SES); v=(R.ewv(s)*365**.5).values; m=s.rolling(ma).mean().values if ma else None; s=s.values
    H=np.zeros(len(s)); a=0.; eq=pk=1.; was=False
    for i in range(len(s)):
        if i: eq*=1+a*(f[i]/f[i-1]-1); pk=max(pk,eq)
        if days[i] and i>=look:
            low=bool(ma) and m[i]==m[i] and s[i]<m[i]; w=0.
            if s[i]>s[i-look]: w=min(min(1,.4/v[i])*(.5 if low else 1)*(.5 if eq<.85*pk else 1),.85)
            if (w==0 and a>0) or abs(w-a)>.2 or (ma and low!=was and w!=a): a=w
            was=low
        H[i]=a
    return pd.Series(H,R.CAL)
_rs=R.reserve(); RES_=(_rs.pure.reindex(R.CAL).fillna(0)+R.bill); RES=shift(RES_,R.bill,.5)            # reserve at +.5 on its own money
def reg_acct(w,wg,idle=None,mult=1.): return R.account(w,wg,RES if idle is None else idle,R.at(16),mult=mult)
RG=R.gold()
_c=pd.read_csv(R.DD+'SHRIX.csv',index_col=0,parse_dates=True); _c=_c[_c.index<=END]; CAT_=((_c.close+_c['div'])/_c.close.shift(1)-1).reindex(R.CAL).fillna(0); CAT=shift(CAT_,R.bill,3.0)
BL=R.bill
_k=pd.read_csv(G+'grand3/crash/out/daily_bo.csv',index_col=0,parse_dates=True); KC_=_k.b_C.reindex(DAYS).fillna(0); KB_=_k.b_base.reindex(DAYS).fillna(0)
OLD=pd.read_csv(G+'grand2/forced2/out/daily.csv',index_col=0,parse_dates=True).b_coin_pairs_unhedged.reindex(DAYS).fillna(0)
def crash(net=.5):                       # points a year above bills on 10% ready dollars; fills shrunk evenly
    gross=net+10*float(BL['2020':].mean())*365; return KC_*gross/(100*KC_['2020':].mean()*365)
# ---------- statistics
def stats(x,t=None):
    t=(BL if t is None else t).reindex(x.index); e=(1+x).cumprod(); y=len(x)/365; d=x-t; f=1-e/np.maximum(e.cummax(),1)
    return dict(ret=round(100*(e.iloc[-1]**(1/y)-1),1),fall=round(100*f.max(),1),swing=round(100*d.std()*365**.5,1),sharpe=round(d.mean()/d.std()*365**.5,2))
def cagr(x): return 100*(np.prod(1+x,axis=-1)**(365/x.shape[-1])-1)
def fall(x): e=np.cumprod(1+x,axis=-1); return 100*(1-e/np.maximum(np.maximum.accumulate(e,-1),1)).max(-1)
def scale_to_fall(b,t,f):                # share of b with bills that has worst fall f; may exceed 1 (borrowing at the bill rate)
    lo,hi=0.,4.
    for _ in range(40):
        m=(lo+hi)/2
        if fall(t+m*(b-t))<f: lo=m
        else: hi=m
    return lo
def rng_ix(n,B,L,seed): g=np.random.default_rng(seed); return ((g.integers(0,n,(B,n//L+1))[:,:,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
def versus(x,b,B=2000,L=91,seed=11,falls=True):
    """x against the rival b scaled with bills: same daily swing, and same worst fall. Points a year. p one-sided."""
    x,b=x.align(b,join='inner'); t=BL.reindex(x.index).values if x.index[0]>=BL.index[0] else TB.reindex(x.index).values
    x,b=x.values,b.values; J=rng_ix(len(x),B,L,seed)
    sw=lambda x,b,t:((x-t).mean(-1)*(b-t).std(-1)/(x-t).std(-1)-(b-t).mean(-1))*36500*((x-t).std(-1)/(b-t).std(-1))   # at x's swing
    g=float(sw(x,b,t)); z=sw(x[J],b[J],t[J]); out=dict(same_swing=round(g,2),se=round(float(z.std()),2),p=round(float((z-z.mean()>=g).mean()),4))
    k=scale_to_fall(b,t,fall(x)); out['same_fall']=round(float(cagr(x)-cagr(t+k*(b-t))),2); out['share_same_fall']=round(k,2)
    if falls:
        q=[]
        for j in J[:300]: tt=t[j]; xx=x[j]; bb=b[j]; q.append(cagr(xx)-cagr(tt+scale_to_fall(bb,tt,fall(xx))*(bb-tt)))
        q=np.array(q); out['same_fall_90']=[round(float(np.quantile(q,a)),1) for a in(.05,.95)]; out['same_fall_p']=round(float((q-q.mean()>=out['same_fall']).mean()),3)
    return out
def holm(p):
    o=np.argsort(p); r=np.empty(len(p)); m=0.
    for i,j in enumerate(o): m=max(m,min(1,(len(p)-i)*p[j])); r[j]=m
    return r
