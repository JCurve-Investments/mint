from t1 import *
d=pd.read_parquet(O+'hl_candles.parquet');d['date']=pd.to_datetime(d.t,unit='ms');v=(d.v*(d.o+d.c)/2).groupby(d.date).sum();H=pd.read_csv(O+'hlp_tab.csv',parse_dates=['t0','t1']);R={}
H['vol']=[v[(v.index>a.normalize())&(v.index<=b.normalize())].sum() for a,b in zip(H.t0,H.t1)];H['turn']=H.vol/H.av0;H['bp']=1e4*H.d/H.vol
H['h']=H.t1.dt.year.astype(str)+'H'+((H.t1.dt.month>6)+1).astype(str)
g=H.groupby('h').agg(profit=('d','sum'),vol=('vol','sum'),av=('av0','mean'),days=('days','sum'));g['bp']=1e4*g.profit/g.vol;g['turn_day']=g.vol/g.av/g.days;g['yield_yr']=100*g.profit/g.av/g.days*365;print((g/[1e6,1e9,1e6,1,1,1,1]).round(2).to_string());R['halves']=g.reset_index().to_dict('records')
x=H[H.t0>='2024-01-01'];import numpy.linalg as L
y=(x.d/x.av0/x.days*365*100).values
for nm,X in(('turnover per vault dollar',np.column_stack([np.ones(len(x)),x.vol/x.av0/x.days])),('log size',np.column_stack([np.ones(len(x)),np.log(x.av0/1e8)]))):
    b=L.lstsq(X,y,rcond=None)[0];u=y-X@b;V=L.inv(X.T@X);s=np.sqrt(np.diag(V@(X.T*u**2@X)@V));print(nm,b.round(2),s.round(2));R[nm]=[b.tolist(),s.tolist()]
print('mar 2025',H[(H.t1>='2025-03-01')&(H.t0<'2025-04-20')][['t0','t1','d','av0','ret','btc','alt']].to_string())
json.dump(clean(R),open(OUT+'t1_volume.json','w'),indent=1,default=float)
