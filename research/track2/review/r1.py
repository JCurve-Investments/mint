"""Review items 1 and 5. Own code: skill-free copies by flipping the sign of whole calendar blocks of each idea's own part (MINT's days stay as they were)."""
import sys, os, json; os.environ["OMP_NUM_THREADS"]="4"; os.environ.setdefault("E8_RAW","/tmp/e8/raw"); sys.path.insert(0,"/home/user/mint/research/p226")
import numpy as np, pandas as pd, bench
from scipy.stats import norm
M=bench.mint()["best"]; b=M.values; ix=M.index; T=len(b); Y=365**.5; RAW=os.environ["E8_RAW"]
ideas=json.load(open("/home/user/mint/research/track2/out/ideas.json")); N29=list(ideas); V={r["code"]:r for r in json.load(open("/home/user/mint/research/p226/out/verdicts.json"))["rows"]}
D={}
for c,r in V.items():
    f=f"{RAW}/p226/{c}.parquet"
    if r["inside"] or not r["traded"] or not os.path.exists(f): continue
    s=pd.read_parquet(f).r; w=r["real"].get("window"); d=s.loc[w[0]:w[1]].dropna().sub(M).dropna().reindex(ix)
    if c=="FUNDING-PARK": d-=.32/36500
    if d.notna().sum()>365 and d.std()>1e-9: D[c]=d/d.std()
C=list(D); X=np.array([D[c].values for c in C]).T; S=~np.isnan(X); Z=np.where(S,X,0.); n=S.sum(0); P=len(C); J=np.array([C.index(c) for c in N29]); j20=np.asarray(ix>="2020-07-01"); srm=b.mean()/b.std()*Y
B=S*b[:,None]; mb=B.sum(0)/n; vb=np.array([b[S[:,j]].std() for j in range(P)]); mz=Z.sum(0)/n; cov=(Z*B).sum(0)/n-mz*mb; beta=cov/vb**2; al=mz-beta*mb; R=(Z-al-beta*b[:,None])*S
def alone(Z):      # gain at 20% of MINT's risk, each on its own days
    m=Z.sum(0)/n; v=(Z**2).sum(0)/n-m*m; k=.2*vb/np.sqrt(v); c=(Z*B).sum(0)/n-m*mb; return 36500*((mb+k*m)*vb/np.sqrt(vb**2+k*k*v+2*k*c)-mb)
def pick(Z): g=alone(Z); o=np.argsort(-np.where((g>0)&(g<=3),g,-99)); return o[:29],g
def mix(Z,J):      # equal small risk, added risk 30% of MINT's, July 2020 on
    sd=np.array([Z[S[:,j],j].std() for j in J]); d=(Z[:,J]/sd).sum(1)[j20]; x=b[j20]; d=d*.3*x.std()/d.std(); y=x+d; return 36500*(y.mean()*x.std()/y.std()-x.mean())
real=mix(Z,J); JR,g=pick(Z); rr=mix(Z,JR); print("parts",P,"real 29",round(real,2),"same rule real",round(rr,2),"overlap",len(set(JR)&set(J)),"gains 0-3:",((g>0)&(g<=3)).sum(),"above 3:",[C[i] for i in np.where(g>3)[0]], "gains of the 29:",np.round(np.sort(g[J]),2))
rng=np.random.default_rng(77); base=beta*b[:,None]*S
def copies(L,K,add=None,kind="sign",drag=0.,plant=0,sr=0.):
    O=[]; H=[]; q0=np.arange(T)//L
    for _ in range(K):
        q=(np.arange(T)+rng.integers(L))//L; e=(rng.choice([-1.,1.],q.max()+1) if kind=="sign" else rng.standard_normal(q.max()+1))[q]; W=base+R*e[:,None]+drag/Y*S
        if plant: t=rng.choice(P,plant,replace=False); a=np.zeros(P); a[t]=sr; W=W+a/Y*S
        jj,g=pick(W); O.append(mix(W,jj)); H.append(((g>0)&(g<=3)).sum())
    O=np.array(O); return dict(mean=round(O.mean(),2),sd=round(O.std(),2),q95=round(np.quantile(O,.95),2),as_good_real29=round((O>=real).mean(),3),as_good_same_rule=round((O>=rr).mean(),3),n_pos=round(np.mean(H),1)),O
out={}
for nm,a in {"flip 91-day blocks":dict(L=91,K=600),"flip 30-day blocks":dict(L=30,K=300),"flip 180-day blocks":dict(L=180,K=300),"flip, with the average cost drag -.10":dict(L=91,K=200,drag=-.10),"flip, drag -.25 (prior centre)":dict(L=91,K=200,drag=-.25)}.items(): out[nm],o=copies(**a); print(nm,out[nm],flush=True); null=o if nm=="flip 91-day blocks" else null
q=np.quantile(null,.95)
for sr in (.2,.3,.5): r,o=copies(91,150,plant=29,sr=sr); print("plant 29 ideas of true",sr,r,"power",(o>=q).mean())
for sr in (.1,.2,.3): r,o=copies(91,150,plant=P,sr=sr); print("ALL parts true",sr,r["mean"],"power",(o>=q).mean())
# --- posterior
k=T//91; sd=np.sqrt((R**2).sum(0)/n); gb=R[:k*91].reshape(k,91,-1).sum(1); se=np.maximum(np.sqrt((gb**2).sum(0))/n/sd*Y,np.sqrt(365/n)); a=al/sd*Y; ok=n>=730
mu=np.arange(-1.,.51,.05); ta=np.arange(.02,1.2,.04); 
def hyper(a,s,wt=1.): v=ta[None,:,None]**2+s**2; l=wt*(-.5*np.log(v)-.5*(a-mu[:,None,None])**2/v).sum(-1); w=np.exp(l-l.max()); return w/w.sum()
def post(aj,sj,H,els=(),x=.25):
    m,t=np.meshgrid(mu,ta,indexing="ij"); W=1/t**2+1/sj**2; Q=m/t**2+aj/sj**2; ev=0
    for e,s in els: W=W+1/(s*s+x*x); Q=Q+e/(s*s+x*x)
    pm=Q/W; return float((H*pm).sum()),float((H*norm.cdf(pm*np.sqrt(W))).sum())
Hs={"all parts":hyper(a[ok],se[ok]),"errors as if 1 in 3 parts independent":hyper(a[ok],se[ok],1/3)}; h=Hs["all parts"]; i=np.unravel_index(h.argmax(),h.shape); print("prior",mu[i[0]],ta[i[1]],"n",ok.sum())
bh=.17/.99
for c in "BRK-MONTH TM-LEARN INDEX-DIPS NEWS-BURST Q8-CARRY V2-PREFED".split():
    j=C.index(c); els=[(e["sr"],e["se"]) for e in ideas[c]["elsewhere"]]; r={kk:tuple(round(z,3) for z in post(a[j],se[j],H,els)) for kk,H in Hs.items()}; fx=np.zeros_like(h); fx[i]=1; r["best single prior"]=tuple(round(z,3) for z in post(a[j],se[j],fx,els)); r["own only"]=tuple(round(z,3) for z in post(a[j],se[j],h)); r["other market counted 10 breadth"]=tuple(round(z,3) for z in post(a[j],se[j],h,[(e/10**.5,s/10**.5) for e,s in els]))
    print(c,"own %.2f (%.2f)"%(a[j],se[j]),"theirs",round(ideas[c]["post"],3),round(ideas[c]["chance"],3),r)
