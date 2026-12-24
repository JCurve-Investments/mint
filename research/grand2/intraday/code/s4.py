from ridge import *
import itertools,sys
A,Bm=sys.argv[1],sys.argv[2];ms=months(A,Bm);ix={k:i for i,k in enumerate(FN)}
SG=dict(P96=dict(PREM96=1),P288=dict(PREM288=1),Pmix=dict(PREM12=1,PREM96=1,PREM864=1),Pslow=dict(PREM96=1,PREM288=1,PREM864=1),
 P96_peer=dict(PREM96=1,PEER96=.5),Pmix_peer=dict(PREM12=1,PREM96=1,PREM288=1,PEER24=.4,PEER96=.6),Pmix_all=dict(PREM12=1,PREM96=1,PREM288=1,PEER24=.3,PEER96=.5,LEAD48=.3,FLOW288=.3,LOWVOL=.3))
def mk(sig,mode,excl):
    def f(m,d):
        s=sum(np.nan_to_num(d['X'][:,:,ix[k]])*c for k,c in sig.items());s=np.where(d['ok'],s,np.nan)
        if excl:
            p=np.where(d['ok'],d['raw_prem']*1e4,np.nan);p=p-np.nanmedian(p,1,keepdims=True);s=np.where((p<-20)&(s>0),np.nan,s)
        return weights(d,s,mode)
    return f
R=[]
for (n,sg),mode,ex,(b,e) in itertools.product(SG.items(),('rank','rankiv','top20'),(0,1),((.5,1),(1.,1),(1.5,1),(0,24),(.5,24))):
    o=run(ms,mk(sg,mode,ex),band=b*(1.5 if mode=='top20' else 1),every=e);R.append((stat(o)['sh'],min(stat(q)['sh'] for _,q in o.groupby(o.index.year)),line(f'{n} {mode} ex{ex} b{b} ev{e}',o)))
R.sort(key=lambda x:-x[0])
for r in R[:35]:print(r[2])
print('-- by worst year');R.sort(key=lambda x:-x[1])
for r in R[:15]:print(r[2])
print(len(R),'variants')
json.dump([r[2] for r in R],open(RUN+f's4_{A}_{Bm}.json','w'))
