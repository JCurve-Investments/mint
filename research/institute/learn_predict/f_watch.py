"""Track F: falls by true ratio, detectors in worlds where the premium changes, warning table"""
from lib import *; import pickle,time; T0=time.time(); IR=.03/365; Y=365
M=world(); r0,l,e,c=base(M); on=ON['2015-10-01']; x0=(r0-M.ir)[on]; SD=x0.std(); Z0=(x0-x0.mean())/SD
wx=pickle.load(open('/tmp/lpwork/worlds_x.pkl','rb')); ZW=np.concatenate([(v-v.mean())/v.std() for v in wx.values()])
def draw(Z,N,L,g,mean=60): return np.stack([Z[blockix(len(Z),L,g,mean)] for _ in range(N)])
def falls(R):
    """R sims x days total returns -> running fall and days since high"""
    W=np.cumsum(np.log1p(R),1); pk=np.maximum.accumulate(np.c_[np.zeros(len(W)),W],1)[:,1:]; F=1-np.exp(W-pk); i=np.arange(1,W.shape[1]+1); la=np.maximum.accumulate(np.where(F<=1e-12,i,0),1); return F,i-la,W
g=np.random.default_rng(47101); N=4000; pd.set_option('display.width',230,'display.max_columns',40,'display.max_rows',300)
src={'E1 days':draw(Z0,N,10*Y,g),'E1 days, blocks of 180':draw(Z0,N,10*Y,g,180),'made-up markets':draw(ZW,N,10*Y,g)}; rows=[]; warn=[]
print('days',len(x0),'swing',SD*Y**.5,'made-up days',len(ZW),'histories',len(wx),len(next(iter(wx.values()))))
for sn,Z in src.items():
    for S in(1.7,.85,.4,0.):
        R=SD*(Z+S/Y**.5)+IR; F,U,W=falls(R); mF=np.maximum.accumulate(F,1); mU=np.maximum.accumulate(U,1)
        for y in(1,3,5,10):
            q=mF[:,y*Y-1]*100; u=mU[:,y*Y-1]/30.4; yr=np.diff(np.c_[np.zeros(N),W[:,Y-1:y*Y:Y]],axis=1); rows.append(dict(source=sn,ratio=S,years=y,fall_mid=np.median(q),fall_1in10=np.quantile(q,.9),fall_1in20=np.quantile(q,.95),water_mid=np.median(u),water_1in10=np.quantile(u,.9),losing_end=100*(W[:,y*Y-1]<0).mean(),losing_years=(yr<0).sum(1).mean(),two_plus=100*((yr<0).sum(1)>=2).mean(),below_bills=100*(W[:,y*Y-1]<np.log1p(IR)*y*Y).mean()))
            for f in(8,10,12,15,18,20,25,30): warn.append(dict(source=sn,ratio=S,years=y,sign=f'fall {f}%',chance=100*(q>f).mean()))
            for w in(9,12,18,24,30,36): warn.append(dict(source=sn,ratio=S,years=y,sign=f'{w} months under water',chance=100*(u>w).mean()))
            if y<=1 or 1:
                t12=W[:,Y-1:y*Y:30]-np.c_[np.zeros(N),W[:,30-1:y*Y-Y:30]][:,:W[:,Y-1:y*Y:30].shape[1]] if y>1 else W[:,[Y-1]]
                for d in(0,-5,-10,-15): warn.append(dict(source=sn,ratio=S,years=y,sign=f'12 months under {d}%',chance=100*(t12.min(1)<np.log(1+d/100)).mean()))
T=pd.DataFrame(rows); T.round(2).to_csv('out/falls_by_ratio.csv',index=False); print(T[T.years<10].round(1).to_string()); WN=pd.DataFrame(warn); WN.round(2).to_csv('out/warning_chances.csv',index=False)
print(WN[WN.source=='E1 days'].pivot_table(index='sign',columns=['years','ratio'],values='chance',sort=False).round(0).astype(int).to_string()); print(WN[(WN.source=='made-up markets')&WN.years.isin([5,10])].pivot_table(index='sign',columns=['years','ratio'],values='chance',sort=False).round(0).astype(int).to_string())
# --- detectors, monthly
B=30; m=B/Y; T_=120; days=T_*B; a1=.85; K=m**.5
def path(kind,N,g,a=a1):
    S=np.full((N,days),a); t=g.integers(2*Y,5*Y,N); i=np.arange(days)[None]; u=(i-t[:,None])/Y
    if kind=='halves': S=np.where(u>=0,a/2,a)
    if kind=='dies': S=np.where(u>=0,0,a)
    if kind=='fades': S=a*(1-np.clip(u/3,0,1))
    if kind=='returns': S=np.where((u>=0)&(u<3),0,a)
    return S,t/B
