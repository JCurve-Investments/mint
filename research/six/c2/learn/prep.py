"""grids: 5-minute closes per market, known-time index (price at or before the stamp, stale 5 min at most). Cached in /tmp only."""
import sys,os; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/six/c2']
import hd,pandas as pd,numpy as np
M='xauusd xagusd auxaud spxusd nsxusd udxusd grxeur etxeur frxeur ukxgbp jpxjpy hkxhkd wtiusd bcousd eurusd gbpusd usdjpy usdchf usdcad audusd nzdusd usdsek usdnok usdmxn usdzar usdsgd usdpln usdhuf usdtry'.split()
for s in M+['btc']:
    f=f'/tmp/c2learn/{s}.pkl'
    if os.path.exists(f): continue
    c=(hd.load(s) if s!='btc' else pd.read_parquet('/tmp/bk/flows/btc.parquet',columns=['c'])).c; c=c[(c>0)&(c.index<'2025-07-01')]
    c.index=c.index+pd.Timedelta('1min'); g=c.groupby(c.index.ceil('5min')).last(); g.to_pickle(f); print(s,len(g),g.index[0],g.index[-1],'biggest 5-min move %.3f'%np.abs(np.diff(np.log(g.values))).max(),flush=True)
