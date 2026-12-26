from money_mix import *
O={}; X=pd.read_parquet(R+'streams.parquet'); X2=pd.read_parquet(R+'streams_x2.parquet'); C=(X-X2)      # C: cost at 1x, a day
O['costs a year at 1x, points; share of gross eaten']={c:[round(36500*C[c].mean(),2),round(36500*X[c].mean(),2)] for c in X}
F=dict(dips_btc=2,dips_coins=1.5,rel_coins=1.5,rel_losers=1.5,dips_index=4/3,dips_f11=5/3,dips_f25=5/3,dips_f32=5/3,dips_s72=5/3,turn_shares=5/3,monthend_tlt=5/3,monthend_ief=5/3,fed_night=5/3,bonds_after=2)
Xp=X.copy()
for c,f in F.items(): Xp[c]=X[c]-(f-1)*C[c]
O['PREREG costs, funding as is']=rep(mix(Xp)); Xq=Xp.copy(); Xq['funding_coins']=X.funding_coins-C.funding_coins; O['PREREG costs, both funding legs at .15%']=rep(mix(Xq))
Xf=X2.copy(); Xf['funding_coins']=X.funding_coins; O['all doubled but funding']=rep(mix(Xf)); O['all doubled, no funding stream']=rep(mix(X2.drop(columns='funding_coins')))
Xg=X.copy(); Xg['funding_coins']=X2.funding_coins; O['only funding doubled']=rep(mix(Xg))
low=pd.read_parquet(R+'funding_low.parquet').r; Xl=X.copy(); Xl['funding_coins']=low; O['funding at the low factor']=rep(mix(Xl))
m=mix(X); mp=mix(Xq); sp=json.load(open('/tmp/e8/raw/v2/y_SPY.json')); q=sp['chart']['result'][0] if 'chart' in sp else sp
try:
    s=pd.Series(q['indicators']['adjclose'][0]['adjclose'],pd.to_datetime(q['timestamp'],unit='s').normalize()); assert s.index.max()<pd.Timestamp('2025-07-01'); r=np.log(s).diff().reindex(m.index).fillna(0)
    for a in ('2006','2015','2018'):
        wk=lambda z:z[a:].resample('W').sum(); y,z,b=wk(m),wk(r),wk(best); A_=np.c_[np.ones(len(y)),z]; k=np.linalg.lstsq(A_,y,rcond=None)[0]; e=y-A_@k; O['shares '+a]=dict(link=round(float(y.corr(z)),2),beta=round(float(k[1]),3),alpha_per_year=round(5200*float(k[0]),2),alpha_se=round(5200*float(e.std()/len(e)**.5),2),raw=round(5200*float(y.mean()),2))
        if a!='2006': O['weekly link with best '+a]=round(float(y.corr(b)),2)
except Exception as e: O['spy']=repr(e)
B,n=add(m)
for fr,L in (('W',4),('ME',3)):
    x,y=(1+B).resample(fr).prod()-1,(1+n).resample(fr).prod()-1; N=52 if fr=='W' else 12; O['added, by '+fr]=round(float(100*N*(y*x.std()/y.std()-x).mean()),2)
# single years and periods
O['alone 2006-14, 2015-25']=[mt(m['2006':'2014']),mt(m['2015':])]; O['alone, without 2009']=mt(m['2006':][m['2006':].index.year!=2009])
O['2018 on with error']=mt(m['2018':]); O['no dips stream found on seen shares (s72,f25,f32,f11,index)']=rep(mix(X.drop(columns=['dips_s72','dips_f25','dips_f32','dips_f11','dips_index'])))
O['no coin streams']=rep(mix(X.drop(columns=['trend_coins','dips_coins','rel_coins','rel_losers','funding_coins','dips_btc','turn_btc'])))
O['swap order: fut_learned dropped']=rep(mix(X.drop(columns='fut_learned')))['added']
O['leverage: mean sum of |stream scale x weight|']=0
g=json.load(open(R+'gross.json')); _,W,Y,k=mix(X,detail=True); V=X.rolling(365,min_periods=180).std().shift(2)*A; sc=(.1/V.clip(lower=1e-4)).clip(upper=5); gg=pd.Series({c:(1. if g[c]!=g[c] or g[c] is None else g[c]) for c in X}); G=(W*sc.fillna(0)*gg).sum(axis=1)*k; O['leverage: mean sum of |stream scale x weight|']=[round(float(G['2015':].mean()),2),round(float(G['2015':].quantile(.95)),2)]
print(json.dumps(O,indent=0,default=str))
Xr=Xp.copy(); Xr['funding_coins']=X.funding_coins-.267*C.funding_coins; mr=mix(Xr); print('\nPREREG costs, spot leg .15 + perp leg .04',rep(mr)); B,n=add(mr); w=lambda z:(1+z).resample('W').prod()-1; x,y=w(B),w(n); print('same, weekly gain',round(5200*float((y*x.std()/y.std()-x).mean()),2))
