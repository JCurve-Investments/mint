"""Data repair found AFTER both openings (source files change instrument). Runs a frozen script unchanged on repaired data: fixed.py score1.py open | fixed.py score2.py open hour 180 falls
udxusd: Dow to 14 Dec 2018, then the DOLLAR INDEX -> cut. etxeur: Euro Stoxx 50 to 14 Dec 2018, then another index (level 8,500) -> cut. grxeur: DAX, but Euro Stoxx level from 15 June 2020 to 1 Dec 2023 -> kept (same clock), 7 days after each switch dropped."""
import sys,hd,pandas as pd
o=hd.load
def load(m):
    x=o(m)
    k=x.index>='2019-01-01'; n=x.index[k].tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=5); t=n.tz_localize('Europe/London',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC').tz_localize(None).as_unit('ns'); x.index=x.index[~k].append(t); x=x[~x.index.duplicated()].sort_index()
    if m in('udxusd','etxeur'): x=x[x.index<'2018-12-15']
    if m=='grxeur':
        for t in('2020-06-14','2023-12-02'): t=pd.Timestamp(t); x=x[(x.index<t)|(x.index>t+pd.Timedelta(days=7))]
    return x
hd.load=load
if __name__=='__main__': s=sys.argv[1]; sys.argv=sys.argv[1:]; exec(compile(open(s).read(),s,'exec'))
