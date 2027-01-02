"""daily panel: {market: (family, ppy, index, price, excess next day, cost)}. Nothing after June 2025."""
import numpy as np,pandas as pd,gc,pickle
TB=pd.to_numeric(pd.read_csv('/tmp/core/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30'].dropna()/100
RT={'CAD':'IR3TIB01CAM156N','CHF':'IR3TIB01CHM156N','INR':'IRSTCI01INM156N','KRW':'IR3TIB01KRM156N','MXN':'IR3TIB01MXM156N','NOK':'IR3TIB01NOM156N','SEK':'IR3TIB01SEM156N','ZAR':'IR3TIB01ZAM156N','NZD':'IR3TIB01NZM156N','JPY':'IR3TIB01JPM156N','EUR':'IR3TIB01EZM156N','GBP':'IR3TIB01GBM156N','USD':'IR3TIB01USM156N','AUD':'IR3TIB01AUM156N'}
def rate(c): s=pd.to_numeric(pd.read_csv(f'/tmp/core/income/fred_{RT[c]}.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()/100; s.index=s.index+pd.DateOffset(months=2); return s[:'2025-06-30']
LOW=('ZT','ZF','ZN','ZB','6A','6B','6C','6E','6J','6M','6N','6S')
def yahoo():
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj','kind']); y['date']=pd.to_datetime(y.date).values.astype('datetime64[ns]'); y=y[(y.date<'2025-07-01')&~y.m.isin(['^VIX','^IRX','GC=F','GLD','DX-Y.NYB','GDXJ'])]; y['p']=y.adj.where(y.adj>0,y.c); O={}
    for m,g in y.groupby('m',observed=True):
        s=g.set_index('date').p.dropna(); s=s[~s.index.duplicated()].sort_index(); s=s[s>0]
        if len(s)<1512: continue
        kd='share' if g.kind.iloc[0]=='share' else 'futfx' if m.endswith(('=F','=X')) else 'fund'; p=s.values.astype(float); dt=np.r_[np.diff(s.index.values)/np.timedelta64(1,'D'),1.]; r=np.r_[p[1:]/p[:-1]-1,0.]; bad=(np.abs(r)>.2)&bool(m.endswith('=X') or m[0]=='6'); r=np.where(bad,0.,r); p=p[0]*np.r_[1.,np.cumprod(1+r[:-1])] if bad.any() else p; t=TB.reindex(s.index,method='ffill').fillna(.03).values; c=.0005
        if m.endswith('=F'): ir=0.; c=.0002 if m[:2] in LOW else c
        elif m.endswith('=X'):
            if m[:3] not in RT or m[3:6] not in RT: continue
            a,b=[rate(z).reindex(s.index,method='ffill') for z in(m[:3],m[3:6])]; ir=-((a-b).fillna(0).values)/365*dt; c=.0002
        else: ir=(t-(.025 if m[0]=='^' else 0.))/365*dt
        O[m]=(kd,252.,s.index,p,r-ir,c)
    return O
def coins():
    c=pd.read_parquet('/tmp/core/income/coins.parquet',columns=['s','date','c']); c=c[pd.to_datetime(c.date)<'2025-07-01']; O={}
    for m,g in c.groupby('s'):
        if m=='BTCUSDT' or any(z in m for z in('UPUSDT','DOWNUSDT','TUSD','USDC','USDP','FDUSD','BUSD','PAXG','XAUT','EUR','GBP','DAI','AEUR','USDE','USTC','WBTC','BULL','BEAR')): continue
        s=g.set_index('date').c; s=s[~s.index.duplicated()].sort_index().asfreq('D').ffill(); s=s[s>0]
        if len(s)<500: continue
        p=s.values.astype(float); r=np.r_[p[1:]/p[:-1]-1,0.]
        if np.abs(r).max()>4: continue
        O[m]=('coin',365.,s.index,p,r-TB.reindex(s.index,method='ffill').values/365,.001)
    return O
def load(): O=yahoo(); gc.collect(); O.update(coins()); return O
if __name__=='__main__':
    O=load(); print(pd.Series([v[0] for v in O.values()]).value_counts().to_dict()); pickle.dump(O,open('/tmp/panel_O.pkl','wb'))
    for m,v in O.items():
        x=v[4]; b=np.abs(x)/pd.Series(np.abs(x)).ewm(halflife=60).mean().shift(1).fillna(9).values
        if v[0]!='coin' and np.abs(x).max()>.8: print(m,v[2][np.argmax(np.abs(x))].date(),round(x[np.argmax(np.abs(x))],2))
