"""Daily panels, every price taken at 16:00 New York. Cut at 2025-06-30."""
import pandas as pd,numpy as np
R='/home/user/solve/raw/refine/e8/raw/'; D='/home/user/solve/data/stat_dl/'; CUT='2025-06-30'
def y(n,c='adj'):
    d=pd.read_csv(R+f'b1/{n}.csv',parse_dates=['date']).set_index('date')[c]; return d[~d.index.duplicated()].loc[:CUT]
def fred(n): 
    d=pd.read_csv(D+n+'.csv',parse_dates=[0]).set_index('observation_date')[n]; return pd.to_numeric(d,errors='coerce').dropna().loc[:CUT]
e=pd.read_csv(R+'mind/etf22.csv',index_col=0,parse_dates=True).loc[:CUT]
h=pd.read_csv('/home/user/solve/raw/refine/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time']).set_index('open_time').close.loc[:CUT+' 23:59']
h.index=h.index.tz_localize('UTC').tz_convert('America/New_York')
b16=h[h.index.hour==15]; b16.index=b16.index.tz_localize(None).normalize()   # bar opening 15:00 closes 16:00
days=y('SPY').index
L=np.log
P=pd.DataFrame(index=days)
P['BTC']=L(b16.reindex(days)); P['GOLD']=L(y('GLD').reindex(days)); 
P['shares_nq']=L(e.QQQ.reindex(days)); P['shares']=L(y('SPY')); 
P['fear_vix']=L(y('VIX','close').reindex(days)); P['gvz']=L(y('GVZ','close').reindex(days))
w=dict(FXE=.65,FXY=.15,FXB=.13,FXA=.07)
P['dollar']=-sum(w[k]*L(e[k].reindex(days)) for k in w)
for k,s in dict(real10='DFII10',infl10='T10YIE',y2='DGS2',credit='BAA10Y',termprem='THREEFYTP10').items(): P[k]=fred(s).reindex(days).ffill(limit=3)
P['oil']=L(e.USO.reindex(days)); P['silver']=L(e.SLV.reindex(days)); P['miners']=L(y('GDX').reindex(days))
P['epu']=L(fred('USEPUINDXD').rolling(7).mean().reindex(days))
P['yuan']=L(fred('DEXCHUS').reindex(days).ffill(limit=5))
wal=fred('WALCL'); P['fedbs']=L(wal.reindex(days,method='ffill'))
rrp=fred('RRPONTSYD').reindex(days,method='ffill')*1000; tga=fred('WTREGEN').reindex(days,method='ffill')
P['netliq']=L(wal.reindex(days,method='ffill')-tga-rrp)
P['gldvol']=L((y('GLD','volume')*y('GLD','close')).reindex(days).replace(0,np.nan))
P['eth']=L(pd.read_parquet(R+'trend/coins_daily.parquet').ETH.reindex(days)); P['coin']=L(y('COIN').reindex(days)); P['mstr']=L(y('MSTR').reindex(days)); P['gbtc']=L(y('GBTC').reindex(days))
cm=pd.read_csv(D+'cm.csv',index_col=0,parse_dates=True)
P['stable']=L((cm.usdt+cm.usdc.fillna(0))).reindex(days)
P['netflow_cum']=((cm.FlowInExNtv-cm.FlowOutExNtv)/cm.SplyCur*100).cumsum().reindex(days)
P['addr']=L(cm.AdrActCnt.rolling(7).mean()).reindex(days); P['hash']=L(cm.HashRate.rolling(7).mean()).reindex(days)
f=pd.read_csv('/home/user/solve/raw/refine/ext/binance_btcusdt_funding.csv',parse_dates=['time']).set_index('time').last_funding_rate
f.index=f.index.round('h'); f=f.loc[:CUT+' 23:59']
# funding settlement 16:00 UTC is the last one set before 16:00 ET
f16=f[f.index.hour==16]; f16.index=f16.index.normalize()
P['funding']=(f.rolling(3).mean()[f.index.hour==16].set_axis(f16.index)*1e4).reindex(days)
P['gbtcprem']=P.gbtc-P.BTC
assert P.index.max()<=pd.Timestamp(CUT)
P.to_pickle(D+'panel.pkl')
if __name__=='__main__':
    print(P.notna().sum()); print(P.diff().corr()[['BTC','GOLD']].round(2).T.to_string())
    dx=L(y('DX-Y.NYB').reindex(days)).diff()
    for m in ([1,2,12],[6,7,8]):
        s=P.index.month.isin(m); print(m,[round(P.dollar.diff()[s].corr(dx.shift(k)[s]),2) for k in(-1,0,1)])
