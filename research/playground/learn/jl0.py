"""Copy of academy/learn/jl.py that also returns the strength in force (st); nothing else changed. Numba copy of learner.py + walk.py (branch 9qlxga, frozen rules) so that worlds with 10 and 50 times more decisions can be run. check() compares it with the original.
OPT adds switches that are OFF (0) for the unchanged learner: see corrections in REPORT.md."""
import sys,json,math; sys.dont_write_bytecode=True
I0='/tmp/ac_learn/research/intelligence'; sys.path.insert(0,I0)
import numpy as np
from numba import njit
import learner as L,stream,walk as W
MENU=L.MENU; CI=np.array([L.CONDS.index(c) for c,a in MENU]); AM=np.array([L.ACTIONS[a]-1 for c,a in MENU]); NL=len(MENU); ALW=MENU.index(('always','less'))
R=L.RULES
BASE=dict(prior=R['prior'],start=R['start'],stop=R['stop'],loss=R['loss'],keep=R['keep'],dies=R['dies'],revives=R['revives'],doubt=R['doubt'],dead=R['dead'],min_trial=R['min_trial'],min_days=R['min_days'],min_trades=R['min_trades'],wait=R['wait'],alpha=R['alpha'],half=0.,clip=0.,joint=0.,look=250.,eqloss=0.); KEYS=list(BASE)
@njit(cache=True)
def phi(x): return .5*math.erfc(-x/math.sqrt(2))
@njit(cache=True)
def chance(n,s,q,ppy,prior):
    if n<2 or q<=0: return .5
    y=n/ppy; est=s/y; var=q/y**2; k=prior**2/(prior**2+var); return phi(est*math.sqrt(k/var))
@njit(cache=True)
def strength(p): return min(1.,max(0.,np.round((2*p-1)*4)/4))
@njit(cache=True)
def keptf(g,cut,n):
    if n==0: return 0.
    m=min(n,max(3,int(np.round(.1*n)))); o=np.argsort(-g[:n],kind='mergesort')[:m]; won=0.; c=0.
    for i in o:
        if g[i]>0: won+=g[i]; c+=cut[i]
    return 1+c/won if won>0 else 0.
EV=['trial begins','reversed','set aside','confirmed','strength changed']
@njit(cache=True)
def walk(gain,weight,fin,uc,cond,pcond,ppy,alive,o,CI,AM,ALW):
    prior,start,stop,loss,keep,dies,revives,doubt,deadlim,min_trial,min_days,min_trades,wait,alpha,half,clip,joint,look,eqloss=o
    n=len(gain); NL=len(CI); x=np.zeros(n); sz=np.ones(n); act=np.full(n,-1,np.int8); ev=np.zeros((20000,3)); ne=0; st=np.ones(n); looks=(int(look),int(2*look),int(3*look))
    nT=0; prev=0.
    for j in range(n):
        if weight[j]>0 and prev==0: nT+=1
        prev=weight[j]
    G_=np.zeros(nT+1); Cut=np.zeros((NL,nT+1)); nt=0
    N=np.zeros(NL); acts=np.zeros(NL); tra=np.zeros(NL); s=np.zeros(NL); q=np.zeros(NL); last=np.full(NL,-1); barred=np.zeros(NL); nth=np.ones(NL); cur=np.zeros(NL); conf=np.zeros(NL,np.bool_)
    tn=ta=ts=tq=tg=0.; lk=0; a=-1; S=1.; trials=0; trade=0; was=0.; this=0.; G=G2=0.; held=0; dead=.1; var=-1.; kc=np.zeros(NL); kcn=np.full(NL,-1); gam=.5**(1/(half*ppy)) if half>0 else 1.
    m0=1.; w0=0.; P=np.zeros(NL)
    for jj in range(n+1):
        if jj<n:
            m=S if a>=0 and cond[jj,CI[a]] else 1.; g=gain[jj]; w=weight[jj]; f=fin[jj]
            x[jj]=((m-1)*(g-w*f) if w!=0 else (m0-1)*g) if (w==0 or w0==0) else (m-1)*(g-w*f)-abs(m-m0)*w*uc[jj]
            sz[jj]=m; act[jj]=a; st[jj]=S; m0=m; w0=w
        j=jj-1
        if j<0: continue
        w=weight[j]; gg=gain[j]
        if w>0 and was==0: trade+=1; this=0.; cur[:]=0.
        if w==0 and was>0:
            G_[nt]=this
            for k in range(NL): Cut[k,nt]=cur[k]
            nt+=1
        g=gg-w*fin[j]; this+=gg; A=max(G,0.)/G2 if held>=100 else 0.
        for k in range(NL):
            mm=AM[k]; now=cond[j,CI[k]] and w>0; bef=pcond[j,CI[k]] and was>0
            xx=mm*g*now-abs(mm)*uc[j]*abs(w*now-was*bef)
            if was==0 or w==0: xx=mm*g*now
            cur[k]+=xx; e=xx if k==ALW else xx-A*xx*g
            if clip>0 and k!=ALW and acts[k]>=60: lim=clip*math.sqrt(q[k]/acts[k]); e=max(-lim,min(lim,e))
            if gam<1: s[k]*=gam; q[k]*=gam; N[k]*=gam
            N[k]+=1
            if w>0 or xx!=0:
                s[k]+=e; q[k]+=e*e
                if now:
                    acts[k]+=1
                    if last[k]!=trade: tra[k]+=1; last[k]=trade
            if k==a: tn+=1; ta+=now; ts+=e; tq+=e*e; tg+=(e if eqloss>0 else xx)*(S-1)/mm
        if w>0:
            G+=g; G2+=g*g; held+=1; var=g*g if var<0 else .994*var+.006*g*g
            if held>=60:
                z=max(-5.,min(5.,g/math.sqrt(var+1e-12))); p=dead+(1-dead)/(dies*ppy)-dead/(revives*ppy); like=math.exp(z*alive-alive*alive/2); dead=p/(p+(1-p)*like)
        was=w
        # review
        if a>=0:
            k=a; mm=AM[k]; p=dead if k==ALW else chance(N[k],s[k],q[k],ppy,prior); t=chance(tn,ts,max(tq,ta*q[k]/max(acts[k],1.)),ppy,prior); why=0
            if k==ALW: why=1 if p<doubt else 0
            elif t<=stop and ta>=min_trial and (joint==0 or p<start): why=2
            elif tg<=-loss: why=3
            elif p<.5: why=4
            elif tn>looks[2] and not conf[k]: why=5
            if why:
                conf[k]=False; barred[k]=j+1+(0 if k==ALW else wait); a=-1; S=1.
                if ne<20000: ev[ne]=(float(j),float(k),1+why/10); ne+=1
                tn=ta=ts=tq=tg=0.; lk=0
            else:
                if abs(2*p-1-(S-1)/mm)>.8*.25: S=1+mm*strength(p); 
                if lk<3 and tn==looks[lk]:
                    lk+=1; z=ts/math.sqrt(tq) if tq>0 else 0.
                    if 1-phi(z)<alpha/3/(nth[k]*(nth[k]+1)) and not conf[k]:
                        conf[k]=True
                        if ne<20000: ev[ne]=(float(j),float(k),3.); ne+=1
        if a!=ALW:
            bk=-1; bp=-1.
            for k in range(NL):
                if a>=0 and k!=ALW: continue
                if k==ALW:
                    if dead>=deadlim: bk=k; bp=2.
                    continue
                if barred[k]>j+1 or acts[k]<min_days or tra[k]<min_trades: continue
                p=chance(N[k],s[k],q[k],ppy,prior)
                if p>=start and (bk<0 or p>bp):
                    if kcn[k]!=nt: kc[k]=keptf(G_,Cut[k],nt); kcn[k]=nt
                    if kc[k]>=keep: bk=k; bp=p
            if bk>=0:
                if a>=0:
                    S=1.; conf[a]=False
                    if ne<20000: ev[ne]=(float(j),float(a),2.); ne+=1
                a=bk; trials+=1; nth[a]=trials; conf[a]=False; tn=ta=ts=tq=tg=0.; lk=0; p=dead if a==ALW else bp; S=1+AM[a]*strength(p)
                if ne<20000: ev[ne]=(float(j),float(a),0.); ne+=1
    for k in range(NL): P[k]=dead if k==ALW else chance(N[k],s[k],q[k],ppy,prior)
    return x,sz,act,ev[:ne],P,st
