import sys;sys.path.insert(0,'/home/user/wt/e8/research/bottleneck')
from base import *
s=store("y_btc","close");print(s.tail(2));print(s['2017-08-15':'2017-08-22']);s.index=s.index.normalize();b=btc_day();print(b.head(3));s=pd.concat([s[s.index<b.index[0]],b]);s[s.index<'2025-07-01'].to_csv('/tmp/e8/review3/btc.csv')
