"""breaking point: extra false starts or crashes added at random moments to the real path, with all, half or a quarter of its past rise kept"""
from run6 import *
def base(a,keep):
    W=real.btc() if a=='btc' else real.gold(); k=PPD[a]; n=(len(W['p'])-1)//k*k; b=np.diff(np.log(W['p'][:n+1])); W=dict(W); return W,b-b.mean()*(1-keep),np.log(W['lo'][:n]),W['ir'][:n//k]
def world(a,b,l,ir,stop=None): p=100*np.exp(np.r_[0,np.cumsum(b)]); n=len(b); lo=np.minimum(np.exp(np.minimum(l,b)),1.); return dict(asset=a,p=p,lo=lo,ir=ir,fund=np.zeros(len(ir)),hurt=np.ones(n),stop=np.zeros(n,bool) if stop is None else stop,fail=None,S0=0)
def add_false(a,X,f,s,g):
    W,b,l,ir=X; k=PPD[a]; D=len(ir); n=int(round(f*D/YR[a])); at=np.sort(g.integers(250,D,n)); O=[];L=[];I=[]; c=0
    for t in at:
        O.append(b[c*k:t*k]);L.append(l[c*k:t*k]);I.append(ir[c:t]); c=t
        u=int(g.integers(12,36)) if a=='btc' else int(g.integers(40,91)); d=int(g.integers(2,10)) if a=='btc' else int(g.integers(8,36)); z=s*g.uniform(.75,1.25); m=(u+d)*k; j=int(g.integers(0,len(b)-m)); e=b[j:j+m]; sc=.8*(b[max(0,t-90)*k:t*k].std()/max(e.std(),1e-9)); e=(e-e.mean())*sc
        e=e+np.r_[np.full(u*k,z/(u*k)),np.full(d*k,-z/(d*k))]; O.append(e);L.append(np.minimum(e,0)-.3*np.abs(e));I.append(np.full(u+d,ir[min(t,D-1)]))
    O.append(b[c*k:]);L.append(l[c*k:]);I.append(ir[c:]); return world(a,np.concatenate(O),np.concatenate(L),np.concatenate(I))
def add_crash(a,X,f,s,g):
    W,b,l,ir=X; k=PPD[a]; b=b.copy(); l=l.copy(); D=len(ir); n=int(round(f*D/YR[a])); st=np.zeros(len(b),bool)
    for t in g.integers(250*k,len(b)-2*k,n): z=np.log(1-s); b[t]+=z; l[t]=min(l[t],b[t]); st[t+1:t+1+k]=True      # one bar, no order for a day, no recovery
    return world(a,b,l,ir,st)
def zig(q,x,M):
    """rises of at least x (log) that took at most M days and then lost 80% or more of themselves"""
    y=np.log(q); lo=y[0]; il=0; hi=y[0]; ih=0; n=0
    for i in range(len(y)):
        if y[i]>hi: hi=y[i]; ih=i
        if y[i]<=lo:
            if hi-lo>=x and ih-il<=M: n+=1
            lo=y[i]; il=i; hi=y[i]; ih=i
        elif hi-lo>=x and hi-y[i]>=.8*(hi-lo):
            n+=ih-il<=M; lo=y[i]; il=i; hi=y[i]; ih=i
        if hi-lo>=x and ih-il>M: lo=y[i]; il=i; hi=y[i]; ih=i
    return n
def starts(W):
    """entries of the plain signal (30-day trend / 50 over 200) that ended lower than they began: per year, average loss"""
    a=W['asset']; q=W['p'][::PPD[a]]; s=(np.r_[np.zeros(30),q[30:]>q[:-30]] if a=='btc' else np.nan_to_num(mean(q,35)>mean(q,138))).astype(int); d=np.diff(np.r_[0,s,0]); i=np.flatnonzero(d==1); j=np.minimum(np.flatnonzero(d==-1),len(q)-1); r=np.log(q[j]/q[i]); y=len(q)/YR[a]; return len(r)/y,(r<0).sum()/y,100*np.expm1(r[r<0].mean())
