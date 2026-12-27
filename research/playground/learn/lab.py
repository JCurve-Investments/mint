"""Worlds A, B, C, rivals, best achievable and measures. python3 -B lab.py <stage>"""
import sys,os,json,time; sys.dont_write_bytecode=True; os.environ.setdefault('NUMBA_CACHE_DIR','/tmp/pg_learn')
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../../academy/learn']
import numpy as np
from numba import njit
import jl0,soft,aw
Y=365; YEARS=20; n=Y*YEARS; KINDS=aw.WORLDS; yr=np.arange(n)/Y
@njit(cache=True)
def irregular(U,V,Z,T,W,n,shock):
    """trades and pauses of log-uniform length; per-trade drift with a heavy right tail; Student-3 days; two-speed swing and bursts. returns move, weight, swing"""
    r=np.zeros(n); w=np.zeros(n); vol=np.zeros(n); i=0; k=0; h=0.; b=0.; on=False; d=0.; nxt=0; ww=0.
    for i in range(n):
        if i==nxt:
            on=not on; L=int((2 if on else 1)*(60. if on else 50.)**U[k]); nxt=i+max(1,L); u=V[k]
            d=(-.16 if u<.55 else .18*(1-u)**-.6-.05)/ (max(L,4)**.35) if on else 0.; k+=1; ww=0.
        h=.99*h+.045*Z[i]; b=b*.9+(.6 if W[i]<.004 else 0.); v=.024*np.exp(h+b)*shock[i]; vol[i]=v
        if on:
            t=min(.85,.4/(v*365**.5))
            if abs(t-ww)>.2 or ww==0: ww=t
            w[i]=ww
        r[i]=v*(d+T[i]/3**.5)
    return r,w,vol
@njit(cache=True)
def spells(U,S,n,share):
    c=np.zeros(n,np.bool_); s=U[0]<share; i=0; k=1
    while i<n:
        L=int(3*60.**U[k]*(share if s else 1-share)*2)+1; c[i:i+L]=s; s=not s; i+=L; k+=1
    return c
def baseC(rng,shock=None):
    m=n+1; t=np.clip(rng.standard_t(3,m),-14,14); r,w,vol=irregular(rng.random(m),rng.random(m),rng.standard_normal(m),t,rng.random(m),m,np.ones(m) if shock is None else shock)
    common=spells(rng.random(m),0,m,.35); c=np.zeros((m,5),bool); c[:,4]=True
    for k in range(4): own=spells(rng.random(m),0,m,.35); c[:,k]=np.where(rng.random()<.5,own|(common&spells(rng.random(m),0,m,.5)),own&~common|(common&spells(rng.random(m),0,m,.6)))
    u=.0008+.02*vol; g=w*r; dw=np.abs(np.diff(np.r_[0,w])); g=g-dw*u; j=np.arange(1,m); return [g[j],w[j],np.full(n,.03/365),u[j],c[j],c[j-1]]
def schedule(b,w,rng):
    if w=='two': return 0*yr+12,None
    if b!='C': return aw.sched(w,yr)*1.,aw.CHANGE.get(w)
    s=rng.uniform(12,30)
    if w=='none': return 0*yr,None
    if w=='strong': return 0*yr+s,None
    if w=='weak': return 0*yr+rng.uniform(3,8),None
    if w=='misleading': c=rng.uniform(1.5,5); return np.where(yr<c,s,-s/2),c
    c=rng.uniform(4,14); return (np.clip(s*(c+5-yr)/5,0,s) if w=='fading' else np.where(yr<c,s,-s)),c
def world(b,w,seed):
    rng=np.random.default_rng([seed,ALLK.index(w),dict(A=31,B=32,C=33)[b]]); pts,ch=schedule(b,w,rng); shock=None
    if w=='warned': shock=np.ones(n+1); i=int(ch*Y); shock[i:i+250]=1.8
    B=(lambda q:aw.base(q)) if b=='A' else (lambda q:aw.base2(q)) if b=='B' else (lambda q:baseC(q,shock)); r=B(rng); ci=int(rng.integers(0,4)); aw.plant(r,ci,pts,Y)
    if w=='two': aw.plant(r,(ci+1+seed%3)%4,pts,Y)
    o=B(np.random.default_rng([seed,98,dict(A=31,B=32,C=33)[b]]))[4]; return r,[*r[:4],o,np.r_[o[:1],o[:-1]]],ci,pts,ch
