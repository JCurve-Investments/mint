# remedy for turnover: enter when unusually cheap, keep until the gap is ordinary again
from p1 import *
def book2(z,ret,T,lo=-1.5,hi=0.,cost=.001,lag=1,a=None,b=None,K=5,maxw=None):
    """each name held gets 1/max(K,held) of its group's money; the rest of the group's money stays in the group mean (excess 0)"""
    ix=ret.index; n=len(ix); wk=pd.Series(range(n),ix).groupby(ix.to_period("W-FRI")).last().values; cols=list(ret.columns); Z=z.values; R=ret.fillna(0).values; has=ret.notna().values
    w=np.zeros((n,len(cols))); bb=w.copy(); G=[[i for i,c in enumerate(cols) if T[c]==g] for g in ("mu","bo","eq")]; held=np.zeros(len(cols),bool); tr=np.zeros(n)
    for m,i in enumerate(wk):
        s=i+lag; e=min((wk[m+1] if m+1<len(wk) else n-1)+lag,n-1)
        if s+1>=n: break
        zi=Z[i]; act=[g for g in G if np.isfinite(zi[g]).sum()>=5]; new=np.zeros(len(cols)); base=np.zeros(len(cols))
        held=np.where(np.isfinite(zi),np.where(zi<=lo,True,np.where(zi>=hi,False,held)),False)
        for g in act:
            g=np.array(g); ok=g[np.isfinite(zi[g])]; h=ok[held[ok]]; share=1/len(act)
            if len(h): u=share/max(K,len(h)); new[h]=u; base[ok]+=u*len(h)/len(ok)
        w[s+1:e+1]=new; bb[s+1:e+1]=base
    tr=np.abs(np.diff(w,axis=0,prepend=w[:1])).sum(1)
    o=pd.DataFrame(dict(gross=((w-bb)*R).sum(1),cost=tr*cost,inv=w.sum(1)),ix); o["ex"]=o.gross-o.cost; return o[a:b],w
if __name__=="__main__":
    cl,nv,q,ret,T,miss,vol=frames("2025-06-30"); z=zed(q)
    for lo,hi in ((-1.5,0),(-1.5,-.5),(-2,0),(-2,-.5),(-1,0)):
        for a,b in (("1999","2015-12-31"),("2016","2025-06-30")):
            o,_=book2(z,ret,T,lo,hi,a=a,b=b); print(lo,hi,a,"net .1%",st(o.ex),"net .2%",st(o.gross-2*o.cost)["pts"],"gross",st(o.gross)["pts"],"turn/yr",round(o.cost.mean()*252/.001,1),"invested",round(o.inv.mean(),2))
