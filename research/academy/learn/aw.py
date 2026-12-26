"""Worlds with a planted lesson, run through the learner and its rivals. python3 -B aw.py <stage>; see bottom."""
import sys,json; sys.dont_write_bytecode=True
import numpy as np
from numba import njit
import jl,core as C,learner as L
OUT=__file__.rsplit('/',1)[0]+'/out/'
A=jl.reals(); RA={k:jl.arr(A[k]) for k in A}; PPY=dict(btc=365,gold=252); PIECE=60; COND=4; YEARS=20
WORLDS='none strong weak misleading fading reversing'.split()
def sched(w,y): return dict(none=0*y,strong=0*y+20,weak=0*y+5,misleading=np.where(y<3,20.,-10.),fading=np.clip(20*(10-y)/5,0,20),reversing=np.where(y<10,20.,-20.))[w]
CHANGE=dict(misleading=3,fading=5,reversing=10)
def base(rng,asset='btc',n=7300):
    g,w,f,u,c,_=RA[asset]; k=n//PIECE+1; pick=lambda:(rng.integers(1,len(g)-PIECE,k)[:,None]+np.arange(PIECE)).ravel()[:n]; a,b=pick(),pick(); cc=c[b]; return [g[a].copy(),w[a],f[a],u[a],cc,np.r_[cc[:1],cc[:-1]]]
