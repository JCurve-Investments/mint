from ridge import *
yrs=[('2020-03','2020-12'),('2021-01','2021-12'),('2022-01','2022-12')]
prem=[k for k in FN if k.startswith(('PREM','FUND'))]
def cv(h,lam,use,mode,band,every,fee=.0005,spread=1.):
    o=[]
    for y in yrs:
        tr=[m for z in yrs if z!=y for m in months(*z)];o.append(run(months(*y),tgt(fit(tr,h,lam,use),mode),band=band,every=every,fee=fee,spread=spread))
    return pd.concat(o)
w=fit(months('2020-03','2022-12'),8);print({k:round(1e3*x,1) for k,x in zip(FN,w)});w=fit(months('2020-03','2022-12'),24);print({k:round(1e3*x,1) for k,x in zip(FN,w)})
w1=lambda s:lambda m,d:weights(d,d['X'][:,:,FN.index(s)],'rankiv')
for b in(1.,2.):print(line(f'PREM96 iv band{b}',run(months('2020-03','2022-12'),w1('PREM96'),band=b)))
for use,nm in((None,'all'),(prem,'prem')):
    for h in(8,24):
        for mode in('rank','rankiv'):
            for b,e in((1.,1),(2.,1),(1,8)):
                print(line(f'ridge {nm} h{h} {mode} band{b} ev{e}',cv(h,.3,use,mode,b,e)),flush=True)
