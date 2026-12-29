from lib import *; from scipy.stats import norm; import time; T0=time.time()
def gpd(y):
    """probability weighted moments, then limited shape: y excesses"""
    y=np.sort(y); n=len(y); a0=y.mean(); a1=((n-1-np.arange(n))/(n-1)*y).mean(); k=a0/(a0-2*a1)-2; xi=np.clip(-k,-.3,.5); return xi,a0*(1-xi)
def models(r,sig=None):
    """r daily moves; sig swing known at the end of each day. -> dict of (swing for next day s, tail set kind)"""
    n=len(r); s20=np.sqrt(ew(r*r,20)) if sig is None else sig; s5=np.sqrt(ew(r*r,4)); s1y=np.array([np.sqrt((r[max(0,i-364):i+1]**2).mean()) for i in range(n)]); return s20,s5,s1y
def har(r,s,h,t0):
    """log swing of the next h days on three logs, refitted yearly; ridge towards the plain swing. returns swing per day"""
    s20,s5,s1=s; n=len(r); c=np.r_[0,np.cumsum(r*r)]; H=max(h,5); y=np.full(n,np.nan); y[:n-H]=np.log(np.sqrt((c[1+H:]-c[1:n-H+1])/H)+1e-5); L=np.log(np.c_[s20,s5,s1]+1e-6); A=np.c_[np.ones(n),L[:,1]-L[:,0],L[:,2]-L[:,0]]; o=s20.copy()
    for t in range(t0,n,365):
        i=np.arange(120,t-H); b=np.linalg.solve(A[i].T@A[i]+np.diag([1.,40,40]),A[i].T@(y[i]-L[i,0])); j=slice(t,min(t+365,n)); o[j]=np.exp(L[j,0]+A[j]@b)
    return o
Q=(.01,.05)
def fore(r,h,sig=None,t0=365,step=5):
    n=len(r); s=models(r,sig); s20=s[0]; c=np.r_[0,np.cumsum(np.log1p(r))]; fw=np.full(n,np.nan); fw[:n-h]=np.expm1(c[1+h:]-c[1:n-h+1])
    lr=np.sqrt(np.cumsum(r*r)/np.arange(1,n+1)); thr=-2*lr*h**.5; sh=har(r,s,h,t0); med=pd.Series(s20).rolling(365,min_periods=60).median().values; calm=np.zeros(n)
    for i in range(1,n): calm[i]=0 if s20[i]>med[i] else calm[i-1]+1
    lc=calm>=60; out={k:np.full((n,5),np.nan) for k in 'USFVCH'}                       # q1,q5,es1,es5,p
    z20=fw/(s20*h**.5); zh=fw/(sh*h**.5)
    for t in range(t0,n-h):
        k=t0+(t-t0)//step*step
        if k==t:
            m=k-h+1; a=z20[60:m]; zs=np.sort(a); hs=np.sort(zh[60:m]); us=np.sort((fw/(lr*h**.5))[60:m]); nz=len(zs)
            def tail(x): return [np.quantile(x,q) for q in Q]+[x[:max(int(np.ceil(q*len(x))),1)].mean() for q in Q]
            tz,th,tu=tail(zs),tail(hs),tail(us); u=np.quantile(zs,.10); ex=u-zs[zs<u]; xi,be=gpd(ex); f=lambda q:be*np.log(.10/q) if abs(xi)<1e-6 else be/xi*((q/.10)**-xi-1); tv=[u-f(q) for q in Q]+[u-(f(q)+(be+xi*f(q))/(1-xi)) for q in Q]
            B={}
            for b in(False,True):
                x=np.sort(a[lc[60:m]==b]); w=len(x)/(len(x)+250*h**.5); tb=tail(x) if len(x)>30 else tz; B[b]=([w*i+(1-w)*j for i,j in zip(tb,tz)],x,w)
        g=s20[t]*h**.5; out['S'][t]=[g*norm.ppf(q) for q in Q]+[-g*norm.pdf(norm.ppf(q))/q for q in Q]+[norm.cdf(thr[t]/g)]
        out['F'][t]=[g*v for v in tz]+[np.searchsorted(zs,thr[t]/g)/nz]
        y=thr[t]/g; pv=(.10*max(1+xi*(u-y)/be,1e-9)**(-1/xi) if abs(xi)>1e-6 else .1*np.exp(-(u-y)/be)) if y<u else np.searchsorted(zs,y)/nz; out['V'][t]=[g*v for v in tv]+[pv]
        tb,x,w=B[bool(lc[t])]; out['C'][t]=[g*v for v in tb]+[(w*np.searchsorted(x,y)/max(len(x),1)+(1-w)*np.searchsorted(zs,y)/nz)]
        gh=sh[t]*h**.5; out['H'][t]=[gh*v for v in th]+[np.searchsorted(hs,thr[t]/gh)/len(hs)]
        gu=lr[t]*h**.5; out['U'][t]=[gu*v for v in tu]+[np.searchsorted(us,-2)/len(us)]
    return fw,thr,out,lc