ALIVE={365:.052,252:.035}
def run(r,ppy=365,**kw):
    o=BASE|kw; assert set(o)==set(KEYS); return walk(*r,float(ppy),ALIVE[ppy],tuple(float(o[k]) for k in KEYS),CI,AM,ALW)
def arr(Rw):
    f=lambda k:np.array([r[k] for r in Rw],float); c=lambda k:np.array([[r[k][z] for z in L.CONDS] for r in Rw],bool); return [f('gain'),f('weight'),f('finance'),f('unit_cost'),c('cond'),c('prev_cond')]
def reals(): return stream.past(I0+'/data/btc_past.json',I0+'/data/gold_past.json')
def check():
    import time,worlds; A=reals(); worlds.REALS=A; out=[]
    cases=[('real btc',A['btc'],365),('real gold',A['gold'],252)]
    for i,(k,pt) in enumerate([('none',0),('planted',20),('planted',5),('good',5),('dies',30)]):
        worlds.REAL=A['btc']; worlds.PPY=365; worlds.N=7300; rng=np.random.default_rng([i,7000]); Rw=worlds.base(rng)
        if pt and k!='dies': worlds.plant(Rw,'weak/less' if k=='planted' else 'weak/more',pt)
        if k=='dies':
            for r in Rw[3650:]: r['gain']-=r['weight']*.0025
        cases.append((k+str(pt),Rw,365))
    for n,Rw,p in cases:
        t=time.time(); x,m,S=W.walk(Rw,p); t1=time.time(); y,z,a,e,P=run(arr(Rw),p); t2=time.time(); J=S['journal']
        q=lambda s:sum(j['event']==s for j in J); w=(sum(e[:,2]==0),sum((e[:,2]>1)&(e[:,2]<2)),sum(e[:,2]==2),sum(e[:,2]==3)); o=(q('trial begins'),q('reversed'),q('set aside'),q('confirmed'))
        out.append(dict(case=n,max_size_gap=float(abs(m-z).max()),max_gain_gap=float(abs(x-y).max()),events_original=o,events_copy=[int(v) for v in w],seconds=(round(t1-t,2),round(t2-t1,3)))); print(out[-1])
    json.dump(out,open(__file__.rsplit('/',1)[0]+'/out/check.json','w'),indent=1)
if __name__=='__main__': check()
