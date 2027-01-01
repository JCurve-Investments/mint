# structure only: coverage by New York hour and year, no returns
import hd,pandas as pd,sys
for s in 'spxusd nsxusd udxusd grxeur frxeur ukxgbp etxeur jpxjpy hkxhkd wtiusd bcousd xauusd xagusd eurusd'.split():
    d=hd.load(s); i=d.index.tz_localize('UTC').tz_convert('America/New_York'); 
    print(s,d.index[0].date(),d.index[-1].date(),'rows/yr',pd.Series(i.year).value_counts().sort_index().to_dict()); dd=i.normalize().nunique()
    h=pd.Series(i.hour).value_counts().sort_index(); print('   %hours filled',{k:round(v/dd/60*100) for k,v in h.items()},flush=True)
