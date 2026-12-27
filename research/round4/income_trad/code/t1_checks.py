from opt import *
rg=np.random.default_rng(5); n=252*400
# fair world: flat smile, vol constant .16, index = .16
S=100*np.exp(np.cumsum(rg.standard_normal(n)*.16/np.sqrt(252)-.16**2/2/252)); V=np.full(n,.16)
for nm,kw in (('fair, no cost',dict(costv=0,costn=0)),('fair, cost',{}),):
    x,ml,p=book(S,V,0.,0.,b=1e-9,**kw); m=pd.Series(x); print(nm,'mean %/yr',x.mean()*252*100,'sr',sr(x,252),'se',1/np.sqrt(400))
x,_,_=book(S,V+.03,0.,0.,b=1e-9); print('3 points dear',x.mean()*252*100,sr(x,252))
x1,_,_=book(S[:5000],V[:5000],0.,0.); S2=S[:5000].copy(); S2[4000:]*=.7; x2,_,_=book(S2,V[:5000],0.,0.); print('future change leaves past',np.abs(x1[:4000]-x2[:4000]).max())
print('atm for index .10 .20 .40',atm(np.array([.1,.2,.4]),.22), 'b.30',atm(np.array([.2]),.30))
