from a1lib import *
which=sys.argv[1]; R={}
for s,k,d,nm in load(which=='unread'):
    z=prep(s,k,d)
    if z: z['kind']=GR[k]; R[nm]=z
K=pd.Series({a:b['kind'] for a,b in R.items()}); print(K.value_counts().to_dict(),'market-years',round(sum(len(z['r'])/z['ppy'] for z in R.values())),flush=True)
# swings
for z in R.values():
    v=z['r']**2; z['E']=np.array([ew(v,h) for h in HL]); z['sw']=np.sqrt(z['E'][3]*z['ppy']); z['med']=pd.Series(z['sw']).where(np.arange(len(v))>60).expanding(200).median().values
# ---- learner: pooled by kind, yearly refit
if which=='unread':
  for kind in K.unique():
    M=[a for a in R if R[a]['kind']==kind]; 
    lr={a:pd.Series(.5*np.log((R[a]['E'][1]+1e-12)/(R[a]['E'][4]+1e-12)),R[a]['ix']) for a in M}
    storm=pd.concat(lr,axis=1).mean(axis=1)
    X={};yy={}
    for a in M:
        z=R[a]; L=np.log(z['E']+1e-10); rg=np.log(ew(np.where(np.isfinite(z['rg']),z['rg'],z['E'][1]),5)+1e-10); v=z['r']**2; n=len(v)
        f=(np.r_[np.cumsum(v)[5:],[np.nan]*5]-np.cumsum(v))/5
        X[a]=np.column_stack([np.ones(n),L.T,np.log(z['med']**2/z['ppy']+1e-10),rg,storm.reindex(z['ix']).values]); X[a][~np.isfinite(X[a]).all(1)]=np.nan; yy[a]=f
    yrs=sorted({y for a in M for y in R[a]['ix'].year.unique()}); nb=10; A=np.zeros((nb,nb)); B=np.zeros(nb); g=.5**(1/5.); co={}; S0=0.;S1=0.; bb={}
    for y in yrs:
        if A[0,0]>2000 and y-yrs[0]>=3:
            pr=np.zeros(nb); pr[4]=1; lam=.002*A[0,0]*np.eye(nb); lam[0,0]=0; b=np.linalg.solve(A+lam,B+lam@pr); co[y]=b
        # calibrate so that mean forecast = mean outcome, previous years
        NA=np.zeros((nb,nb)); NB=np.zeros(nb)
        for a in M:
            z=R[a]; q=(z['ix'].year==y)&(z['ix']<pd.Timestamp(y,12,20)); x=X[a][q]; f=yy[a][q]; o=np.isfinite(x).all(1)&np.isfinite(f)&(f>1e-9); 
            if o.sum()==0: continue
            # gamma-type: weighted log regression on log f, corrected below
            x=x[o]; lf=np.log(f[o]); base=x[:,4]; lf=np.clip(lf-base,-3,3)+base; NA+=x.T@x; NB+=x.T@lf
        A=g*A+NA; B=g*B+NB
        if y in co:
            m0=m1=0.
            for a in M:
                z=R[a]; q=(z['ix'].year==y)&(z['ix']<pd.Timestamp(y,12,20)); x=X[a][q]; f=yy[a][q]; o=np.isfinite(x).all(1)&np.isfinite(f); 
                if o.any(): m0+=(f[o]/np.exp(x[o]@co[y])).clip(0,50).sum(); m1+=o.sum()
            S0=g*S0+m0; S1=g*S1+m1
        bb[y]=S0/S1 if S1 else None
    for a in M:
        z=R[a]; v=np.copy(z['E'][3]); yr=z['ix'].year.values
        for y in np.unique(yr):
            if y in co and bb.get(y-1): 
                q=yr==y; h=np.exp(X[a][q]@co[y])*bb[y-1]; v[q]=np.where(np.isfinite(h),h,v[q])
        z['lv']=v; o=np.isfinite(yy[a])&(yy[a]>0)&(v!=z['E'][3])&(v>1e-9)&(z['E'][3]>1e-9); q=lambda u:np.mean((yy[a][o]/u[o]-np.log(yy[a][o]/u[o])-1).clip(0,50)); z['ql']=(q(z['E'][3]),q(v)) if o.sum()>250 else None
    print(kind,'markets with better forecast',round(np.mean([R[a]['ql'][1]<R[a]['ql'][0] for a in M if R[a]['ql']]),3),'mean loss twin/learner',np.round(np.mean([R[a]['ql'] for a in M if R[a]['ql']],0),3),flush=True)