def fz(y,v,e,a): return -1.*(y<=v)*(v-y)/(a*e)+v/e+np.log(-e)-1                                     # Patton, Ziegel, Chen (2019), smaller is better
def score(fw,thr,out,h,name):
    o=np.isfinite(out['S'][:,0])&np.isfinite(fw); y=fw[o]; E=(y<thr[o]).astype(float); R=[]; D={}
    for k,f in out.items():
        f=f[o]; p=np.clip(f[:,4],0,1); br=(p-E)**2; q=[(np.where(y<f[:,i],a-1,a))*(y-f[:,i]) for i,a in enumerate(Q)]; z=[fz(y,f[:,i],np.minimum(f[:,2+i],-1e-5),a) for i,a in enumerate(Q)]; D[k]=(br,q[0],q[1],z[0],z[1],p)
    for k in out:
        d=D[k]; s=D['S']; L=max(60,3*h); R.append(dict(market=name,h=h,model=k,n=o.sum(),events=E.mean()*100,p=d[5].mean()*100,brier=d[0].mean()*1e4,brier_gain=(s[0]-d[0]).mean()/s[0].mean()*100,brier_err=cbse(s[0]-d[0],L=L)/s[0].mean()*100,link=np.corrcoef(d[5],E)[0,1] if d[5].std()>0 else 0,hit1=(y<out[k][o,0]).mean()*100,hit5=(y<out[k][o,1]).mean()*100,hit5_err=cbse((y<out[k][o,1])*100.,L=L),fz1=(s[3]-d[3]).mean(),fz1_err=cbse(s[3]-d[3],L=L),fz5=(s[4]-d[4]).mean(),fz5_err=cbse(s[4]-d[4],L=L)))
    return R,{k:D['S'][4]-D[k][4] for k in out},np.flatnonzero(o)
if __name__=='__main__':
    pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',400); M=world(); r,l,e,c=base(M); P=M.p[::24]; mk={'Bitcoin':pd.Series(P[1:]/P[:-1]-1,RD)}; g=M.g; g=g[g.index<='2025-06-30']; mk['gold']=(g/g.shift(1)-1).dropna()
    C=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'); 
    for k in C: mk[k]=(C[k].dropna()/C[k].dropna().shift(1)-1).dropna()
    # E1's account: swing of today's holdings
    wb=c[kb()][0].reshape(-1,4)[:,3]*.5; gk=[k for k in c if k[0]=='G'][0]; wg=c[gk][0]*.5; pg=c[gk][2]; rg=np.r_[0,pg[1:]/pg[:-1]-1]; rb=mk['Bitcoin'].values; n=len(rb); vb,vg,cv=ew(rb*rb,20),ew(rg*rg,20),ew(rb*rg,20); sa=np.sqrt(np.maximum(wb[:n]**2*vb+wg[:n]**2*vg+2*wb[:n]*wg[:n]*cv,0)+.0015**2)
    mk['E1 account']=pd.Series(r,RD); R=[]; DD={}
    for m,s in mk.items():
        for h in(1,5,20): fw,th,out,lc=fore(s.values.astype(float),h,sa if m=='E1 account' else None); a,d,ix=score(fw,th,out,h,m); R+=a; DD[m,h]=(d,s.index[ix])
    D=pd.DataFrame(R); D.round(4).to_csv('out/loss_scores.csv',index=False); print(D[D.market.isin(['Bitcoin','gold','E1 account'])].round(2).to_string())
    G=[]
    for h in(1,5,20):
        for k in 'UFVCH':
            z=pd.concat([pd.Series(DD[m,h][0][k],DD[m,h][1]) for m in C],axis=1).mean(axis=1); q=D[(D.h==h)&(D.model==k)&D.market.isin(C.columns)]; b=[DD[m,h][0][k] for m in C]; G.append(dict(h=h,model=k,coins_fz5=z.mean(),err=cbse(z.values,L=max(60,3*h)),coins_better=sum(x.mean()>0 for x in b),brier_gain=q.brier_gain.mean(),link=q.link.mean(),hit1=q.hit1.mean(),hit5=q.hit5.mean()))
    G=pd.DataFrame(G); G.round(4).to_csv('out/loss_coins.csv',index=False); print(G.round(3).to_string()); q=D[(D.model=='S')&D.market.isin(C.columns)].groupby('h')[['hit1','hit5','link']].mean(); print(q,time.time()-T0)
