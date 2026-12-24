"""Phase 3 only: runs the project's own frozen FWD-RESERVE program on freshly downloaded 2020-2025 data. First save it as theirs/fwd_reserve_published.py:
git show HEAD:research/grand/forward_reserve/reserve.py > theirs/fwd_reserve_published.py"""
import sys; sys.dont_write_bytecode=True
import os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'theirs']
from reserves import *; import fwd_reserve_published as T
from datetime import date,timedelta
c=sys.argv[1]; D=load(c); X={}
for s in T.COINS:
    sp=D[s,'spot'].close; pp=D[s,'perp']; f=D[s,'fund']; f=f.groupby(f.index.floor('D')).sum()
    X[s]=({k.date():v for k,v in sp.items()},{k.date():(a,b) for k,a,b in zip(pp.index,pp.close,pp.high)},{k.date():v for k,v in f.items()})
b=bills_daily(D['bill'],pd.date_range('2019-12-20','2025-06-30',tz='UTC'),0); TB={k.date():v/365 for k,v in b.items()}
for cost in (.0015,.003):
    o=T.walk(X,TB,date(2020,1,8),date(2025,6,30),cost); R=pd.DataFrame([(v[1],v[2],sum(v[3].values())/2,1.) for v in o],columns=['ret','bill','on','days'],index=pd.to_datetime([v[0] for v in o]).tz_localize('UTC'))
    print(cost,stats(R),stats(R,'2022-01-01')); print({k:v['extra'] for k,v in by_year(R).items()}); print('margin hits',[str(v[0]) for v in o if v[4]])
