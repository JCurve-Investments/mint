"""Devil A: the honest engine with own code, its settings varied (labelled: chosen after seeing -4.3), and copies without skill."""
import json,os,sys,numpy as np,pandas as pd
R="/tmp/e8/raw"; V={r["code"]:r for r in json.load(open("/home/user/mint/research/resolve153/out/verdicts.json"))["rows"]}
M=pd.read_parquet(f"{R}/t3/best.parquet").best.fillna(0)["2015-07-20":"2025-06-30"]; m=M.values; ix=M.index; Y=ix.year.values; n=len(m)
def series():
    X={}
    for c,r in V.items():
        if r["inside"] and c!="TM-CARRY": continue
        s=None
        for d in ("r153","p226"):
            f=f"{R}/{d}/{c}.parquet"
            if os.path.exists(f):
                s=pd.read_parquet(f).r; s=s[~s.index.duplicated()]; k=s.index.intersection(ix)
                if len(k) and (s[k]-M[k]).abs().max()>1e-9: break
                s=None
        if s is not None: X[c]=(s[k]-M[k]).reindex(ix)
    return pd.DataFrame(X)
D=series(); D=D.loc[:,D.std()>1e-7]; C=list(D); fam=np.array([V[c]["family"] for c in C])
def eq(new,base): return 36500*(new.mean()/new.std()*base.std()-base.mean())
def boot(a,b,L=91,B=3000):
    g=np.random.default_rng(8);N=len(a);k=N//L;o=[]
    for _ in range(B): j=(g.integers(0,N-L+1,k)[:,None]+np.arange(L)).ravel(); o.append(eq(a[j],b[j]))
    return np.std(o)
def run(Z,S,y,cap=.3,frac=.5,prior=1.,tmin=1.,best=True,resid=False,size="full",first=2019,full=False,mult=3.,active=0):
    out=np.zeros(n); picks={}; W={}
    for yr in range(first,2026):
        P=Y<yr; cand=[]
        for j in range(Z.shape[1]):
            i=P&S[:,j]
            if i.sum()<730: continue
            if active and (np.abs(Z[i,j])>1e-9).sum()<active: continue      # repair: must have traded on so many past days
            z=Z[i,j]; b=y[i]; sc=min(1.,.2*b.std()/z.std()) if z.std()>1e-9 else 0      # size from the past only
            if sc==0: continue
            z=z*sc; be=np.cov(z,b)[0,1]/b.var(); e=z-be*b; k=len(e)//91; bl=e[:k*91].reshape(k,91).mean(1); a=36500*e.mean(); se=36500*bl.std(ddof=1)/k**.5
            if se<=0 or a/se<=tmin: continue
            cand.append((a/(1+(se/prior)**2),j,e.var(),sc,be))
        if best:
            q={}
            for t in cand:
                if fam[t[1]] not in q or t[0]>q[fam[t[1]]][0]: q[fam[t[1]]]=t
            cand=list(q.values())
        if not cand: continue
        k=y[P].mean()/y[P].var(); w={}; d=np.zeros(n)
        for h,j,v,sc,be in cand: u=min(mult,frac*h/36500/v/k); w[C[j]]=u*sc; d+=u*sc*(np.nan_to_num(Z[:,j])-(be*y if resid else 0))
        i=P&(d!=0); q=d[i].std()/y[i].std(); s=min(1,cap/q); out[Y==yr]=d[Y==yr]*s; picks[yr]={c:round(x*s,2) for c,x in w.items()}
    return out,picks
Z=D.values; S=np.isfinite(Z); Zf=np.nan_to_num(Z); t=Y>=2019
def score(d,y=m): return eq((y+d)[t],y[t])
if __name__=="__main__":
    print(len(C),"series"); d,P=run(Zf,S,m); print(f"own engine {score(d):+.2f} ({boot((m+d)[t],m[t]):.2f}), raw {36500*d[t].mean():+.2f}, added risk {d[t].std()/m[t].std():.2f}, link with MINT {np.corrcoef(d[t],m[t])[0,1]:+.2f}"); [print(k,v) for k,v in P.items()]
    f=lambda **k:(lambda q:f"{score(q[0]):+.2f} ({boot((m+q[0])[t],m[t],B=800):.2f}), risk {q[0][t].std()/m[t].std():.2f}")(run(Zf,S,m,**k))
    for nm,k in {"cap .20":dict(cap=.2),"cap .10":dict(cap=.1),"quarter size":dict(frac=.25),"tenth size":dict(frac=.1),"t above 2":dict(tmin=2.),"t above 0":dict(tmin=0.),"prior .5":dict(prior=.5),"prior .5, t 2, cap .1":dict(prior=.5,tmin=2.,cap=.1),"all passing ideas":dict(best=False),"MINT link taken out":dict(resid=True),"start 2021":dict(first=2021)}.items(): print(f"{nm:26s}",f(**k),flush=True)
    # by pick: contribution
    tot={}
    for y_,w in P.items():
        for c,x in w.items(): z=x*Zf[Y==y_,C.index(c)]; tot[c]=tot.get(c,0)+100*z.sum()
    print("sum over 6.5 years, % of account:",{c:round(v,1) for c,v in sorted(tot.items(),key=lambda q:q[1])})
    for ex in ("FULLMODEL-BTC","S2-CLUES","GOLD-COT"): S2=S.copy(); S2[:,C.index(ex)]=False; q,_=run(Zf,S2,m); print("without",ex,round(score(q),2))
    # copies without skill
    Z0=Zf.copy()
    for j in range(len(C)): i=S[:,j]; be=np.cov(Zf[i,j],m[i])[0,1]/m[i].var(); Z0[i,j]-=Zf[i,j].mean()-be*m[i].mean()
    g=np.random.default_rng(99); o=[]
    for _ in range(int(sys.argv[1]) if len(sys.argv)>1 else 150):
        j=(g.integers(0,n-91,n//91+1)[:,None]+np.arange(91)).ravel()[:n]; y=m[j]; q=S&S[j]; e,_=run(np.where(q,Z0[j],0.),q,y); o.append((score(e,y),e[t].std()/y[t].std()))
    o=np.array(o); print(f"no skill: mean {o[:,0].mean():+.2f}, spread {o[:,0].std():.2f}, share at or below ours {np.mean(o[:,0]<=score(d)):.2f}, added risk {o[:,1].mean():.2f}")
    # class 2 ideas
    s=Y*1000>=0; s=np.asarray(ix>="2020-07-01"); K=("FUND-MOMENTUM","CARRY-K1K4")
    for cap in (None,.1): 
        d=sum(Zf[:,C.index(c)] for c in K); a=(m+d)[s]; print("class 2 together",f"{eq(a,m[s]):+.2f} ({boot(a,m[s]):.2f}) risk {d[s].std()/m[s].std():.2f}"); break
    for c in K: a=(m+Zf[:,C.index(c)])[s]; print("  alone",c,f"{eq(a,m[s]):+.2f} ({boot(a,m[s]):.2f})")
    d=.5*Zf[:,C.index("FUND-MOMENTUM")]+.5*.0034/365*s; a=(m+d)[s]; mo=pd.Series(m[s],ix[s]).resample("ME").sum(); an=pd.Series(a,ix[s]).resample("ME").sum(); top=mo.nlargest(12).index; print("half momentum + resting at .17:",f"{eq(a,m[s]):+.2f} ({boot(a,m[s]):.2f})","best 12 months kept",round(100*an[top].sum()*m[s].std()/a.std()/mo[top].sum(),1))
