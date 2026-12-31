import sys; from i1b import *
g=px('GLD'); o=np.log(g.open.reindex(d)); cl=np.log(g.close.reindex(d)); ni=(np.exp(o.shift(-1)-cl)-1).values; T=len(b); 
for k in(0,.00003,.00005,.0001,.0002):
    e_=e[:T]; x=np.nan_to_num(e_*ni[:T])-2*k*e_+W['ir'][:T]*(1-e_*.7)/252; print(part,'E1 held at night only, one-way cost %.3f%%'%(100*k),'Sharpe %.2f'%S(x),'E1 %.2f'%S(b),'E1 night+ half day %.2f'%S(.5*x+.5*b),'worst fall at equal swing not shown')
