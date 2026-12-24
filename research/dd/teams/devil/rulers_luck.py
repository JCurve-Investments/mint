from mine import *; from scipy.stats import spearmanr
X=pd.read_parquet(R+"dd/ideas.parquet"); b=pd.read_parquet(R+"dd/versions.parquet").MINT; c=cash(b.index).values; q=b.values
def paths(x): e=np.cumprod(1+x,-1); return 1-e/np.maximum(np.maximum.accumulate(e,-1),1)
def five(x):
    """average of the five deepest separate falls (new high ends a fall)"""
    d=paths(np.atleast_2d(x)); o=[]
    for z in d:
        k=np.cumsum(z<=0); m=np.zeros(k[-1]+1); np.maximum.at(m,k,z); o.append(np.sort(m)[-5:].mean())
    return np.array(o)
def ulcer(x): return np.sqrt((paths(np.atleast_2d(x))**2).mean(-1))
def es(x):
    x=np.atleast_2d(x); n=x.shape[1]//30; m=np.log1p(x[:,:n*30]).reshape(len(x),n,30).sum(-1); m.sort(axis=1); return -m[:,:max(1,round(n/20))].mean(1)
RU={"worst fall":lambda x:mdd(np.atleast_2d(x)),"five falls":five,"ulcer":ulcer,"worst months":es}
j=bidx(len(q),400); rows={}
for n in X:
    a=X[n].values; k=root(lambda k:cagr(resize(a,c,k)),cagr(q)); y=resize(a,c,k); o={}
    ok=k<5.9; z=c+(a-c)*q.std()/a.std(); A,Q,C=z[j],q[j],c[j]; ea,eq=[365*(np.log1p(t)-np.log1p(C)).mean(1) for t in(A,Q)]
    for r,f in RU.items(): v=ea/f(A)-eq/f(Q); o[r]=round(100*float(f(y)[0]),2) if ok else np.nan; o["g "+r]=round(100*float(np.median(v))/float(np.median(eq/f(Q))),1); o["p "+r]=round(float((v<=0).mean()),2)
    rows[n]=o
T=pd.DataFrame(rows).T; print("MINT",{r:round(100*float(f(q)[0]),2) for r,f in RU.items()}); print(T.sort_values("p five falls").to_string()); 
for r in RU: print(r,"rank agreement with worst fall",round(spearmanr(T["g "+r],T["g worst fall"])[0],2))
T.to_csv("rulers.csv")
MECH={"entry:STRETCH":"st","quant:STRETCH":"st","risk:CUSHION":"cu","quant:CUSHION":"cu","risk:ACCT-VOL":"vol","risk:MAXVOL":"vol","quant:BSC":"vol","portfolio:PUT-SPREAD-ALWAYS":"put","portfolio:PUT-SPREAD-LARGE":"put","portfolio:COLLAR":"put"}
def quick(a,i): z=c+(a-c)*q.std()/a.std(); d=rpf(z[i],c[i])-Rq; return float(np.median(d)),float((d<=0).mean())
i=bidx(len(q),200,seed=5); Rq=rpf(q[i],c[i])
def score(Y,top=6):
    S={n:quick(Y[n].values,i) for n in Y}; by={}
    for n in sorted(S,key=lambda n:(S[n][1],-S[n][0])):
        by.setdefault(MECH.get(n,n),n)
    pk=list(by.values())[:top]; g=quick(Y[pk].mean(axis=1).values,i); return S,pk,g
S,pk,g=score(X); print("real six best by p",pk,g); ex=["entry:LONGSTATE","entry:SPREAD","entry:SCALE2-RE","entry:COOL","risk:CONT","portfolio:INCOME-BUNDLE"]; h=quick(X[ex].mean(axis=1).values,i); print("their six",h)
al=quick(X.mean(axis=1).values,i); print("average of ALL 29",al,st(X.mean(axis=1)))
x0=np.asarray(X)-c[:,None]; y0=q-c; be=(x0*y0[:,None]).mean(0)/(y0**2).mean(); res=(x0-be*y0[:,None])/be; res-=res.mean(0)
D=X.sub(b,axis=0); D=(D-D.mean()).values; n=len(q); O=[]
for sd in range(200):
    gg=np.random.default_rng(5000+sd); k=(gg.integers(0,n-90,n//91+1)[:,None]+np.arange(91)).ravel()[:n]; o={}
    for nm,M in(("their",q[:,None]+D[k]),("beta-free noise",q[:,None]+res[k])):
        Y=pd.DataFrame(M,X.index,X.columns); s,p,gi=score(Y); ha=X.index<X.index[n//2]
        prom=0
        for z in Y:
            if s[z][1]<.2 and s[z][0]>0:
                a=Y[z].values; a=c+(a-c)*q.std()/a.std(); prom+=all(rpf(a[t],c[t])>=rpf(q[t],c[t]) for t in(ha,~ha))
        o|={nm+" g6":gi[0],nm+" p6":gi[1],nm+" best":max(v[0] for v in s.values()),nm+" n<.2":sum(v[1]<.2 for v in s.values()),nm+" halves":prom}
    # generous: every idea is exactly as good as MINT per unit of risk
    Y=q[:,None]+res[k]; Y=(Y-Y.mean(0))/Y.std(0)*q.std()+q.mean(); Y=pd.DataFrame(Y,X.index,X.columns); s,p,gi=score(Y); o|={"equal g6":gi[0],"equal p6":gi[1],"equal best":max(v[0] for v in s.values()),"equal n<.2":sum(v[1]<.2 for v in s.values())}
    O.append(o)
O=pd.DataFrame(O); print(O.quantile([.05,.5,.95]).T.round(3).to_string()); L=quick(X["entry:LONGSTATE"].values,i)[0]; M=max(v[0] for v in S.values())
for nm in("their","beta-free noise","equal"): print(nm,"six: share gain>=real",(O[nm+" g6"]>=h[0]).mean(),"share p<=real",(O[nm+" p6"]<=h[1]).mean(),"best idea>=",M,(O[nm+" best"]>=M).mean())
print("promising apart from second evidence: mean count",O["their halves"].mean(),O["beta-free noise halves"].mean(),"share>=1",(O["their halves"]>0).mean(),(O["beta-free noise halves"]>0).mean())
