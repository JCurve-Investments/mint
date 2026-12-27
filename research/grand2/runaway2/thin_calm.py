"""Design years only: the order rests only if the pair moved at most `calm` in the hour before (known at t-2)."""
from thin import *
from concurrent.futures import ProcessPoolExecutor
ms=[str(p) for p in pd.period_range('2021-01','2023-12',freq='M')];O={}
with ProcessPoolExecutor(3) as ex:
    for calm in(.02,.03,.05):
        R=pd.concat(ex.map(month,ms,[CO]*36,['c_']*36,[calm]*36),ignore_index=True)
        if calm==.03: R.to_parquet(RUN+'b_design_calm.parquet')
        for d,f in CO:
            r=cap(R[(R.depth==d)&(R.form==f)])
            for mu in(1,2): O[f'{calm} {d} {f} x{mu}']=stat(r,net(r,mu),'2021-01-01','2023-12-31',f'calm {calm} depth {d} form {f} x{mu}')[0]
            if calm==.03: stat(r[~r.soon],net(r[~r.soon]),'2021-01-01','2023-12-31','   no gate within 15 min after');stat(r,r.rnd-2*(.001+r.h),'2021-01-01','2023-12-31','   random times');print('   by year',(100*net(r)).groupby(pd.to_datetime(r.ts,unit='ms').dt.year).agg(['size','mean']).round(2).values.tolist())
    R=pd.concat(ex.map(month,ms[:6],[[(.08,5)]]*6,['c_']*6,[.03]*6,[True]*6),ignore_index=True);stat(R,net(R),'2021-01-01','2021-06-30','planted (10% low, back at once), 6 months')
json.dump(O,open(OUT+'b_design_calm.json','w'),indent=1,default=float)
