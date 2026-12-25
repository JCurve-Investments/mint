"""Devil A: how much can a list of today's survivors inflate a 12-1 strength book? Made-up shares WITHOUT any momentum; then the same with real momentum."""
import numpy as np
T=480; M=1200
def ls(R,skip,look):
    """R: months x shares (nan when not alive). risk-adjusted third against third, yearly reward for risk"""
    c=np.cumsum(np.nan_to_num(R),0); ok=np.isfinite(R); out=[]
    for t in range(look+1,T):
        a=ok[t]&ok[t-look]; s=c[t-1-skip]-c[t-1-look]
        if a.sum()<30: out.append(np.nan); continue
        q=s[a]; r=R[t,a]; u,d=np.quantile(q,2/3),np.quantile(q,1/3); out.append(np.expm1(r[q>u]).mean()-np.expm1(r[q<=d]).mean())
    x=np.array(out); x=x[np.isfinite(x)]; return x.mean()/x.std()*12**.5, 1200*x.mean()
def world(g,mom=0.,death="losers"):
    sd=g.uniform(.06,.14,M); f=g.standard_normal((T,3)); ld=g.normal(0,.02,(3,M)); e=g.standard_t(5,(T,M))/(5/3)**.5*sd+f@ld; R=e.copy(); alive=np.ones(M,bool); lv=np.zeros(M); pk=np.zeros(M); O=np.full((T,M),np.nan); start=g.integers(0,300,M); start[:M//3]=0; end=np.full(M,T)
    c=np.zeros((T+1,M))
    for t in range(T):
        now=alive&(t>=start); r=e[t]-sd**2/2
        if mom and t>12: s=c[t-1]-c[t-12]; z=(s-s[now].mean())/max(s[now].std(),1e-9); r=r+mom*np.clip(z,-2.5,2.5)
        c[t+1]=c[t]+np.where(now,r,0); O[t,now]=r[now]; lv=np.where(now,c[t+1],0)
        pk=np.maximum(pk,lv)
        if "losers" in death: dead=now&(lv-pk<-2.0)&(g.random(M)<.08); O[t+1:,dead]=np.nan if t+1<T else np.nan; alive&=~dead
        if "winners" in death: k=now&(g.random(M)<.0025); O[t,k]+=.26; alive&=~k
    return O,alive,lv
def run(mom,death,n=24):
    A={}
    for i in range(n):
        g=np.random.default_rng(100+i); O,al,lv=world(g,mom,death); fin=np.where(al,lv,-99); sel=dict(everyone=np.ones(M,bool),alive_today=al,alive_and_top_third=al&(fin>np.quantile(fin[al],2/3)),alive_and_top_tenth=al&(fin>np.quantile(fin[al],.9)))
        # hand-picked: big winners AND famous wrecks
        w=np.abs(fin-np.median(fin[al])); sel["famous_both_ways"]=al&(w>np.quantile(w[al],.75))
        for k,s in sel.items():
            for nm,(a,b_) in dict(m12_1=(1,12),old24_12=(12,24),old36_24=(24,36)).items(): A.setdefault((k,nm),[]).append(ls(O[:,s],a,b_))
        A.setdefault("share_alive",[]).append((al.mean(),0))
    print(f"--- momentum {mom}, deaths: {death}, alive at end {np.mean([x[0] for x in A.pop('share_alive')]):.2f}")
    for k in dict.fromkeys(k for k,_ in A): print(f"{k:22s}",*[f"{nm} SR {np.mean([x[0] for x in A[k,nm]]):+.2f} ({np.std([x[0] for x in A[k,nm]])/n**.5:.2f}), {np.mean([x[1] for x in A[k,nm]]):+.1f}%" for nm in ("m12_1","old24_12","old36_24")],sep=" | ",flush=True)
if __name__=="__main__":
    run(0,"losers"); run(0,"losers+winners"); run(.003,"losers+winners")
