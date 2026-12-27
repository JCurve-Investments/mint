"""what made the losing-trend belief jump"""
from two import *
s=soft.run(R1,**P1); E=s[4][:,3]*100; F=s[2][:,3]; g=R1[0]-R1[1]*R1[2]; c=R1[4][:,3]&(R1[1]>0); d=np.flatnonzero(np.abs(np.diff(E))>1)
for i in d[:60]: print(str(RD[i+1])[:10],'belief',round(E[i],2),'->',round(E[i+1],2),'use',F[i+1],'| learned row',str(RD[i])[:10],'result',round(100*g[i],2),'losing' if c[i] else '','losing days so far',c[:i+1].sum(),'typical losing-day swing',round(100*np.sqrt((g[:i+1][c[:i+1]]**2).mean()),2))
x=s[0]; print('P1 cuts earned by year, points of book',pd.Series(100*x,RD).groupby(RD.year).sum().round(2).to_dict())
