"""T6 second design: open contracts on the break day, all Binance coins."""
from lib import *
o=pd.read_parquet('/tmp/core/income/oi.parquet'); o['t']=pd.to_datetime(o.t); o=o[o.t<END]; o['D']=o.t.dt.normalize(); o=o[o.t.dt.hour==23]; O=o.pivot_table(index='D',columns='s',values='oi',aggfunc='last')
q=pd.read_parquet('/tmp/core/income/coins.parquet'); P=q[q.date<END].pivot_table(index='date',columns='s',values='c',aggfunc='last'); K=[c for c in O if c in P]; P=P[K]['2021-08':]; O=O[K].reindex(P.index)
r=np.log(P).diff().clip(-1,1); Y,_=fwd(r,(5,20)); d=np.log(O.where(O>0)).diff(); w=(d/d.rolling(60,min_periods=30).std().shift(1)).clip(-4,4); s=breaks(P,r); s.columns.name='m'; s.index.name='D'
for n,z in(('dev',slice('2021-12','2023-06')),('EXAM',slice('2023-07','2025-06'))):
    e=s[z].stack(); e=e[e!=0].rename('dir').reset_index(); e.columns=['D','m','s']
    for k,T in(('w',w),('y20',Y[20]),('y5',Y[5])): t=T.stack().rename(k).reset_index(); t.columns=['D','m',k]; e=e.merge(t,on=['D','m'],how='left')
    e.y20*=e.s; e.y5*=e.s; led('T6s',n+' MAIN open contracts on the break day > 20',blink(e,'w','y20')); led('T6s',n+' > 5',blink(e,'w','y5')); led('T6s',n+' ups > 20',blink(e[e.s>0],'w','y20')); led('T6s',n+' downs > 20',blink(e[e.s<0],'w','y20'))
