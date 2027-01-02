"""Engine check on made-up prices, then Bitcoin (seen) to fix power. Run before the seal."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/quoted'); from lib import *
ix=days('2020-09-01'); E=[T(f'{y}-{m:02d}-01')+pd.offsets.MonthEnd(0) for y in range(2020,2026) for m in(3,6,9,12)]; E=[e-pd.Timedelta(days=(e.weekday()-4)%7) for e in E]
for y in(.10001,.05,.02):
    B=pd.DataFrame({e:[(y*(e-x).days/365 if 0<(e-x).days<200 else np.nan) for x in ix] for e in E},index=ix); p=front(B); r,a,l=both(p,'bn',0.); r1,a1,l=both(p,'bn',1.); print('basis',y,'always less bills, no cost %.2f'%err(a.x)[0],'expected about %.2f'%(100*(y-p.rf.mean())),'with cost %.2f'%err(a1.x)[0],'rule %.2f'%err(r.x)[0],'in %.2f'%r.held.mean())
B,V=panel('bn','BTC',start='2020-07-01'); p=front(B); print('BTC basis by year',(100*(p.q*365/p.dte.where(p.dte>=5))).groupby(p.index.year).mean().round(1).to_dict(),'quotes missing %.3f'%p.q.isna().mean())
for k in(0,1,2):
    r,a,l=both(p,'bn',k); print('cost x',k,'rule %.2f (%.2f)'%err(r.x),'always %.2f (%.2f)'%err(a.x),'GAIN %.2f (%.2f)'%err(r.x-a.x),yrs(r.x-a.x),'in %.2f'%r.held.mean(),'switches',int((r.held.diff().abs()>0).sum()))
r,a,l=both(p,'bn'); print('since 2022 gain %.2f (%.2f)'%err((r.x-a.x)['2022':]))