# ---- best achievable
def hyps(b):
    L=[('none',0*yr,1.,None)]; add=lambda k,z:L.extend((k,p,1/len(z),c) for p,c in z)
    if b!='C':
        for k in KINDS[1:]: add(k,[(aw.sched(k,yr)*1.,aw.CHANGE.get(k))])
        return L
    S=(15,21,27); add('strong',[(0*yr+s,None) for s in S]); add('weak',[(0*yr+s,None) for s in (3.8,5.5,7.2)]); D=np.arange(4.5,14,1.)
    add('misleading',[(np.where(yr<c,s,-s/2),c) for s in S for c in (1.9,2.6,3.3,4,4.6)]); add('fading',[(np.clip(s*(c+5-yr)/5,0,s),c) for s in S for c in D]); add('reversing',[(np.where(yr<c,s,-s),c) for s in S for c in D]); return L
HY={}
def bayes(b,r,ch=None):
    """posterior mean worth of each situation, day by day, from the same daily evidence; knows kinds, chances, dates (C: their spread). ch: date shown by the warning"""
    if b not in HY: L=hyps(b); HY[b]=(L,np.array([q[1] for q in L[1:]])[:,::5]/100,np.log([1/6/1]+[q[2]/6/4 for q in L[1:]]))
    L,P,lp=HY[b]; g,w,f,u,c,_=r; ge=g-w*f; A=max(ge.sum(),0)/(ge**2).sum(); z=-.5*ge*(1-A*ge); on=w>0; s2=z[on].var(); m=n//5; bl=lambda x:x.reshape(m,5).sum(1); LL=[]; 
    for k in range(4):
        inn=w*c[:,k]; a=1/Y/inn.mean(); back=inn.sum()/(w-inn).sum(); a=np.where(c[:,k],a,-a*back)*w; LL.append(P*bl(a*z)/s2-.5*P**2*bl(a*a)/s2)
    X=np.concatenate([np.zeros((1,m)),*LL]).cumsum(1); lpp=np.r_[lp[0],np.tile(lp[1:],4)][:,None]; X=X+lpp
    if ch is not None:
        i=int(ch*Y/5)+1; ok=np.r_[False,np.tile([q[0]=='reversing' and abs(q[3]-ch)<=.51 for q in L[1:]],4)]; X[~ok,i:]=-1e9
    X-=X.max(0); W=np.exp(X); W/=W.sum(0); E=np.zeros((m,4)); nh=len(P)
    for k in range(4): E[1:,k]=(W[1+k*nh:1+(k+1)*nh]*P)[:,:].sum(0)[:-1]                                  # decisions of a block know the block before
    if ch is not None: j=int(ch*Y/5)+1; E[j]=E[j+1]
    e2=np.array([(z*c[:,k])@(z*c[:,k])/YEARS for k in range(4)]); F=np.clip(E/(A*e2+1e-9),-.3,1); F=np.round(F/.125)*.125; F=np.repeat(F,5,0); F=np.r_[np.zeros((1,4)),F[:-1]]; mm=np.clip(1-.5*(F*c[:,:4]).sum(1),.5,1.15); return F,mm
def below(F,a,v=.249):
    """years from day a to the start of the first 120 days in a row with less than a quarter of the lesson"""
    lo=(F[a:]<v).astype(int); c=np.convolve(lo,np.ones(120,int),'valid'); i=np.flatnonzero(c==120); return i[0]/Y if len(i) else 99.
NOSK=True; ALLK='none strong weak misleading fading reversing warned two'.split()
def one(b,w,seed,opts,opt=True):
    r,rr,ci,pts,ch=world(b,w,seed); g,wt,f,u,c,_=r; ge=g-wt*f; sd=ge.std(); a0=0 if ch is None else int(ch*Y)
    def eq(x,a=0,z=n): q=(ge+x)[a:z]; p=ge[a:z]; return 100*Y*(q.mean()/q.std()-p.mean()/p.std())*p.std()
    t=np.cumsum((wt>0)&(np.r_[0,wt[:-1]]==0)); tr=np.bincount(t,g); top=np.argsort(-tr)[:max(3,round(.1*len(tr)))]; right=2*ci; out=[]
    def rec(x,F,ev,name,ns=np.nan):
        cf=[e for e in ev if e[2]==3]; ok=lambda e:(int(e[1])==right and pts[int(e[0])]>0) or (int(e[1])==right+1 and pts[int(e[0])]<0)
        d=dict(b=b,w=w,seed=seed,rule=name,money=eq(x),noskill=ns,on5=bool(F[5*Y-1]>=.249),on10=bool(F[10*Y-1]>=.249),wrong=any(not ok(e) for e in cf),proved=next((e[0]/Y for e in cf if int(e[1])==right and ok(e)),99.),kept=1+np.bincount(t,x)[top].sum()/tr[top].sum(),after=np.nan,noticed=np.nan)
        if ch is not None: d['after']=eq(x,a0); d['noticed']=below(F,a0) if F[a0]>=.249 else np.nan
        return d
    for nm,o in opts.items():
        R=soft if o is not None else jl0; o=o or {}; res=R.run(r,Y,**o); x,ev=res[0],res[3]; F=res[2][:,ci] if R is soft else np.where(res[2]==right,(1-res[5])/.5,0.)
        out.append(rec(x,F,ev,nm,eq(R.run(rr,Y,**o)[0]) if NOSK else np.nan))
    if opt:
        F,m=bayes(b,r); out.append(rec(aw.follow(m,g,wt,f,u),F[:,ci],[],'best achievable'))
        if w=='warned': F,m=bayes(b,r,ch); out.append(rec(aw.follow(m,g,wt,f,u),F[:,ci],[],'best, reads warning'))
    out.append(rec(aw.follow(np.where(c[:,ci]&(pts>0),.5,np.where(c[:,ci]&(pts<0),1.15,1.)),g,wt,f,u),1.*(pts>0),[],'knows the truth')); return out
