"""Market making: bids for both sides close to the fair price, renewed every minute or ten; strict and touch fills; leaving at the fair price, or holding. Also a fair price from sibling brackets."""
from pick2 import line,YR
from eng import *
X=[Data('design'),Data('late')];R=[]
for step in(60,600):
    for d in(1,2,3,4,6):
        f=pd.concat([x.fills(d,False,step=step,mn=False,nmed=3,look=24) for x in X],ignore_index=True); f=f[~f['cat'].astype(str).isin(['Financials'])]
        for c in('event','cat','series','ticker'): f[c]=f[c].astype(str).astype('category')
        f=early(f); f=f[(f.tocut>=-5)|~f.dated]
        # touch fill at d+1 = strict fill at d, paid one cent less (hopeful: we are first in the queue)
        for nm,add,dd in(('strict',0.,d),('touch',1.,d+1)):
            for ex in('g','gm'):
                z=f.copy(); z['gs']=z.gs-z.g+z[ex]; z['g']=z[ex]+add
                for sd,k in(('both',z.Y>=0),('NO',z.Y==0),('NO, gap 10+',(z.Y==0)&(z.gap>=10)),('NO, gap 10+, quiet market',(z.Y==0)&(z.gap>=10)&(z.nsw<=30))): R.append(line(z[k],step=step,d=dd,fill=nm,exit='hold' if ex=='g' else 'offer at fair',side=sd))
R=pd.DataFrame(R);R.to_csv(H+'/out/mm.csv',index=False,float_format='%.3f')
print(R[['step','d','fill','exit','side']+[c+p for p in 'ABC' for c in('n','g','t','w100','t100','usd100')]].round(1).to_string(index=False))
