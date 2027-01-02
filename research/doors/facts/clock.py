"""data check only: which minute of HistData fits each fund's closing price, by year. No link with later returns is computed."""
import sys; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from lib import *
NY='America/New_York'
T=[('GLD','xauusd',1,'16:00',NY),('SLV','xagusd',1,'16:00',NY),('FXE','eurusd',1,'16:00',NY),('FXB','gbpusd',1,'16:00',NY),('FXY','usdjpy',-1,'16:00',NY),('FXA','audusd',1,'16:00',NY),('FXC','usdcad',-1,'16:00',NY),('FXF','usdchf',-1,'16:00',NY),('USO','wtiusd',1,'16:00',NY),('SPY','spxusd',1,'16:00',NY),('QQQ','nsxusd',1,'16:00',NY),('PHAU.L','xauusd',1,'16:30','Europe/London'),('PHAG.L','xagusd',1,'16:30','Europe/London')]
for f,s,g,hm,tz in T:
    y=Y(f); d=hd(s); o={}
    for off in(-120,-60,-30,-15,-5,0,5,10,15,30,60,120):
        p=np.log(y.close)-g*np.log(at(d,y.index,hm,tz,off=off)); e=p.diff(); o[off]=e.groupby(e.index.year).apply(lambda x:1e4*(x.dropna()-x.median()).abs().median() if x.notna().sum()>60 else np.nan)
    o=pd.DataFrame(o).dropna(how='all'); print(f,s,'middle daily change of the premium, bp; best offset by year'); print(pd.DataFrame(dict(best=o.idxmin(axis=1),at_best=o.min(axis=1).round(1),at0=o[0].round(1))).T.to_string()); del d
