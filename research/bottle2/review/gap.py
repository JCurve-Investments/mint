"""Reviewer's own build of the token gap. Per GLD session: price of the token at 16:00 and 17:00 New York from single trades, gold per ounce, dollars per tether, and fills for $1k/$5k/$25k from the aggressor-side trades after 17:00."""
import numpy as np,pandas as pd,sys
END=pd.Timestamp('2025-07-01')
def gold():
    g=pd.read_csv('/tmp/e8/raw/b1/GLD.csv',index_col=0,parse_dates=True); g=g[(g.index<END)&(g.index>='2020-03-01')]
    h=pd.read_excel('/tmp/bk/gld_holdings.xlsx',sheet_name='US GLD Historical Archive'); h=h.iloc[:,[0,2]]; h.columns=['d','z']; h['d']=pd.to_datetime(h.d,format='%d-%b-%Y',errors='coerce'); h=h[h.d<END].dropna(subset=['d']); z=pd.to_numeric(h.z.astype(str).str.replace(r'[$,]','',regex=True),errors='coerce').set_axis(h.d).sort_index().dropna()
    # ounces known the evening BEFORE only, carried on with the fund's fee of .40% a year
    zz=z.reindex(g.index).ffill().shift(1)*(1-.004/365.); return g,zz,z.reindex(g.index)
def ny(days,hm): return (pd.DatetimeIndex(days)+pd.Timedelta(hm)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None).as_unit('ms')
def bars():
    """tether in dollars from two bitcoin markets; hourly bars stamped by opening hour -> known an hour later"""
    f=lambda n:(lambda x:x[x.index<END].close)(pd.read_csv(f'/tmp/ext/{n}',index_col=0,parse_dates=True)); r=(f('coinbase_btcusd_1h.csv')/f('binance_btcusdt_1h.csv')).dropna(); r.index=(r.index+pd.Timedelta('1h')).as_unit('ms'); return r.clip(.9,1.1).rolling(3,min_periods=1).median()
def trades(ex):
    if ex=='bin': d=pd.read_parquet('/tmp/bk/review/bin.parquet',columns=['t','p','q','m']); return d.t.values.astype('datetime64[ms]').astype('int64'),d.p.values,d.q.values,d.m.values
    d=pd.read_csv('/tmp/bk/review/kr_PAXGUSD/t.csv',header=None,names=['t','p','q','s','id']).drop_duplicates('id').sort_values(['t','id']); return (d.t.values*1000).astype('int64'),d.p.values,d.q.values,(d.s=='s').values
def asof(r,T): return r.reindex(T,method='ffill',tolerance=pd.Timedelta('6h')).values
def build(ex,late='17:00:00'):
    t,p,q,sold=trades(ex); g,z,z0=gold(); D=g.index[g.index>='2020-08-28']; O=pd.DataFrame(index=D); O['G']=g.close[D]/z[D]; O['Go']=g.open[D]/z[D]; O['Glook']=g.close[D]/z0[D]; O['gld']=g.close[D]; O['gldo']=g.open[D]
    u=bars() if ex=='bin' else None; O=O[D<=pd.Timestamp('2025-06-30')]; D=O.index
    for nm,hm in(('10','10:00:00'),('16','16:00:00'),('17',late)):
        T=ny(D,hm); T0=T.astype('int64').values; i=np.searchsorted(t,T0,'left')-1; ok=(i>=0)&(i<len(t)); O['p'+nm]=np.where(ok,p[i],np.nan); O['age'+nm]=(T0-t[i])/60000; O['u'+nm]=asof(u,T) if u is not None else 1.
        # middle of last aggressor buy and last aggressor sell
        ib=np.where(~sold)[0]; js=np.where(sold)[0]; a=p[ib[np.clip(np.searchsorted(t[ib],T0,'left')-1,0,None)]]; b=p[js[np.clip(np.searchsorted(t[js],T0,'left')-1,0,None)]]; O['mid'+nm]=(a+b)/2; O['hs'+nm]=(a-b)/(a+b)
        for side,m in(('b',~sold),('s',sold)):
            k=np.where(m)[0]; tt,pp,nn=t[k],p[k],(p*q)[k]; j=np.searchsorted(tt,T0,'left')
            for X in(1000,5000,25000):
                f=np.full(len(D),np.nan); w=f.copy()
                for n,a in enumerate(j):
                    c=0.;qty=0.;e=a; lim=T0[n]+4*3600000   # give up after four hours
                    while e<len(tt) and c<X and tt[e]<=lim: y=min(nn[e],X-c); c+=y; qty+=y/pp[e]; e+=1
                    if c>=X-1e-6: f[n]=c/qty; w[n]=(tt[e-1]-T0[n])/60000
                O[f'{side}{nm}_{X//1000}']=f; O[f'w{side}{nm}_{X//1000}']=w
    O.to_parquet(f'/tmp/bk/review/gap_{ex}.parquet'); return O
if __name__=='__main__':
    O=build(sys.argv[1]); print(len(O),O.isna().mean()[lambda x:x>0]); print(O[['age16','age17']].describe(percentiles=[.5,.9,.99]).round(1))