def stats(z,F,x12,a=a1):
    """monthly statistics known at the end of each month: larger is worse"""
    n=len(z); mu=a*K; inc=mu*(mu/2-z); C=np.zeros((n,T_)); L=np.zeros((n,T_)); c=np.zeros(n); l=np.zeros(n)
    for t in range(T_): c=np.maximum(0,c+inc[:,t]); C[:,t]=c; l=l+inc[:,t]; l=np.where(l<-1.5,0,l); L[:,t]=l
    # change point: normal mean of each spell. first spell N(.85,.35), later spells N(.6,.6); a change every ten years on average
    p0,m0,p1,m1=1/(.35*K)**2,a*K,1/(.6*K)**2,.6*K; H=1/120; ES=np.zeros((n,T_)); w=np.ones((n,1)); pr=np.full((n,1),p0); me=np.full((n,1),m0); sm=me.copy(); sp=p0; SH=np.zeros((n,T_))
    for t in range(T_):
        y=z[:,[t]]; lk=np.exp(-.5*(y-me)**2/(1+1/pr))/np.sqrt(1+1/pr); w=w*lk; w/=w.sum(1,keepdims=True); me=(me*pr+y)/(pr+1); pr=pr+1; e=(w*me).sum(1); ES[:,t]=((1-H)*e+H*m1)/K
        w=np.c_[w*(1-H),np.full(n,H)]; me=np.c_[me,np.full(n,m1)]; pr=np.c_[pr,np.full(n,p1)]
        sm=(sm*sp+y)/(sp+1); sp+=1; SH[:,t]=sm[:,0]/K
    return dict(year=-x12,fall=F,cusum=C,slr=L,bocp=-ES),ES,SH
def play(Z,S):
    x=SD*(Z[:,:days]+S/Y**.5); Fd,_,W=falls(x+IR); Fm=Fd[:,B-1::B]; xm=x.reshape(len(x),T_,B).sum(2); z=xm/(SD*B**.5); x12=np.full(z.shape,np.nan); c=np.c_[np.zeros(len(z)),np.cumsum(xm,1)]; x12[:,11:]=c[:,12:]-c[:,:-12]; x12=np.where(np.isnan(x12),1.,x12); return x,z,*stats(z,Fm,x12)
def first(st,thr): h=st>thr; return np.where(h.any(1),h.argmax(1)+1,9999)
def pos(st,thr,back):
    o=np.ones(st.shape); on=np.ones(len(st),bool)
    for t in range(st.shape[1]-1):
        on=np.where(on,st[:,t]<=thr,st[:,t]<back); o[:,t+1]=on
    return o
def money(x,p):
    P=np.repeat(p,B,1); r=P*x; s=r.mean(1).mean()/r.std(1).mean()*Y**.5; F=falls(r+IR)[0].max(1); return r,s,np.median(F)*100,np.quantile(F,.9)*100
WTS=dict(stays=.5,halves=.15,dies=.1,fades=.15,returns=.1); res=[]
g=np.random.default_rng(47202); N2=3000
cal={}; Zc=draw(Z0,6000,days,g); x,z,st,ES,SH=play(Zc,np.full((1,days),a1)); 
for lev in(.10,.50):
    for k,s in st.items(): cal[k,lev]=(np.quantile(s.max(1),1-lev),np.median(s[:,24:]))
print('alarm levels',{k:tuple(np.round(v,3)) for k,v in cal.items()})
for sn,ZZ,al in(('E1 days',Z0,a1),('made-up markets',ZW,a1),('E1 days, true 1.7',Z0,1.7)):
    for kd in WTS:
        S,t=path(kd,N2,g,al); Z=draw(ZZ,N2,days,g); x,z,st,ES,SH=play(Z,S); on_r,on_s,on_f,on_f9=money(x,np.ones((N2,T_))); sizes={'shrink, change point':np.r_['1,2',np.ones((N2,1)),np.clip(ES/a1,0,1)[:,:-1]],'shrink, no change':np.c_[np.ones(N2),np.clip(SH/a1,0,1)[:,:-1]]}
        for lev in(.10,.50):
            for k,s in st.items():
                thr,med=cal[k,lev]; f=first(s,thr); early=f<=t; late=~early; d=f[late]-t[late]; d=np.where(f[late]>=9999,999,d); sizes[f'{k} {int(100*lev)}%']=pos(s,thr,(thr+med)/2); h=s>thr; n_al=(h[:,1:]&~h[:,:-1]).sum(1).mean()
                res.append(dict(source=sn,world=kd,rule=f'{k} {int(100*lev)}%',alarms_per10y=n_al,any=100*(f<9999).mean(),before_change=100*early.mean(),months_mid=np.median(d),found1y=100*(d<=12).mean(),found3y=100*(d<=36).mean()))
        for k,p in sizes.items():
            r,s,fm,f9=money(x,p); a=p.mean(); q=dict(size=a,ret=100*r.mean()*Y,on_ret=100*on_r.mean()*Y,ratio=s,on_ratio=on_s,eqswing=100*(s-on_s)*SD*Y**.5,vs_avgsize=100*(r.mean()-a*on_r.mean())*Y,fall=fm,on_fall=on_f,fall9=f9,on_fall9=on_f9)
            i=[j for j,w in enumerate(res) if w['source']==sn and w['world']==kd and w['rule']==k]
            if i: res[i[0]].update(q)
            else: 
                h=p[:,1:]<.5; f=np.where(h.any(1),h.argmax(1)+1,9999); d=np.where(f>=9999,999,f-t)[f>t]; res.append(dict(source=sn,world=kd,rule=k,before_change=100*(f<=t).mean(),any=100*(f<9999).mean(),months_mid=np.median(d),found1y=100*(d<=12).mean(),found3y=100*(d<=36).mean())|q)
        print(sn,kd,time.time()-T0,flush=True)
