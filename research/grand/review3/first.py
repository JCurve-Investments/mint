import sys; sys.path.insert(0,'/home/user/w/r/research/grand/review3')
from engine import *
R={}
def go(c,k,r): R[f'{c} {k}']=summ(r,'2017-12-18' if c=='BTC' else '2021-02-05'); print(c,k,R[f'{c} {k}'],flush=True)
for c in ['BTC','ETH']:
    p=panel(c); st=signal(p)
    x=[(f.F/spot_at(spot(c),p.index,h)-1)[p.dte==0].abs().median()*1e4 for f in [p] for h in range(9,18)]; print('expiry-day |basis| bp by hour 9..17',np.round(x,0))
    go(c,'main lag1',run(p,st)); 
    m=run(p,st); y=m.ex.groupby(m.index.year).sum()*100; print(y.round(2).to_dict(), 'held',m.held.groupby(m.index.year).mean().round(2).to_dict())
    go(c,'raw expiry close (their old fault)',run(p,st,rawexp=True))
    for l in (0,2,3,5): go(c,f'lag{l}',run(p,st,lag=l))
    for e in (.05,.15): go(c,f'enter{e}',run(p,signal(p,e)))
    go(c,'always',run(p,signal(p,always=True)))
    go(c,'cost x2',run(p,st,cost=.003,roll=.001)); go(c,'cost x3',run(p,st,cost=.0045,roll=.0015))
    go(c,'cost full notional both legs .3/.1 +fee.5',run(p,st,cost=.003,roll=.001,fee=.005))
    go(c,'gross only',run(p,st,cost=0,roll=0,fee=0))
    go(c,'avoid5 no trading costs',run(p,st,avoid=5,cost=0,roll=0)); go(c,'main no trading costs',run(p,st,cost=0,roll=0))
    go(c,'avoid5 with .05 costs',run(p,st,avoid=5,cost=.0005,roll=0))
json.dump(R,open('/home/user/w/r/research/grand/review3/first_numbers.json','w'),indent=1)
