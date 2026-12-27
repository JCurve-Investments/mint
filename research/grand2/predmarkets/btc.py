"""Test B: Bitcoin contracts against a fair value from Binance minutes. usage: btc.py design|late [k]
Fair value: price at the last finished minute, volatility = root mean square minute return over the last 24 hours and 7 days (mean of the two variances), tails from the pooled scaled returns of the 180 days before the contract's month."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from lib import *
P=pd.read_parquet(D+'btc/btc1m.parquet').c; P=P.reindex(pd.date_range(P.index[0],P.index[-1],freq='min')).ffill()
lp=np.log(P.values); r2=np.r_[0,np.diff(lp)**2]; cs=np.r_[0,np.cumsum(r2)]; T0=P.index[0].value//60_000_000_000 if P.index.unit=='ns' else int(P.index[0].timestamp()//60)
def var(i): return .5*(cs[i+1]-cs[i+1-1440])/1440+.5*(cs[i+1]-cs[i+1-10080])/10080
HZ=[5,15,30,60,120,240,480,960,1440,2880,5760,10080]
_q={}
def tail(month,h):
    """sorted scaled returns over h minutes, seen before the month"""
    k=(month,h)
    if k not in _q:
        e=int(pd.Timestamp(month+'-01',tz='UTC').timestamp()//60)-T0; s=np.arange(e-180*1440,e-h,max(5,h//24)); s=s[s>10080]
        _q[k]=np.sort((lp[s+h]-lp[s])/np.sqrt(var(s)*h))
    return _q[k]
def fair(ts,close,lo,hi):
    """chance that lo <= price < hi at close; last finished minute before ts"""
    out=np.full(len(ts),np.nan); i=(ts//60).astype(int)-T0; c=np.round(close/60).astype(int)-T0; h=np.maximum(c-i,1); mon=pd.to_datetime(ts,unit='s').strftime('%Y-%m')
    hz=np.array(HZ)[np.abs(np.log(h[:,None]/np.array(HZ)[None])).argmin(1)]; sd=np.sqrt(var(i)*h)
    for m,z in set(zip(mon,hz)):
        j=np.flatnonzero((mon==m)&(hz==z)); q=tail(m,z); F=lambda x: np.searchsorted(q,x)/len(q)
        a=np.where(np.isnan(lo[j]),0,F((np.log(np.where(np.isnan(lo[j]),1,lo[j]))-lp[i[j]])/sd[j])); b=np.where(np.isnan(hi[j]),1,F((np.log(np.where(np.isnan(hi[j]),1,hi[j]))-lp[i[j]])/sd[j])); out[j]=b-a
    return out
if __name__=='__main__':
    which=sys.argv[1]; M=markets(); D0=pd.Timestamp('2024-07-01',tz='UTC'); M=M[M.series.isin((sys.argv[3] if len(sys.argv)>3 else 'BTC,BTCD').split(','))]; M=M[M.close<D0] if which=='design' else M[M.close>=D0]
    M['lo']=pd.to_numeric(M.lo,errors='coerce').astype(float);M['hi']=pd.to_numeric(M.hi,errors='coerce').astype(float); M=M[(M.lo.notna()|M.hi.notna())&((M.close-M.open).dt.days<=10)]
    ep=(M.close.dt.as_unit('s').astype('int64')).values; px=P.values[np.minimum(np.round(ep/60).astype(int)-T0,len(P)-1)]
    y=((np.isnan(M.lo)|(px>=M.lo))&(np.isnan(M.hi)|(px<M.hi+.01))).values; print(which,'contracts',len(M),'events',M.event.nunique(),'outcome agrees with Binance %.4f'%((M.result=='yes')==y).mean())
    t=cached(which); t=t[t.ticker.isin(set(M.ticker))].copy(); j=M.set_index('ticker').loc[t.ticker.astype(str)]
    ts=t.ts.dt.as_unit('s').astype('int64').values; f=fair(ts,t.close.dt.as_unit('s').astype('int64').values,j.lo.values,j.hi.values); t['fv']=100*np.where(t.yes,f,1-f)   # value of the taker's side
    t=t[(t.hrs>=.1)&t.fv.notna()]
    b=pd.cut(t.fv,[-1,2,5,10,20,35,50,65,80,90,95,98,101]); print('fair value check (every trade)\n',t.groupby(b,observed=True).agg(n=('c','size'),fair=('fv','mean'),price=('c','mean'),won=('win',lambda s:100*s.mean())).round(1).to_string())
    m,s,k=cl(100*t.win-t.c,np.ones(len(t)),t.event);print('takers gross a contract %.2f (%.2f)'%(m,s)); X=np.c_[t.fv-t.c]; w=(100*t.win-t.c).values
    # signal at one trade, entry at the next trade of the same side within the hour, value recomputed at the entry is NOT used
    x=t.sort_values(['ticker','yes','ts'],kind='stable'); g=x.groupby(['ticker','yes'],observed=True); x['c2']=g.c.shift(-1);x['n2']=g.n.shift(-1);x['t2']=g.ts.shift(-1); x['h']=x.ts.dt.floor('h'); x['edge']=x.fv-x.c-tfee(x.c)
    x=x[((x.t2-x.ts)<=pd.Timedelta('1h'))&((x.c2-x.c).abs()<=3)]; R=[]
    for kk in ([2,4,6,10] if len(sys.argv)<3 else [float(sys.argv[2])]):
        z=x[x.edge>kk].drop_duplicates(['ticker','yes','h']); gr=100*z.win-z.c2; n=gr-tfee(z.c2)
        m,s,_=cl(n/z.c2*100,np.ones(len(z)),z.day); m2,s2,d=cl(n,np.ones(len(z)),z.day); m3,s3,_=cl(gr,np.ones(len(z)),z.day); wz=np.minimum(z.n2*.25,200); m4,s4,_=cl(n,wz,z.day)
        R.append(dict(rule='taker',k=kk,bets=len(z),events=z.event.nunique(),days=d,model_edge=z.edge.mean(),gross_c=m3,net_c=m2,se=s2,net_c_sizew=m4,se_w=s4,ret_stake=m,ret_se=s))
    # resting: offer the taker's side at the last price q when q-fv>k; strict fill at a later price above q within the hour
    x=t.sort_values(['ticker','yes','ts'],kind='stable'); g=x.groupby(['ticker','yes'],observed=True)
    for kk in ([2,4,6,10] if len(sys.argv)<3 else [float(sys.argv[2])]):
        x['c2']=g.c.shift(-1);x['t2']=g.ts.shift(-1);x['n2']=g.n.shift(-1);z=x[(x.c-x.fv>kk)&((x.t2-x.ts)<=pd.Timedelta('1h'))]
        for nm,v in(('rest strict',z[z.c2>z.c]),('rest touch',z[z.c2>=z.c])):
            v=v.assign(h=v.ts.dt.floor('h')).drop_duplicates(['ticker','yes','h']);n=v.c-100*v.win-mfee(v.c,v.ts); m2,s2,d=cl(n,np.ones(len(v)),v.day); m,s,_=cl(n/(100-v.c)*100,np.ones(len(v)),v.day)
            R.append(dict(rule=nm,k=kk,bets=len(v),events=v.event.nunique(),days=d,model_edge=(v.c-v.fv).mean(),gross_c=m2,net_c=m2,se=s2,ret_stake=m,ret_se=s))
    # regression: does (won - price) follow (fair - price)?
    e=(t.fv-t.c).values; bb=(e*w).sum()/(e*e).sum(); u=pd.factorize(t.day)[0]; G=np.bincount(u,e*(w-bb*e)); print('share of the model gap that comes true: %.2f (%.2f)'%(bb,np.sqrt((G**2).sum())/(e*e).sum()))
    R=pd.DataFrame(R); print(R.round(2).to_string(index=False)); R.to_csv(__file__.rsplit('/',1)[0]+f'/out/btc_{which}.csv',index=False,float_format='%.3f')
