"""The map samples every third bar, so one clock phase only. Here: every bar, by minute of the hour at which the signal ends. Top tenth, gross bp."""
from core import *
R=[]
for m in [q for q in sorted(U) if q>='2020-07'][::2]:
    S=load(m);t=np.arange(S.Tc,S.Tc+S.T-20);ph=((S.ts[t]//300+1)%12)*5;pm=np.cumsum(np.nan_to_num(S.prem),0)
    for n,x in(('REV1',-lag(S.cr,1)),('REV3',-lag(S.cr,3)),('REV12',-lag(S.cr,12)),('FLOW3',-lag(S.cs,3)/np.maximum(lag(S.cq,3),1)),('PREM1',-S.prem)):
        z=xrank(x[t],S.ok[t]);w=neutral(np.where(z>=.4,1.,np.where(z<=-.4,-1.,np.nan)),S.beta)
        for d in(0,1):
            for H in(1,3,12):
                e=(w*(S.PX[t+d+H]/S.PX[t+d]-1)).sum(1)*1e4;b=np.bincount(ph//5,e,12)/np.bincount(ph//5,minlength=12)
                for p in range(12): R.append((m[:4] if m<'2024' else '2024-25',n,d,H*5,p*5,b[p]))
x=pd.DataFrame(R,columns=['y','sig','delay','hold','minute','bp']);g=x.groupby(['sig','delay','hold','y','minute']).bp.mean().unstack('minute').round(1);print(g.to_string());g.to_csv(OUT+'clock_phase.csv')
