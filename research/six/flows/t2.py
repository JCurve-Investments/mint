import pandas as pd,numpy as np; from t1 import *
g=pd.read_parquet('/tmp/bk/flows/paxg.parquet'); g=g[g.n>0] # traded minutes only, open of the traded minute
D2=D[D>='2020-08-31']
def sh(r): return 'half1 %s half2 %s'%(m(r[:len(r)//2]),m(r[len(r)//2:]))
for n,H,tz in (('G1 MAIN COMEX 13:30',810,'America/New_York'),('fund close 16:00',960,'America/New_York'),('London 10:30',630,'Europe/London'),('London 15:00',900,'Europe/London')):
    r=F(g.o,D2,H,tz); r=r[odd(r.index)]; print(n,len(r),'mom',m(r.mom),'link',link(r),'after',m(r.rev),'|',sh(r.mom))
T=[]
for h in range(24):
    r=F(g.o,D2,h*60); r=r[odd(r.index)]; T.append((h,m(r.mom),link(r),len(r)))
print(' | '.join(f'{h}: {a} {l}' for h,a,l,_ in T))
x=pd.read_parquet('/tmp/bk/bfx/xaut.parquet'); x=x[(x.v>0)]; x['t']=pd.to_datetime(x.t); x=x.set_index('t').sort_index(); x=x[x.index<'2025-07-01']; print('XAUT',x.index[0],x.index[-1],'hours traded',len(x))
r=F(x.o,D[D>='2020-02-01'],840,delay=0); print('XAUT 13-14 NY hour',len(r),m(r.mom),link(r))
