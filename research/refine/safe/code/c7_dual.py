"""Attack on GROWTH's double use of the crash dollars: they are spent in a crash, and the rebound then asks for margin."""
from c6_combos import *
if __name__=="__main__":
    M=MK['real']; x=hh.reindex(pd.date_range(M.days[0],periods=24*M.n,freq='h')); top=x.h.rolling(25,min_periods=1).max(); f=(x.l/top-1); gone=(f<-.10).astype(float).rolling(48,min_periods=1).max(); g6=gone.values.reshape(-1,6).max(1); print('share of time dollars counted as spent',g6[4*72:].mean()); T_=[]
    for kk in(.06,.09,.12,.144):
        for nm,e in(('plain',{}),('80% value, 5% demand',dict(hair=.8,mm=.05))):
            for lab,dol in(('dollars always there',.10/.9),('dollars spent for 48 h after a 10% fall',.10/.9*(1-g6)),('no dollars',0.)):
                F=[int(fin(W2,G2,'real',o,**(dict(kap=kk/.9,dol=dol,trig=.02/.9)|e))[0].forced['2015-10':].sum()) for o in range(24)]; r=dict(coins_at_exchanges=100*kk,test=nm,dollars=lab,forced_mean=float(np.mean(F)),forced_most=max(F),hours_with=sum(v>0 for v in F)); T_.append(r); print(r)
    save('dual',T_)
