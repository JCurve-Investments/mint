import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pnl import *
r=pd.read_parquet(RUN+'fills_old.parquet'); j=join(r); L=j[j.t0>='2024-07-01']; D=j[j.t0<'2024-07-01']
for lab,x in(('design',D),('later',L)):
    line(x,lab+' as frozen rule reads'); line(x[~x.early],lab+' team code (no early 99)'); line(x[x.early],lab+' dropped by team')
    print(x[~x.early].groupby('cat',dropna=False).size().to_dict())
