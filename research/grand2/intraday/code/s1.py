from strat import *
ms=months('2020-03','2022-12');ix={k:i for i,k in enumerate(FN)}
def T(sig,mode='rank'): return lambda m,d: weights(d,np.nan_to_num(sum(d['X'][:,:,ix[s]]*c for s,c in sig),nan=np.nan),mode)
for name,sig in dict(REV3=[('REV3',1)],REV12=[('REV12',1)],PEER12=[('PEER12',1)],PREM1=[('PREM1',1)],PREM12=[('PREM12',1)],PREM96=[('PREM96',1)],PREM288=[('PREM288',1)],PREM864=[('PREM864',1)],FUND3=[('FUND3',1)],FUND21=[('FUND21',1)],PREMmix=[('PREM12',1),('PREM96',1),('PREM864',1)],LOWVOL=[('LOWVOL',1)]).items():
    for band,ev in ((0,1),(0,8),(1.,1),(1.,8)): print(line(f'{name} rank band{band} ev{ev}h',run(ms,T(sig),band=band,every=ev)))
