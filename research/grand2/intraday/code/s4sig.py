from ridge import *
ix={k:i for i,k in enumerate(FN)}
SG=dict(P96=dict(PREM96=1),P288=dict(PREM288=1),Pmix=dict(PREM12=1,PREM96=1,PREM864=1),Pslow=dict(PREM96=1,PREM288=1,PREM864=1),
 P96_peer=dict(PREM96=1,PEER96=.5),Pmix_peer=dict(PREM12=1,PREM96=1,PREM288=1,PEER24=.4,PEER96=.6),Pmix_all=dict(PREM12=1,PREM96=1,PREM288=1,PEER24=.3,PEER96=.5,LEAD48=.3,FLOW288=.3,LOWVOL=.3))
def mk(sig,mode,excl):
    def f(m,d):
        s=sum(np.nan_to_num(d['X'][:,:,ix[k]])*c for k,c in sig.items());s=np.where(d['ok'],s,np.nan)
        if excl:
            p=np.where(d['ok'],d['raw_prem']*1e4,np.nan);p=p-np.nanmedian(p,1,keepdims=True);s=np.where((p<-20)&(s>0),np.nan,s)
        return weights(d,s,mode)
    return f