def book(z,form,var,late=0):
    sw=np.sqrt(var*z['ppy']); size=np.minimum(.7*z['med']/np.maximum(sw,1e-4),1.5); u=trend(z['c'],z['ppy'],form); w=np.nan_to_num(u*size)*(~z['still']); h=hold(w,z['r'],.2,.15)
    pos=np.r_[np.zeros(1+late),h[:-1-late]]; return pos,pos*z['ex'],np.abs(np.diff(np.r_[0.,pos]))*z['cost']
rng=np.random.default_rng(5); SH=rng.random(100); NH=212; res=[]
for a,z in R.items():
    hh=half(z['ix']); sq=math.sqrt(z['ppy'])*10
    add=lambda x:np.bincount(hh,x,minlength=NH)
    o=dict(m=a,kind=z['kind'],days=add((np.arange(len(hh))>=200)/z['ppy']))
    for form in 'BG':
        pos,g0,c0=book(z,form,z['E'][3]); sd=(g0-c0)[200:].std()
        if sd<1e-7 or (pos>0).sum()<60: continue
        if which=='unread':
            for late in(0,1):
                p0,ga,ca=book(z,form,z['E'][3],late); p1,gb,cb=book(z,form,z['lv'],late)
                for dc in(1,2):
                    x0,x1=ga-dc*ca,gb-dc*cb; o[f'L{form}{late}{dc}']=add((x1/x1[200:].std()-x0/x0[200:].std())*sq/z['ppy'])
        # size by swing against random, no costs, multiplier
        u=trend(z['c'],z['ppy'],form)*(~z['still'])*np.isfinite(z['med']); u=np.r_[0.,u[:-1]]; size=np.r_[0.,np.nan_to_num(np.minimum(.7*z['med']/np.maximum(z['sw'],1e-4),1.5))[:-1]]
        i=np.flatnonzero((u>0)&(size>0)); n=len(i)
        if n<300: continue
        m=size[i]/size[i].mean(); b=u[i]*z['ex'][i]; y=b*m; lo=min(260,.35*n); hi=n-30
        full=np.zeros(len(u)); tot=len(u)-200; S=lambda x:x.sum()/tot/math.sqrt(max((x**2).sum()/tot-(x.sum()/tot)**2,1e-18))
        sdy=y.sum()/tot/S(y) if y.sum()!=0 else y.std(); tw=np.zeros(NH); dr=np.zeros(100)
        for j,q in enumerate(SH):
            e=b*np.roll(m,int(lo+q*(hi-lo))); sde=math.sqrt((e**2).sum()/tot-(e.sum()/tot)**2); t_=np.bincount(hh[i],e/sde,minlength=NH); tw+=t_/100; dr[j]=t_.sum()
        rl=np.bincount(hh[i],y/abs(sdy),minlength=NH); o[f'S{form}']=(rl-tw)*sq/z['ppy']; o[f'D{form}']=(rl.sum()-dr)*sq/z['ppy']
        cst=b; sdc=math.sqrt((cst**2).sum()/tot-(cst.sum()/tot)**2); o[f'C{form}']=(rl-np.bincount(hh[i],cst/sdc,minlength=NH))*sq/z['ppy']
    res.append(o)
pickle.dump(res,open(f'/tmp/devil3/{which}.pkl','wb')); print('saved',len(res))
