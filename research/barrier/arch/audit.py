"""Part 1: value and needed skill of each kind of decision. python3 audit.py -> out_audit.txt"""
import sys; sys.dont_write_bytecode=True
import pickle,numpy as np,pandas as pd; from scipy.stats import norm,rankdata
P,K,S,C,M,F=pickle.load(open('/tmp/arch3.pkl','rb')); RG=np.array([0,.02,.05,.1,.15,.2,.3,.5,1.]); MAR=(0,.25,.5,1.,99)
def dec(D):
    h=D.E1.values; u=D.u.values; w=D.w0.values; c=D.c.values; x=D.xE.values; n=len(h); O={}; E=lambda:(np.full(n,-1),np.zeros(n)); on=h>.01; st=np.flatnonzero(on&~np.r_[False,on[:-1]]); en=np.flatnonzero(~on&np.r_[False,on[:-1]])
    i,d=E(); j,g=E(); k=0
    for a in st:
        b=en[en>a]; b=b[0] if len(b) else n-1; i[a:b+1]=k; d[a:b+1]=-x[a:b+1]; k+=1
    O['enter']=(i,d,'act')
    k=0
    for b in en:
        q=st[st>b]; e=min(b+20,q[0] if len(q) else n); hl=h[max(0,b-5):b].mean(); j[b:e]=k; g[b:e]=hl*u[b:e]; k+=1
    O['leave']=(j,g,'act')
    i,d=E(); k=0; t=0
    while t<n:
        if on[t]: i[t:t+5]=k; d[t:t+5]=h[t:t+5]*u[t:t+5]; k+=1; t+=5
        else: t+=1
    O['size']=(i,d,'prop')
    for nm,s in(('add',1),('cut',-1)):
        i,d=E(); k=0; t=5
        while t<n:
            z=h[t]-h[t-5]
            if s*z>.05 and h[t]>.01 and h[t-5]>.01: i[t:t+5]=k; d[t:t+5]=-z*u[t:t+5]; d[t]+=c[t]*abs(z)*0; k+=1; t+=5
            else: t+=1
        O[nm]=(i,d,'act')
    i,d=E(); k=0; t=0
    while t<n:
        if not on[t]:
            e=t
            while e<n and e<t+20 and not on[e]: e+=1
            i[t:e]=k; d[t:e]=w[t]*u[t:e]; d[t]-=2*c[t]*w[t]; k+=1; t=e
        else: t+=1
    O['stay out']=(i,d,'act')
    i=np.arange(n); O['in or out, daily']=(i,np.where(on,-h*u,w*u)-c*np.where(on,h,w),'act')      # one turn charged a change (two when it lasts a day)
    i,d=E(); dh=np.r_[0,np.diff(h)]; q=np.flatnonzero(np.abs(dh)>.02); i[q]=np.arange(len(q)); d[q]=-dh[q]*u[q]; O['wait a day']=(i,d,'act'); return O
def run(x,i,d,mode,ppy,rng,nd,RG=RG):
    """gain table by link: points a year at the swing of x"""
    n=i.max()+1
    if n<5: return None
    ok=i>=0; D=np.bincount(i[ok],d[ok],n); mu,sd=D.mean(),D.std(); s0=x.std(); z=norm.ppf((rankdata(D)-.5)/n); z/=z.std(); G=np.zeros((len(RG),len(MAR))); 
    for _ in range(nd):
        e=rng.standard_normal(n)
        for a,r in enumerate(RG):
            b=r*z+(1-r*r)**.5*e; pr=mu+r*sd*b
            for m,mg in enumerate(MAR):
                if mode=='prop':
                    if mg==99: continue
                    A=np.clip(r*sd*b/max(abs(mu),1e-9)/(1+mg*4),-1,1)            # mean-variance size, with shrinking
                elif mode=='sym': A=np.clip(r*b/.2/(1+mg*4),-1,1)*(mg<99)
                else: A=(pr>mg*sd)*1.
                y=x+np.where(ok,A[i],0)*d; G[a,m]+=y.mean()*s0/max(y.std(),1e-12)-x.mean()
    G=G/nd*ppy*100; return dict(n=n/len(x)*ppy,stake=np.abs(D).mean()*100,g=G,real=mu/sd*(n/len(x)*ppy)**.5)
def need(g,t):
    b=g.max(1) if g.ndim>1 else g; b=np.maximum.accumulate(b); return np.interp(t,b,RG) if b[-1]>=t else np.nan
def line(nm,N,st,g,lab):
    b=g.max(1)-g[0].max(); a=need(b,.5); q=need(b,1.); y=lambda r:7.85/(N*r*r) if r==r and r>0 else np.nan; hr=lambda r:50+100*np.arcsin(r)/np.pi if r==r else np.nan
    print(f'{lab:8s} {nm:17s} n/yr {N:6.1f} | one decision moves {st:5.2f}% | perfect {b[-1]:+6.1f} | link for +.5 {a:.3f} ({hr(a):.1f}% right) +1 {q:.3f} ({hr(q):.1f}%) | years to prove the +1 link {y(q):7.1f} | gain by link '+' '.join(f'{r:g}:{v:+.2f}' for r,v in zip(RG,b)))
if __name__=='__main__':
    rng=np.random.default_rng(5); half={}
    for a,ppy in(('btc',365),('gold',252)):
        D=M[a]; kk=D.k.values.mean(); T={}
        for nm,(i,d,mo) in dec(D).items():
            r=run(D.xE.values*kk*.5,i,d*kk*.5,mo,ppy,rng,60); T[nm]=r; line(nm,r['n'],r['stake'],r['g'],a)        # account points: half the money
        half[a]=D.xE*D.k
    X=pd.DataFrame(half).loc['2015-10-01':].fillna(0); m=X.index.to_period('M'); i=pd.factorize(m)[0]; r=run(.5*X.btc.values+.5*X.gold.values,i,.25*(X.btc-X.gold).values,'sym',365,rng,60); line('which half',r['n'],r['stake'],r['g'],'MINT')
    A=[m for m in P if S[m]=='A']; R={}
    for m in A:
        D=P[m][:'2016-12-31']; 
        if len(D)<1000 or D.xE.std()==0: continue
        f=.10/(D.xE.std()*252**.5)
        for nm,(i,d,mo) in dec(D).items():
            r=run(D.xE.values*f,i,d*f,mo,252,rng,4)
            if r: R.setdefault(nm,[]).append((K[m],r))
    for kd in('share','fund','fut','all'):
        for nm,L in R.items():
            l=[r for k,r in L if kd in(k,'all')]; line(nm,np.mean([r['n'] for r in l]),np.mean([r['stake'] for r in l]),np.mean([r['g'] for r in l],0),kd)