for a in('btc','gold'):
    MM=60 if a=='btc' else 130; EV=(29 if a=='btc' else 86.5)/YR[a]; yr=YR[a]; W=real.btc() if a=='btc' else real.gold(); q0=W['p'][::PPD[a]]; ny=len(q0)/yr; k=PPD[a]
    print('\n==',a,'years',round(ny,1),'real rise a year (log)',round(100*np.log(q0[-1]/q0[0])/ny,1)); FS=(.1,.2,.3,.45) if a=='btc' else (.05,.10,.15,.22); CS=(.2,.35,.5,.7) if a=='btc' else (.05,.1,.15,.25)
    print('real false rises a year',{x:round(zig(q0,x,MM)/ny,2) for x in FS},'| entries, losing entries a year, average loss',np.round(starts(W),2))
    p=W['p']; low=W['lo']*p[:-1]; dd=low[k-1:]/p[:len(low)-k+1]-1
    for x in CS+((.10,.15) if a=='btc' else (.03,.07)):
        i=np.flatnonzero(dd<=-x); e=[]; 
        for t in i:
            if not e or t-e[-1]>10*k: e.append(t)
        L=30*k if a=='btc' else 60; up=[t for t in e if t>L and p[t]>p[t-L]]; print(f'  real falls of {x:.0%} within a day (lowest price): {len(e)} = {len(e)/ny:.2f} a year, of which after a rise {len(up)}')
    print('  worst',[(str(W["days"][t//k])[:10],round(100*dd[t],1)) for t in np.argsort(dd)[:1]])
    fam=[m for m in adv6.WORLDS if (m[0]=='b')==(a=='btc')]
    for m in fam:
        z=[]
        for h in range(40): w=adv6.make(m,h); S=w['S0']; w=dict(w,p=w['p'][S*k:]); y=len(w['p'])/k/yr; qq=w['p'][::k]; z.append([zig(qq,x,MM)/y for x in FS]+list(starts(w)))
        print('  ',m,'false rises a year at the same sizes',np.nanmean(z,0)[:4].round(1),'entries, losing, average loss',np.nanmean(z,0)[4:].round(1))
    for sp in((5,16),(9,32),(16,55),(30,100)) if a=='btc' else ((15,50),(25,85),(45,150),(90,300)):
        e=[(lambda w:lg(ret(w),yr)-lg(cash(w)[w['S0']:],yr))(adv6.make(fam[2],h,sp)) for h in range(40)]; print('   no trend, swings of',sp,'days: E1 above T-bills',round(np.mean(e),1),'err',round(np.std(e)/40**.5,1))
    for keep in(1.,.5,.25):
        X=base(a,keep); W0=world(a,*X[1:]); ex=lambda w:(lambda r:lg(r,yr)-lg(cash(w),yr))(ret(w)); e0=ex(W0); print(f' -- {keep:.0%} of the past rise kept: E1 above T-bills {e0:.1f} log points a year')
        for nm,F,Z,fr in(('false starts',add_false,FS,(1,2,4,8,16,32) if a=='btc' else (.5,1,2,3)),('crashes',add_crash,CS,(.25,.5,1,2,4) if a=='btc' else (.1,.25,.5,1,2))):
            for s in Z:
                v=[e0];sd=[0]
                for f in fr: z=[ex(F(a,X,f,s,np.random.default_rng([h,int(100*f),int(100*s)]))) for h in range(20)]; v.append(np.mean(z)); sd.append(np.std(z)/20**.5)
                f0=np.r_[0,fr]; v=np.array(v); br=next((f0[i]+(f0[i+1]-f0[i])*v[i]/(v[i]-v[i+1]) for i in range(len(fr)) if v[i]>0>=v[i+1]),None) if e0>0 else 0
                print(f'   {nm} {s:.2f}: at {list(fr)} a year',v[1:].round(1),'err',round(max(sd),1),'| breaks at',None if br is None else round(br/(1+br*EV) if nm=='false starts' else br,2),'a lived year')