import pandas as pd; pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',500)
def bank(b,seeds,opts,extra_none=0,opt=True,kinds=None):
    R=[]
    for w in kinds or (KINDS+(['warned'] if b=='C' else [])):
        for s in range(seeds.start,seeds.stop+(extra_none if w=='none' else 0)): R+=one(b,w,s,opts,opt)
    return pd.DataFrame(R)
md=lambda z:round(12*np.nanmedian(z),0) if np.isfinite(z).any() and np.nanmedian(z)<90 else np.nan
def table(D):
    o=[]
    for (b,rule),d in D.groupby(['b','rule'],sort=False):
        q=dict(b=b,rule=rule); M=d.groupby('w').money.mean(); q['ALL']=M.drop('two',errors='ignore').mean()
        for w in M.index[np.argsort([ALLK.index(i) for i in M.index])]: q[w[:6]]=M[w]
        k=lambda w,f:d[d.w==w][f]
        q|=dict(weak5=k('weak','on5').mean(),weak10=k('weak','on10').mean(),none10=k('none','on10').mean(),str5=k('strong','on5').mean(),str10=k('strong','on10').mean(),notR=md(k('reversing','noticed')),notM=md(k('misleading','noticed')),notF=md(k('fading','noticed')),notW=md(k('warned','noticed')) if b=='C' else np.nan,aftR=k('reversing','after').mean(),falseP=100*k('none','wrong').mean(),wrongany=100*d[d.w!='none'].wrong.mean(),prS=100*(k('strong','proved')<90).mean(),prSm=md(k('strong','proved')),prW=100*(k('weak','proved')<90).mean(),kept=d.groupby('w').kept.mean().min(),low=(d.kept<.9).mean(),nosk=d.noskill.mean()); o.append(q)
    return pd.DataFrame(o)
def ready():
    f='/tmp/pg_learn/neutral.json'
    if os.path.exists(f): aw.BETA[:],aw.MUC[:]=[np.array(v) for v in json.load(open(f))]
    else: aw.neutralise(); json.dump([aw.BETA.tolist(),aw.MUC.tolist()],open(f,'w'))
