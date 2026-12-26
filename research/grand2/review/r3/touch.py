"""Hardest reading: a bid at 2 cents is also hit when the taker stops at exactly 98 (we are behind the queue). First print at 98 or more; compare."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pnl import *; import engine
which=sys.argv[1]
r,o=engine.scan(engine.names(which),cut=98.); r['t0']=pd.to_datetime(r.t0,unit='us',utc=True); r['first']=pd.to_datetime(r['first'],unit='us',utc=True); r.to_parquet(RUN+f'touch_{which}.parquet')
