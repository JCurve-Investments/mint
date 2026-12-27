"""Tick size per contract-month from the month BEFORE use, and half-spread model fitted on 2023 bookTicker days."""
import json,numpy as np,pandas as pd
from core import *
def main():
    R=[]
    for m in sorted(U):
        p=str(pd.Period(m)-1);syms=[s for s,_,_ in U[m]];o,T=wide(p,syms)
        c=o['close'].astype('f8')
        for j,s in enumerate(syms):
            x=np.concatenate([np.abs(np.diff(o[f][:,j].astype('f8'))) for f in('close','high','low')]);x=x[np.isfinite(x)];md=np.nanmedian(c[:,j]);x=x[x>md*2e-7]
            u=x.min()  # float32 noise: take the 0.1% quantile of the smallest cluster
            u=np.median(x[x<1.5*u]);rr=np.diff(np.log(fill(c[:,[j]])[:,0]));last=fill(c[:,[j]])[-1,0]
            R.append((m,s,u/last*1e4,np.nanstd(np.clip(rr,-.05,.05))*1e4,np.nansum(o['qvol'][:,j])/30))
    x=pd.DataFrame(R,columns=['m','sym','tick_bp','vol5_bp','adv']);
    b=pd.read_csv(D+'bt/spreads.csv');b['m']=b.day.str[:7];z=b.merge(x,on=['m','sym'],suffixes=('_day',''))
    print('tick match (log corr)',np.corrcoef(np.log(z.tick_bp_day),np.log(z.tick_bp))[0,1],'median ratio',(z.tick_bp/z.tick_bp_day).median())
    z['liq']=z.vol5_bp*np.sqrt(1e6/z.adv);A=np.c_[z.tick_bp_day,z.liq];co,_,_,_=np.linalg.lstsq(A/z.spread_bp.to_numpy()[:,None],np.ones(len(z)),rcond=None)
    from scipy.optimize import nnls
    co,_=nnls(A/z.spread_bp.to_numpy()[:,None],np.ones(len(z)));fit=A@co
    print('spread = %.3f tick + %.4f vol5 x sqrt(1m/ADV)'%tuple(co),'median abs err',np.median(np.abs(fit/z.spread_bp-1)),'mean ratio fit/real',fit.sum()/z.spread_bp.sum(),len(z))
    x['half_bp']=.5*(co[0]*x.tick_bp+co[1]*x.vol5_bp*np.sqrt(1e6/x.adv));x.to_parquet(D+'cost.parquet')
    x['y']=x.m.str[:4];x['g']=pd.cut(x.groupby('m').cumcount()+1,[0,10,30,60,100],labels=['1-10','11-30','31-60','61-100'])
    t=x.groupby(['y','g'],observed=True).half_bp.median().unstack().round(2);print(t)
    json.dump(dict(coef=list(map(float,co)),n=len(z),median_abs_err=float(np.median(np.abs(fit/z.spread_bp-1))),table=t.to_dict()),open(OUT+'spread_model.json','w'),indent=1)
main()
