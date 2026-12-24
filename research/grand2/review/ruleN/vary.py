"""match with the team's fills; end hour, distance and look-back varied"""
from engine import *
f=pd.read_parquet(RUN+'fills_all.parquet');w=f[f.v.notna()&fresh(f.t)];q=pd.read_parquet('/home/user/w/run/r2/runaway/look_fills.parquet')
assert (f.known<f.h).all() and (f.t0>=f.h+1).all()
a=set(zip(w.ticker,w.h.astype('i8')));b=set(zip(q.ticker.astype(str),(q.h/1e6).astype('i8')));print('fills mine',len(a),'team',len(b),'same',len(a&b))
j=w.assign(k=w.h.astype('i8')).merge(q.assign(ticker=q.ticker.astype(str),k=(q.h/1e6).astype('i8'))[['ticker','k','bid','size','won']],on=['ticker','k'],suffixes=('','q'));print('same bid',(j.bid==j.bidq).mean().round(3),'same size',((j.v1/2-j['size']).abs()<.01).mean().round(3),'same outcome',((1-j.v)==j.won).mean())
print('odd ones',sorted(a-b)[:4],sorted(b-a)[:6]);print('non yes/no outcomes in fills',(~f.result.isin(['yes','no'])&f.v.notna()).sum())
z=np.load(RUN+'tape_all.npz');inv=pd.read_parquet(RUN+'inv_all.parquet').t.values;nd=z['nd']
for lab,L,MA,NO,LB in(('as frozen',18,40.,5,24.),('end 06:00',6,40.,5,24.),('end 12:00',12,40.,5,24.),('end 15:00',15,40.,5,24.),('end 21:00',21,40.,5,24.),('end 24:00',24,40.,5,24.),('end 30:00',30,40.,5,24.),('dist 30',18,30.,5,24.),('dist 35',18,35.,5,24.),('dist 45',18,45.,5,24.),('dist 50',18,50.,5,24.),('last price only',18,40.,1,24.),('traded in 6h',18,40.,5,6.),('traded in 72h',18,40.,5,72.)):
    F,H=run(z['g'],z['ts'],z['p'],z['n'],z['y'],nd,L,MA,NO,LB);k=table(F,inv,nd);k=k[k.v.notna()&(k.t>='2024-07-01')];s=np.minimum(100,k.vh/2)
    line(k[fresh(k.t)],lab+' fresh',s);line(k[~fresh(k.t)],lab+' seen Jul24-Jun25',s)
