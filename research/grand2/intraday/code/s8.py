from adapt import *
ms=months('2023-01','2023-12');T=atgt(24,12,.3,None,'rank',0);k=[];o=mrun(ms,T,band=1.,keep=k)
print((o.n.groupby(o.index.strftime('%Y-%m')).sum()*100).round(2).to_dict())
for m,PN,W,X in k:
    d=get(m);p=PN.sum(0)*100;i=np.argsort(p)
    print(m,'long',round(PN[W>0].sum()*100,2),'short',round(PN[W<0].sum()*100,2),[(d['syms'][j],round(float(p[j]),2),'L' if W[:,j].mean()>0 else 'S') for j in list(i[:3])+list(i[-2:])])
for m in('2021-06','2022-06','2023-01','2023-09','2024-01'): 
    w=wts(m,24);print(m,{FN[j]:round(w[j]*1e3) for j in np.argsort(-abs(w))[:9]})