# ---- second world: switching prices, MINT's rule on them
@njit(cache=True)
def med(x,look):
    """median of the last `look` rows, known values only (as core.median_before), with a sorted window"""
    n=len(x); o=np.full(n,np.nan); q=np.empty(look+1); k=0
    for i in range(n):
        if i>=look and np.isfinite(x[i-look]):
            a=np.searchsorted(q[:k],x[i-look]); q[a:k-1]=q[a+1:k].copy(); k-=1
        if np.isfinite(x[i]): a=np.searchsorted(q[:k],x[i]); q[a+1:k+1]=q[a:k].copy(); q[a]=x[i]; k+=1
        if k>=100: o[i]=q[k//2] if k%2 else .5*(q[k//2-1]+q[k//2])
    return o
_m0=C.median_before; _z=np.r_[np.random.default_rng(1).standard_normal(1500)]; _z[[3,70,600]]=np.nan; assert np.allclose(med(_z,500),_m0(_z,500),equal_nan=True)
C.median_before=med
@njit(cache=True)
def bookf(p,on,v,start):
    n=len(p); H=np.zeros(n); c=np.zeros(n); w=0.; e=k=1.
    for i in range(start,n):
        if i>start: e*=1+H[i-1]*(p[i]/p[i-1]-1); k=max(k,e)
        z=min((.4/(v[i]*365**.5) if v[i]*365**.5>.4 else 1.)*(.5 if e<.85*k else 1.),.85) if on[i] else 0.
        nw=z if abs(z-w)>.2 or (z==0 and w>0) else w; c[i]=abs(nw-w)*(.0008+.02*v[i]); H[i]=w=nw
    return H,c
@njit(cache=True)
def swi(U,Z,E,B):
    """three moods: rising, idle, falling; swing with a slow part and short bursts"""
    n=len(U); r=np.empty(n); s=1; h=0.; b=0.; dr=(.0036,0.,-.0040); vv=(.027,.021,.036); stay=(1/110,1/70,1/80)
    for i in range(n):
        if U[i]<stay[s]: s=(0 if B[i]<.5 else 2) if s==1 else (1 if B[i]<.7 else 2-s)
        h=.985*h+.05*E[i]; b=b*.8+(.9 if .3<U[i]<.306 else 0.); r[i]=dr[s]+vv[s]*np.exp(h+b-.05)*Z[i]
    return r
BETA=np.zeros(COND); MUC=np.zeros(COND)
def base2(rng,asset='btc',n=7300,adj=True):
    m=n+700; r=swi(rng.random(m),np.clip(rng.standard_t(4,m)/2**.5,-7,7),rng.standard_normal(m),rng.random(m)); p=1000*np.exp(np.cumsum(r-np.log(1.)-np.mean(r)+np.mean(r))); days=[None]*m
    if p.max()>1e200 or p.min()<1e-200: raise ValueError
    on,_=C.trend('btc',days,p); v=C.volatility(p); H,c=bookf(p,on,v,560); q=C.conditions('btc',days,p); Q=np.array([q[k] for k in L.CONDS]).T; j=np.arange(700,m)
    w=H[j-1]; g=w*(p[j]/p[j-1]-1)-c[j-1]; cc=Q[j-2]
    if adj: g=g+w*((cc[:,:COND]-MUC)@BETA)
    return [g,w,np.full(n,.03/365),.0008+.02*v[j-1],cc,Q[j-3]]
def neutralise():
    global BETA,MUC
    rs=[base2(np.random.default_rng([k,7777]),adj=False) for k in range(150)]; g,w,f,_,c,_=[np.concatenate(z) for z in zip(*rs)]; c=c[:,:COND].astype(float); MUC[:]=np.average(c,axis=0,weights=w)
    b=np.zeros(COND); g0=g-w*f; before=None
    for _ in range(4):
        gg=g0+w*((c-MUC)@b); Al=gg.sum()/(gg**2).sum(); ev=np.array([(gg*(1-Al*gg)*c[:,k]).sum() for k in range(COND)]); before=ev if before is None else before
        J=np.array([[(w*(c[:,l]-MUC[l])*(1-2*Al*gg)*c[:,k]).sum() for l in range(COND)] for k in range(COND)]); b=b-np.linalg.solve(J,ev)
    BETA[:]=b; gg=g0+w*((c-MUC)@b); y=len(g)/365; sh=lambda x:x.mean()/x.std()*365**.5
    return dict(natural_worth_of_half_size={L.CONDS[k]:round(-50*before[k]/y,2) for k in range(COND)},book_sharpe=round(sh(gg),2),book_sharpe_before=round(sh(g0),2),points=round(100*gg.mean()*365,1),beta=b.round(6).tolist(),share_of_days={L.CONDS[k]:round(float(c[w>0,k].mean()),2) for k in range(COND)})
# ---- plant, rivals, measures
def plant(r,ci,pts,ppy):
    g,w,_,_,c,_=r; inn=w*c[:,ci]; per=1/100/ppy/(-.5)/(inn.mean()); back=inn.sum()/(w-inn).sum(); g+=w*np.where(c[:,ci],per,-per*back)*pts
@njit(cache=True)
def follow(m,g,w,f,u):
    x=np.zeros(len(g)); m0=1.; w0=0.
    for j in range(len(g)):
        x[j]=((m[j]-1)*(g[j]-w[j]*f[j]) if w[j]!=0 else (m0-1)*g[j]) if (w[j]==0 or w0==0) else (m[j]-1)*(g[j]-w[j]*f[j])-abs(m[j]-m0)*w[j]*u[j]
        m0=m[j]; w0=w[j]
    return x
def one(w,seed,gen=1,asset='btc',mult=1,opts=({},),years=YEARS):
    rng=np.random.default_rng([seed,WORLDS.index(w),gen]); ppy=PPY[asset]; Y=ppy*mult; n=years*Y; B=base if gen==1 else base2
    r=B(rng,asset,n) if gen==1 or mult==1 else [np.concatenate(z) for z in zip(*[base2(rng,asset,years*ppy) for _ in range(mult)])]
    if gen==2 and mult>1: k=(np.arange(n).reshape(mult,-1,ppy).transpose(1,0,2)).ravel(); r=[z[k] for z in r]
    ci=int(rng.integers(0,COND)); yr=np.arange(n)/Y; pts=sched(w,yr); right=jl.MENU.index((L.CONDS[ci],'less')); plant(r,ci,pts,ppy); g,wt,f,u,c,pc=r; ge=g-wt*f
    other=B(np.random.default_rng([seed,99,gen]),asset,n)[4] if mult==1 else np.roll(c,n//2+37,0); rr=[g,wt,f,u,other,np.r_[other[:1],other[:-1]]]
    eq=lambda x,a=0,b=years:100*ppy*((ge+x)[a*Y:b*Y].mean()/(ge+x)[a*Y:b*Y].std()-ge[a*Y:b*Y].mean()/ge[a*Y:b*Y].std())*ge[a*Y:b*Y].std()
    t=np.cumsum((wt>0)&(np.r_[0,wt[:-1]]==0)); tr=np.bincount(t,g); top=np.argsort(-tr)[:max(3,round(.1*len(tr)))]; kept=lambda x:1+np.bincount(t,x)[top].sum()/tr[top].sum()
    simple=follow(np.where(c[:,3],.5,1.),g,wt,f,u); truth=follow(np.where(c[:,ci]&(pts>0),.5,1.),g,wt,f,u); ch=CHANGE.get(w)
    com=dict(world=w,ci=ci,frozen=100*ppy*ge.mean(),simple=eq(simple),truth=eq(truth),trades_a_year=t[-1]/years/mult); out=[]
    for o in opts:
        x,sz,act,ev,P=jl.run(r,ppy,**o); z=jl.run(rr,ppy,**o)[0]; fst=lambda typ,a=0:next((e[0]/Y for e in ev if int(e[2])==typ and int(e[1])==right and e[0]/Y>=a),np.nan)
        cf=ev[ev[:,2]==3]; ok=lambda e:(int(e[1])==right and pts[int(e[0])]>0) or (int(e[1])==right+1 and pts[int(e[0])]<0)
        d=dict(com,learner=eq(x),noskill=eq(z),on5=bool(act[5*Y]==right),on10=bool(act[10*Y-1]==right),begin=fst(0),proof=fst(3),conf=len(cf),conf_wrong=sum(not ok(e) for e in cf),conf_right=sum(ok(e) for e in cf),trials=int((ev[:,2]==0).sum())/mult,altered=float((sz[wt>0]!=1).mean()),kept=kept(x),fall=0.)
        if ch:
            on=act[ch*Y-1]==right; und=next((e[0]/Y-ch for e in ev if int(e[1])==right and 1<=e[2]<3 and e[0]>=ch*Y),np.nan); d|=dict(on_at_change=bool(on),undone=und if on else np.nan,after=eq(x,ch,years),before=eq(x,0,ch))
        out.append(d)
    return out
def many(ws,seeds,**k): 
    R=[]; 
    for w in ws:
        for s in seeds: R.append(one(w,s,**k))
    return R                                    # list of [per option]
def summ(R,i):
    T={}
    for w in WORLDS:
        v=[r[i] for r in R if r[i]['world']==w]
        if not v: continue
        m=lambda k:float(np.nanmean([a[k] for a in v])); e=lambda k:float(np.nanstd([a[k] for a in v])/len(v)**.5); md=lambda k:(lambda z:None if np.isnan(z).mean()>.5 else round(float(np.median(np.where(np.isnan(z),99,z)))*12))(np.array([a[k] for a in v],float))
        T[w]=dict(n=len(v),frozen=m('frozen'),trades=m('trades_a_year'),learner=m('learner'),err=e('learner'),simple=m('simple'),simple_err=e('simple'),noskill=m('noskill'),noskill_err=e('noskill'),truth=m('truth'),on5=m('on5'),on10=m('on10'),begin_months=md('begin'),proof_months=md('proof'),ever_proved_right=float(np.mean([a['conf_right']>0 for a in v])),any_wrong=float(np.mean([a['conf_wrong']>0 for a in v])),wrong_share=(lambda a,b:a/b if b else None)(sum(a['conf_wrong'] for a in v),sum(a['conf'] for a in v)),trials=m('trials'),altered=m('altered'),kept=m('kept'),kept_low=float(np.mean([a['kept']<.9 for a in v])))
        if w in CHANGE:
            z=np.array([a['undone'] for a in v]); on=np.array([a['on_at_change'] for a in v]); zz=np.where(np.isnan(z),99,z)[on]
            T[w]|=dict(on_at_change=float(on.mean()),undo_months=round(float(np.median(zz))*12) if on.any() and np.median(zz)<90 else None,undone4=float((zz<=4).mean()) if on.any() else None,after=m('after'),after_err=e('after'),before=m('before'))
    return {k:{a:(round(b,3) if isinstance(b,float) else b) for a,b in v.items()} for k,v in T.items()}
def show(T,ks='n frozen trades learner err simple noskill truth on5 on10 begin_months proof_months ever_proved_right any_wrong trials altered kept on_at_change undo_months undone4 after after_err'.split()):
    import pandas as pd; pd.set_option('display.width',260,'display.max_columns',40); print(pd.DataFrame(T).T.reindex(columns=ks).to_string())
def dump(n,o): json.dump(o,open(OUT+n+'.json','w'),indent=1,default=float)
if __name__=='__main__' and sys.argv[1]=='train':
    o={}
    for nm,k,n in (('btc x1',{},200),('btc x10',dict(mult=10),60),('gold x1',dict(asset='gold'),200)): o[nm]=summ(many(WORLDS,range(7100,7100+n),**k),0); print(nm); show(o[nm],); sys.stdout.flush()
    dump('train_before',o)

def reasons(w,seeds,mult=1,asset='btc'):
    """why the right lesson was thrown out while it was still true"""
    c={}; sp=[]
    for s in seeds:
        rng=np.random.default_rng([s,WORLDS.index(w),1]); Y=PPY[asset]*mult; n=YEARS*Y; r=base(rng,asset,n); ci=int(rng.integers(0,COND)); pts=sched(w,np.arange(n)/Y); right=jl.MENU.index((L.CONDS[ci],'less')); plant(r,ci,pts,PPY[asset]); ev=jl.run(r,PPY[asset])[3]; b=None
        for e in ev:
            if int(e[1])!=right: continue
            k=round(float(e[2]),1)
            if k==0: b=e[0]
            elif k in(1.2,1.3,1.4,1.5,2.) and pts[int(e[0])]>0: c[k]=c.get(k,0)+1; sp.append(e[0]-b)
    nm={1.2:'trial days alone under 20%',1.3:'cost 2%',1.4:'all days under 50%',1.5:'three looks without proof',2.:'set aside, dying alarm'}; t=sum(c.values()); return {nm[k]:round(v/t,2) for k,v in sorted(c.items())}|dict(times_per_world=round(t/len(seeds)/mult,2),median_sessions_in_force=float(np.median(sp)))
if __name__=='__main__' and sys.argv[1]=='why':
    o={f'{w} x{m} {a}':reasons(w,range(7100,7160),m,a) for w,m,a in (('weak',1,'btc'),('weak',10,'btc'),('strong',1,'btc'),('strong',1,'gold'),('weak',1,'gold'))}; [print(k,v) for k,v in o.items()]; dump('train_why',o)
if __name__=='__main__' and sys.argv[1] in('try','try2'):
    if sys.argv[1]=='try2':
        G={'now':{}}
        for h in (0,2,3,4,6):
            for e,l in ((0,.02),(1,.02),(1,.05),(1,.10),(0,.10),(0,9)): G[f"memory {h or 'all'} loss {'equal' if e else 'plain'} {l}"]=dict(half=h,eqloss=e,loss=l)
    else: G=dict(now={},joint=dict(joint=1),look750=dict(look=750),stop05=dict(stop=.05),half2=dict(half=2),half4=dict(half=4),half8=dict(half=8),clip4=dict(clip=4),start90=dict(start=.9),dead65=dict(dead=.65),joint_half4=dict(joint=1,half=4),look750_half4=dict(look=750,half=4))
    nm=list(G); o={}
    R=many(WORLDS,range(7100,7100+150),opts=list(G.values()))
    import pandas as pd; rows=[]
    for i,k in enumerate(nm):
        T=o[k]=summ(R,i); rows.append(dict(setting=k,money=np.mean([T[w]['learner'] for w in WORLDS]),**{w:T[w]['learner'] for w in WORLDS},on10_strong=T['strong']['on10'],on10_weak=T['weak']['on10'],proved_strong=T['strong']['ever_proved_right'],proved_weak=T['weak']['ever_proved_right'],false_none=T['none']['any_wrong'],undo_rev=T['reversing']['undo_months'],undo4_rev=T['reversing']['undone4'],undo_mis=T['misleading']['undo_months'],undo_fad=T['fading']['undo_months'],after_rev=T['reversing']['after'],after_fad=T['fading']['after'],kept_low=max(T[w]['kept_low'] for w in WORLDS)))
    D=pd.DataFrame(rows).set_index('setting'); pd.set_option('display.width',260,'display.max_columns',40); print(D.round(2).to_string()); D.round(3).to_csv(OUT+f'train_{sys.argv[1]}.csv')
def pair(R,i,b=0):
    """correction i less version b, same worlds: money and error, right lesson in force"""
    T={}
    for w in WORLDS+['all']:
        v=[(r[i],r[b]) for r in R if w in(r[0]['world'],'all')]; d=np.array([a['learner']-c['learner'] for a,c in v]); T[w]=[round(d.mean(),3),round(d.std()/len(d)**.5,3)]
    v=[(r[i]['on10']*1.-r[b]['on10']) for r in R if r[0]['world'] in('strong','weak')]; T['on10 strong+weak']=[round(np.mean(v),3),round(np.std(v)/len(v)**.5,3)]
    return T
F=dict(eqloss=1,loss=.05)
def stage(name,opts,plan):
    o={}; keep=json.load(open(OUT+name+'.json')) if name=='evaluation_big' and 0 else {}
    for nm,n,k,mu in plan:
        op=[{a:(b*mu if a=='half' else b) for a,b in q.items()} for q in opts.values()]; R=many(WORLDS,range(SEED,SEED+n),opts=op,mult=mu,**k); o[nm]={c:summ(R,i) for i,c in enumerate(opts)}; o[nm]['less unchanged']={c:pair(R,i) for i,c in enumerate(opts) if i}
        for c in opts: print('\n==',nm,'|',c); show(o[nm][c])
        print(json.dumps(o[nm]['less unchanged'])); sys.stdout.flush(); keep[nm]=o[nm]; dump(name,keep)
if __name__=='__main__' and sys.argv[1]=='dev':
    SEED=8100; stage('development',{'unchanged':{},'M3':dict(half=3),'F':F,'M3+F':dict(half=3)|F,'M2.5+F':dict(half=2.5)|F},[('btc x1',250,{},1)])

if __name__=='__main__' and sys.argv[1]=='eval':
    SEED=9100; part=sys.argv[2]; O={'unchanged':{},'corrected (M2.5+F)':dict(half=2.5)|F,'F only, for information':F}
    fz=json.load(open(OUT+'../FROZEN.json')); assert fz['corrected']==O['corrected (M2.5+F)']
    P=dict(a=[('btc x1',400,{},1),('gold x1',300,dict(asset='gold'),1)],b=[('btc x10',60,{},10)],c=[('btc x50',16,{},50)],d=[('second world x1',300,dict(gen=2),1)],e=[('second world x10',30,dict(gen=2),10)])[part]
    if part=='d': neutralise()
    if part=='e': neutralise()
    stage('eval_'+part,O,P)