D=pd.DataFrame(res); D.round(3).to_csv('out/detectors.csv',index=False); print(D[D.source=='E1 days'].drop(columns='source').round(1).to_string())
for sn in D.source.unique():
    d=D[D.source==sn].copy(); d['w']=d.world.map(WTS); print(sn); print(d.groupby('rule',sort=False).apply(lambda q:pd.Series({k:(q[k]*q.w).sum() for k in('size','ret','on_ret','eqswing','vs_avgsize','fall','on_fall','fall9','on_fall9')}),include_groups=False).assign(months_dies=d[d.world=='dies'].set_index('rule').months_mid,months_fades=d[d.world=='fades'].set_index('rule').months_mid,alarms=d[d.world=='stays'].set_index('rule').alarms_per10y).round(2).to_string())
# real past
xm=x0[len(x0)%B:].reshape(-1,B).sum(1); T_=len(xm); z=(xm/(SD*B**.5))[None]; F=falls(r0[on][None])[0][:,len(x0)%B:][:,B-1::B]; c_=np.r_[0,np.cumsum(xm)]; x12=np.r_[np.ones(11),c_[12:]-c_[:-12]][None]; st,ES,SH=stats(z,F,x12); print('REAL PAST months',T_,{k:(round(float(s.max()),3),'alarm10',bool(s.max()>cal[k,.1][0]),'alarm50',bool(s.max()>cal[k,.5][0])) for k,s in st.items()},'believed ratio at end',ES[0,-1].round(2),'lowest',ES.min().round(2)); T_=120
# pooled evidence
g=np.random.default_rng(47303); rho=.12; NP=6000
def joint(z,zp,sp):
    Si=np.linalg.inv([[1,rho],[rho,1]]); d=np.array([a1*K,sp*K]); w=Si@d; mid=d@w/2; inc=mid-(z*w[0]+zp*w[1]); c=np.zeros(len(z)); C=np.zeros(z.shape)
    for t in range(z.shape[1]): c=np.maximum(0,c+inc[:,t]); C[:,t]=c
    return C
def monthly(kind): S,t=path(kind,NP,g); Z=draw(Z0,NP,days,g); return play(Z,S)[1],S[:,::B]/a1,t
zs,_,_=monthly('stays'); zd,sh,t=monthly('dies'); ea=g.standard_normal(zs.shape); eb=g.standard_normal(zs.shape); P=[]
def poolz(z,m_,e,Sp,live): return rho*(z-m_)+(1-rho**2)**.5*e+Sp*K*live
za=lambda Sp:poolz(zs,a1*K,ea,Sp,1.)
for Sp in(0.,.15,.3,.6,1.):
    C=joint(zs,za(Sp),Sp); th=np.quantile(C.max(1),.9); 
    for nm,live in(('shared fate',sh),('only Bitcoin and gold die',np.ones_like(sh))):
        c=joint(zd,poolz(zd,a1*K*sh,eb,Sp,live),Sp); f=first(c,th); d=np.where(f>=9999,999,f-t)[f>t]; P.append(dict(pool_ratio=Sp,case=nm,months_mid=np.median(d),found3y=100*(d<=36).mean()))
    f=first(joint(zs,poolz(zs,a1*K,ea,Sp,sh),Sp),th); P.append(dict(pool_ratio=Sp,case='only the pool dies: false alarm in ten years',found3y=100*(f<9999).mean()))
P=pd.DataFrame(P); P.round(2).to_csv('out/pool_detection.csv',index=False); print(P.round(1).to_string()); print(time.time()-T0)