if __name__=='__main__':
    ready(); st=sys.argv[1]
    if st=='check':
        import hashlib; import importlib.util as iu
        r=world('A','strong',1)[0]; import jl; a=jl.run(r); b=jl0.run(r); print('copy equal',np.array_equal(a[1],b[1]),np.array_equal(a[0],b[0]))
        for bb in 'ABC':
            q=[]; 
            for s in range(60): r=world(bb,'none',s)[0]; ge=r[0]-r[1]*r[2]; t=((r[1]>0)&(np.r_[0,r[1][:-1]]==0)).sum()/YEARS; x=ge[r[1]>0]; q.append([100*ge.mean()*Y,ge.mean()/ge.std()*Y**.5,t,(r[1]>0).mean(),((x-x.mean())**4).mean()/x.var()**2,x.min(),x.max(),*[r[4][r[1]>0,k].mean() for k in range(4)]])
            print(bb,'pts sharpe trades held kurt min max shares',np.round(np.mean(q,0),3)); 
        t=time.time()
        for bb in 'ABC': t=time.time(); D=bank(bb,range(3),dict(old=None,S=dict()),kinds=['weak','reversing']); print(bb,(time.time()-t)/6)
    if st.startswith('train'): NOSK=False
    if st=='train1':
        O={'unchanged':None}
        for sp in (.01,.02,.04): O[f'S {sp}']=dict(spread=sp)
        for sp in (.01,.02,.04):
            for y in (10,20,40): O[f'S{sp} C{y}']=dict(spread=sp,years=y)
        for sp in (.01,.02): O[f'S{sp} O']=dict(spread=sp,coord=1); O[f'S{sp} C20 O']=dict(spread=sp,years=20,coord=1)
        D=pd.concat([bank(b,range(13100,13180),O,opt=True) for b in 'ABC']); D.to_pickle('/tmp/pg_learn/train1.pkl'); T=table(D); print(T.round(2).to_string()); T.round(3).to_csv(H+'/out/train1.csv',index=False)
    if st=='train2':
        O={'unchanged':None}
        for N in (0,.5,.8):
            for sp in (.02,.04): O[f'S{sp} C20 N{N}']=dict(spread=sp,years=20,nothing=N)
        for N in (0,.8): O[f'S.02 C20 N{N} O']=dict(spread=.02,years=20,nothing=N,coord=1)
        D=pd.concat([bank(b,range(13100,13220),O,opt=False,extra_none=80,kinds=KINDS+['two']+(['warned'] if b=='C' else [])) for b in 'ABC']); D.to_pickle('/tmp/pg_learn/train2.pkl'); T=table(D); print(T.round(2).to_string()); T.round(3).to_csv(H+'/out/train2.csv',index=False)
    P1=dict(spread=.02,years=20,nothing=.8,alpha=.01); P2=P1|dict(coord=1)
    def verdict(D,forms):
        o=[]
        for b in 'ABC':
            for fm in forms:
                d=D[D.b==b]; a=d[d.rule==fm].set_index(['w','seed']); u=d[d.rule=='unchanged'].set_index(['w','seed']); ks=[k for k in ALLK[:7] if k in a.index.levels[0]]; a,u=a.sort_index(),u.sort_index(); dm=(a.money-u.money); q={k:(dm[k].mean(),dm[k].sem()) for k in ks+(['two'] if 'two' in a.index.levels[0] else [])}
                g=lambda z,w:z.on10[w].astype(float); gw=g(a,'weak')-g(u,'weak'); gn=g(a,'none')-g(u,'none'); gap=gw.mean()-gn.mean(); ge_=(gw.var()/len(gw)+gn.var()/len(gn))**.5
                nt=[md(z.noticed['reversing']) for z in (u,a)]; al=np.mean([q[k][0] for k in ks]); ae=sum(q[k][1]**2 for k in ks)**.5/len(ks); fp=[100*z.wrong['none'].mean() for z in (u,a)]; harm=a.money['none']; kp=a.kept.groupby('w').mean().min()
                r=dict(b=b,form=fm,gap=gap,gap_err=ge_,notice_old=nt[0],notice_new=nt[1],all=al,all_err=ae,worst=min(q[k][0] for k in ks),**{k:f'{v[0]:+.2f} ({v[1]:.2f})' for k,v in q.items()},false_old=fp[0],false_new=fp[1],harm=harm.mean(),harm_err=harm.sem(),kept=kp)
                r['m1']=gap>3*ge_ or nt[1]<=.75*nt[0]; r['m2']=al>=0 and r['worst']>=-.25; r['m3']=fp[1]<=5 and fp[1]<=fp[0]+1; r['m4']=r['harm']>=-.15; r['m5']=kp>=.9; o.append(r)
        return pd.DataFrame(o)
    def stage(name,O,seeds,extra):
        D=pd.concat([bank(b,seeds,O,opt=True,extra_none=extra,kinds=KINDS+(['warned'] if b=='C' else [])+['two']) for b in 'ABC']); D.to_pickle(f'/tmp/pg_learn/{name}.pkl'); T=table(D); print(T.round(2).to_string()); T.round(3).to_csv(H+f'/out/{name}.csv',index=False); V=verdict(D,[k for k in O if O[k] is not None]); print(V.round(2).T.to_string()); V.round(3).to_csv(H+f'/out/{name}_marks.csv',index=False)
    if st=='dev': stage('dev',{'unchanged':None,'P1':P1,'P2':P2},range(13500,13620),130)
    if st=='eval': Z=json.load(open(H+'/FROZEN.json')); import hashlib; assert hashlib.sha256(open(H+'/soft.py','rb').read()).hexdigest()==Z['soft_sha256']; stage('eval',{'unchanged':None,'P1':Z['P1'],'P2':Z['P2'],'P1 no detector':Z['P1']|dict(years=0)},range(14100,14350),250)
    if st=='train3':
        X=dict(spread=.04,years=20,nothing=.8); O={'unchanged':None,'X':X,'X O':X|dict(coord=1),'X warning':X|dict(cue=20),'X day weight':X|dict(vw=1),'X.02':X|dict(spread=.02),'X.02 O':X|dict(spread=.02,coord=1)}
        D=pd.concat([bank(b,range(13100,13220),O,opt=False,extra_none=80,kinds=KINDS+['two']+(['warned'] if b=='C' else [])) for b in 'ABC']); D.to_pickle('/tmp/pg_learn/train3.pkl'); T=table(D); print(T.round(2).to_string()); T.round(3).to_csv(H+'/out/train3.csv',index=False)
