"""Test A engine. usage: opt.py design | look | (import)"""
import sys,glob,json,numpy as np,pandas as pd
from scipy.special import ndtr
from scipy import stats
D='/home/user/w/data/r2/runaway2/';OUT='/home/user/w/r/research/grand2/runaway2/out/';RUN='/home/user/w/run/r2/runaway2/'
CAP=2500.
def tick(p): return np.where(p<.005-1e-9,.0001,.0005)
def bs(S,K,T,v,c):
    sq=v*np.sqrt(T);d1=(np.log(S/K)+.5*sq*sq)/sq;d2=d1-sq;C=S*ndtr(d1)-K*ndtr(d2);return np.where(c,C,C-S+K),np.where(c,ndtr(d1),ndtr(d1)-1)
def ivol(V,S,K,T,c):
    lo=np.full(len(V),.02);hi=np.full(len(V),12.)
    for _ in range(45):
        m=(lo+hi)/2;u=bs(S,K,T,m,c)[0]<V;lo=np.where(u,m,lo);hi=np.where(u,hi,m)
    m=(lo+hi)/2;m[(m<.03)|(m>11.5)]=np.nan;return m
def load(cur,a,b):
    F=[f for f in sorted(glob.glob(D+('btc/trades/' if cur=='BTC' else 'eth/')+'*.parquet')) if a<=f[-18:-8]<=b];assert not F or max(f[-18:-8] for f in F)<='2025-06-30'
    x=pd.concat([pd.read_parquet(f).reindex(columns=['timestamp','price','mark_price','instrument_name','index_price','direction','amount','block_trade_id','combo_id','liquidation']) for f in F],ignore_index=True)
    x=x[~x.instrument_name.str.contains('USDC')].sort_values('timestamp',kind='stable').reset_index(drop=True)
    p=x.instrument_name.str.split('-',expand=True);x['K']=p[2].str.replace('d','.').astype(float);x['call']=p[3]=='C';u=p[1].unique();x['exp']=p[1].map({z:pd.to_datetime(z,format='%d%b%y').value//10**6+8*3600000 for z in u})
    x['mark']=x.mark_price.astype(float).where(lambda z:np.isfinite(z)&(z>0));x['T']=(x.exp-x.timestamp)/31557600000.;x['cur']=cur
    x['plain']=x.block_trade_id.isna()&x.combo_id.isna();return x[x['T']>0].reset_index(drop=True)
def prep(x):
    """fair price and delta with the index of 60 seconds earlier"""
    ts=x.timestamp.values;S=x.index_price.values;j=np.searchsorted(ts,ts-60000,'right')-1;S0=np.where(j>=0,S[np.maximum(j,0)],np.nan)
    m=x.mark.values;c=x.call.values;K=x.K.values;T=np.maximum(x['T'].values,1e-7);v=ivol(np.nan_to_num(m*S),S,K,T,c);f,_=bs(S0,K,T,v,c);_,dl=bs(S,K,T,v,c)
    # no volatility solves the mark (deep in the money): move it one for one with the coin
    bad=~np.isfinite(v);itm=np.where(c,S>K,S<K);dl=np.where(bad,np.where(itm,np.where(c,1.,-1.),0.),dl);f=np.where(bad,m*S+dl*(S0-S),f);x['fair']=f/S0;x['delta']=dl;x['iv']=v;return x
def spread(x):
    q=x[x.plain&x.mark.notna()];cl=np.digitize(q.mark,BIN);return (q.price-q.mark).abs().groupby(cl).median().reindex(range(len(BIN)+1)).ffill().bfill().values
BIN=np.array([.0005,.001,.002,.005,.01,.02,.05])
def settle(x):
    t=x.timestamp.values;S=x.index_price.values;o={}
    for e in x.exp.unique():
        a,b=np.searchsorted(t,[e-1800000,e]);o[e]=S[a:b].mean() if b>a else np.nan
    return o
def fee(p,r=.0003): return np.minimum(r,.125*p)
def fills(x,d,sell=False,cap=CAP,seed=None):
    """bid at (1-d) x fair, filled by taker sells beyond it; sell=True: offer at (1+d) x fair, filled by taker buys"""
    f=x.fair.values;P=f*(1+d) if sell else f*(1-d);k=tick(P);P=np.ceil(P/k-1e-9)*k if sell else np.floor(P/k+1e-9)*k
    ok=x.plain.values&np.isfinite(f)&(P>=.0001-1e-12)&((x.direction=='buy') if sell else (x.direction=='sell')).values&((x.price.values>P+1e-9) if sell else (x.price.values<P-1e-9))&(x['T'].values>600/31557600)
    q=x.loc[ok].assign(P=P[ok]);g=q.groupby(['instrument_name','timestamp'],sort=False);r=g.first();r['amt']=g.amount.sum()/2;r['print']=g.price.last();return r.reset_index().sort_values('timestamp',kind='stable')
def outcomes(x,r,hs,st,exit,sell=False,mu=1,cap=CAP):
    """dollars a fill; sg=+1 bought, -1 sold"""
    sg=-1 if sell else 1;B=x._by if hasattr(x,'_by') else None;R=[];free={}
    for q in r.itertuples():
        if free.get(q.instrument_name,0)>q.timestamp: continue
        S=q.index_price;P=q.P;n=min(q.amt,cap/(P*S));tt,mm,ss=B[q.instrument_name];te=q.exp
        i=np.searchsorted(tt,q.timestamp+300000) if exit=='X5' else len(tt)
        while i<len(tt) and not np.isfinite(mm[i]): i+=1
        c=mu*(fee(P)*S+abs(q.delta)*S*.0005)
        if i<len(tt) and tt[i]<=q.timestamp+86400000:
            m=mm[i];S1=ss[i];tx=tt[i];h=max(hs[np.digitize(m,BIN)],float(tick(m)));V=max(m-sg*mu*h,0);v=V*S1;c+=mu*(fee(V)*S1+abs(q.delta)*S1*.0005)
        else:
            S1=st.get(te,np.nan);tx=te
            if not np.isfinite(S1): continue
            v=max((S1-q.K) if q.call else (q.K-S1),0);c+=mu*(np.minimum(.00015*S1,.125*v)+abs(q.delta)*S1*.0005)
        pnl=n*(sg*(v-P*S)-sg*q.delta*(S1-S)-c);free[q.instrument_name]=tx
        R.append((q.cur,q.timestamp,q.instrument_name,q.K,q.call,(te-q.timestamp)/86400000,P,q.mark,q.print,n,n*P*S,pnl,tx,q.liquidation is not None and q.liquidation==q.liquidation,q.delta,q.amt*2*P*S))
    return pd.DataFrame(R,columns='cur ts name K call dte P mark print n prem pnl tx liq delta avail'.split())
def data(a,b):
    X={}
    for c in('BTC','ETH'):
        x=prep(load(c,a,b));object.__setattr__(x,'_by',{k:(g.timestamp.values,g.mark.values,g.index_price.values) for k,g in x.groupby('instrument_name',sort=False)});X[c]=(x,settle(x))
    return X
def test(X,hs,d,exit,sell=False,mu=1,cap=CAP):
    return pd.concat([outcomes(x,fills(x,d,sell),hs[c],st,exit,sell,mu,cap) for c,(x,st) in X.items()],ignore_index=True)
def stat(r,a,b,txt=''):
    s=r.groupby(pd.to_datetime(r.ts,unit='ms').dt.floor('D')).pnl.sum().reindex(pd.date_range(a,b),fill_value=0.);n=len(s);se1=s.std()*n**.5;k=s.groupby(np.arange(n)//5).sum();se5=k.std()*len(k)**.5;t=s.sum()/max(se1,se5) if se1>0 else 0
    o=dict(fills=len(r),prem=r.prem.sum(),ret=100*r.pnl.sum()/max(r.prem.sum(),1),usd_year=s.sum()/n*365.25,se_year=max(se1,se5)/n*365.25,t=t,p=float(stats.t.sf(t,len(k)-1)),no5=(s.sum()-s.nlargest(5).sum())/n*365.25,worst=s.min(),best=s.max(),win=(r.pnl>0).mean())
    if txt: print(f"{txt:34s} fills {o['fills']:6d} premium ${o['prem']:9.0f} return {o['ret']:6.1f}% $/yr {o['usd_year']:9.0f} ({o['se_year']:7.0f}) t {t:5.2f} p {o['p']:.4f} no5 {o['no5']:9.0f} worst day {o['worst']:7.0f} best {o['best']:7.0f} win {o['win']:.2f}",flush=True)
    return o,s
if __name__=='__main__' and sys.argv[1]=='design':
    A,Z='2024-11-21','2025-02-28';X=data(A,Z);HS={c:spread(x) for c,(x,_) in X.items()};json.dump({c:list(map(float,h)) for c,h in HS.items()},open(OUT+'halfspread.json','w'));print('half spread by class',{c:h.round(5).tolist() for c,h in HS.items()});O={}
    for sell in(False,True):
        for d in(.2,.3,.5):
            for e in('X5','XE'):
                for mu in(1,2): O[f"{'offer' if sell else 'bid'} {d} {e} x{mu}"]=stat(test(X,HS,d,e,sell,mu),A,Z,f"{'offer' if sell else 'bid'} {d} {e} cost x{mu}")[0]
    json.dump(O,open(OUT+'a_design.json','w'),indent=1,default=float)
