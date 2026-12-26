"""Path of returns around the funding stamp. Contracts sorted 2 h before the stamp by the 8 h average premium; top tenth against bottom tenth, neutral, bp per unit."""
import sys
from core import *
R=[]
for m in [q for q in sorted(U) if sys.argv[1]<=q<=sys.argv[2]]:
    S=load(m);st=np.arange(S.Tc+96,S.Tc+S.T-60,96);t=st-25;pm=np.cumsum(np.nan_to_num(S.prem),0);z=xrank(-(pm[t]-pm[t-71]),S.ok[t]);w=neutral(np.where(z>=.4,1.,np.where(z<=-.4,-1.,np.nan)),S.beta)
    # bar st begins at the stamp; segments of bars
    for n,a,b in(('-2h:-1h',st-24,st-13),('-1h:-10m',st-12,st-3),('-10m:stamp',st-2,st-1),('stamp:+5m',st,st),('+5m:+30m',st+1,st+5),('+30m:+2h',st+6,st+23),('+2h:+4h',st+24,st+47)):
        pr=S.PX[b]/S.PX[a-1]-1;fu=S.cf[b]-S.cf[a-1];R.append((m[:4],n,(w*pr).sum(1).mean()*1e4,-(w*fu).sum(1).mean()*1e4,(w*pr).sum(1).std()*1e4/len(st)**.5))
x=pd.DataFrame(R,columns=['y','seg','price','funding','se']);g=x.groupby(['y','seg'],sort=False).agg(price=('price','mean'),funding=('funding','mean'),se=('se',lambda s:(s**2).sum()**.5/len(s))).round(2);print(g.unstack('y').to_string());g.reset_index().to_json(OUT+f'funding_stamp_{sys.argv[1]}_{sys.argv[2]}.json',orient='records')
