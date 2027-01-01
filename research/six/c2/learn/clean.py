"""bad quotes: a 5-minute price further than max(1.5%, 12 normal 5-minute moves) from the middle of the 11 prices round it is dropped (data repair, not a signal)"""
import sys; sys.dont_write_bytecode=True
import pandas as pd,numpy as np
from functools import lru_cache
ALL='xauusd xagusd auxaud spxusd nsxusd udxusd grxeur etxeur frxeur ukxgbp jpxjpy hkxhkd wtiusd bcousd eurusd gbpusd usdjpy usdchf usdcad audusd nzdusd usdsek usdnok usdmxn usdzar usdsgd usdpln usdhuf usdtry'.split()
CUT=dict(udxusd='2018-12-16',etxeur='2018-12-16',grxeur='2020-06-14')   # after these days the file holds ANOTHER index (Dow becomes the dollar index, DAX becomes about 3000)
def get(s):
    g=pd.read_pickle(f'/tmp/c2learn/{s}.pkl')
    if s=='btc': return g
    if s in CUT: g=g[g.index<CUT[s]]
    for _ in range(3):
        l=np.log(g); m=l.rolling(11,center=True,min_periods=3).median(); sd=l.diff().abs().rolling(2000,min_periods=50).median().bfill()*1.5; g=g[(l-m).abs()<=np.maximum(.015,12*sd)]
    return g
if __name__=='__main__':
    for s in ALL:
        a=pd.read_pickle(f'/tmp/c2learn/{s}.pkl'); g=get(s); d=np.log(g).diff(); i=d.abs().nlargest(3).index; print(s,'dropped',len(a)-len(g),[(str(t)[:16],round(d[t],3)) for t in i])
