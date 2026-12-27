"""Copy of playground/learn/soft.py with two switches: dl = limit on the log odds one day may add (30 = P1); nu>0 reads a day's evidence as Student-nu (0 = P1; rejected). The softened learner (mechanisms S, C, O of PLAN.md). Same rows, same timing as jl0.walk: the size of row j knows rows up to j-2."""
import math
import numpy as np
from numba import njit
from jl0 import keptf,ALIVE,strength
_h=np.array([1,2,3.5,5,7.5,10,14,18,23,30,40.]); GRID=np.r_[-_h[::-1],0,_h]/100          # possible worths of a lesson, points a year
def prior(s,nothing=0.):
    p=np.gradient(GRID)/(1+(GRID/s)**2); p/=p.sum(); p*=1-nothing; p[len(_h)]+=nothing; return p
@njit(cache=True)
def walk(gain,weight,fin,uc,cond,pcond,ppy,alive,GRID,PRI,hazard,coord,alpha,cue,vw,nu,dl):
    n=len(gain); K=4; ng=len(GRID); x=np.zeros(n); sz=np.ones(n); F=np.zeros((n,K),np.float32); EB=np.zeros((n,K),np.float32); ev=np.zeros((400,3)); ne=0
    nT=0; prev=0.
    for j in range(n):
        if weight[j]>0 and prev==0: nT+=1
        prev=weight[j]
    G_=np.zeros(nT+1); Cut=np.zeros((K,nT+1)); nt=0; cur=np.zeros(K); kc=np.zeros(K); kn=np.full(K,-1)
    B=np.zeros((K,ng)); 
    for k in range(K): B[k]=PRI
    h0=hazard/ppy; E=np.zeros(K); f=np.zeros(K); use=np.zeros(K)
    N=0.; acts=np.zeros(K); s1=np.zeros(K); q1=np.zeros(K); q=np.zeros(K); cs=np.zeros(K); v0=np.zeros(K); done=np.zeros((K,2),np.bool_)
    G=G2=0.; held=0; dead=.1; var=-1.; alarm=False; SA=1.; was=0.; this=0.; m0=1.; w0=0.; fast=slow=-1.
    for jj in range(n):
        cut=0.
        for k in range(K):
            if use[k]!=0 and cond[jj,k]: cut+=.5*use[k]
            F[jj,k]=use[k]; EB[jj,k]=E[k]
        m=max(.5,min(1.15,1-cut)); m=min(m,SA) if alarm else m; g=gain[jj]; w=weight[jj]; fi=fin[jj]
        x[jj]=((m-1)*(g-w*fi) if w!=0 else (m0-1)*g) if (w==0 or w0==0) else (m-1)*(g-w*fi)-abs(m-m0)*w*uc[jj]
        sz[jj]=m; m0=m; w0=w
        j=jj-1
        if j<0: continue
        w=weight[j]; gg=gain[j]; N+=1
        if w>0 and was==0: this=0.; cur[:]=0.
        if w==0 and was>0:
            G_[nt]=this
            for k in range(K): Cut[k,nt]=cur[k]
            nt+=1
        g=gg-w*fin[j]; this+=gg; A=max(G,0.)/G2 if held>=100 else 0.
        # hazard, quicker for a while after a visible break of the swing (only if cue>0)
        h=h0
        if w>0:
            r2=(g/w)**2; fast=r2 if fast<0 else fast*.977+.023*r2; slow=r2 if slow<0 else slow*.9986+.0014*r2
        if cue>0 and held>250 and fast>2.25*slow: h=h0*cue
        mu=np.zeros(K); off=np.zeros(K)
        for k in range(K):
            rate=(acts[k]+30)/(N+100)*ppy; mu[k]=E[k]/rate; pk=min(.8,acts[k]/max(held,1)); off[k]=pk/(1-pk)
        for k in range(K):
            if h>0: B[k]=(1-h)*B[k]+h*PRI
            now=cond[j,k] and w>0; bef=pcond[j,k] and was>0; c=0. if (was==0 or w==0) else .5*uc[j]*abs(w*now-was*bef)
            xx=-.5*g*now-c; cur[k]+=xx; cs[k]+=c
            if not (w>0 or xx!=0): continue
            e=xx-A*xx*g
            e1=e
            if now:
                for l in range(K):
                    if l!=k: e1-=mu[l] if cond[j,l] else -mu[l]*off[l]
            if coord>0: e=e1
            q[k]+=e*e; s1[k]+=e1; q1[k]+=e1*e1                                          # s1, q1: for the label only
            if now: acts[k]+=1
            if held<60 or acts[k]<20: continue
            v=q[k]/acts[k]
            if vw>0 and now: v=.5*v+.5*v*min(4.,max(.25,(w*w*fast)/(G2/held)))           # known swing of the day (cycle only)
            rate=(acts[k]+30)/(N+100)*ppy; t=0.
            if now or c>0:
                mx=-1e300
                for i in range(ng):
                    a=(GRID[i]/rate if now else 0.); B[k,i]*=math.exp(max(-dl,min(dl,(e*a-.5*a*a)/v))) if nu<=0 else ((1+e*e/(v*(nu-2)))/(1+(e-a)**2/(v*(nu-2))))**(.5*(nu+1)); t+=B[k,i]
                for i in range(ng): B[k,i]/=t
        if w>0:
            G+=g; G2+=g*g; held+=1; var=g*g if var<0 else .994*var+.006*g*g
            if held>=60:
                z=max(-5.,min(5.,g/math.sqrt(var+1e-12))); p=dead+(1-dead)/(10.*ppy)-dead/(5.*ppy); like=math.exp(z*alive-alive*alive/2); dead=p/(p+(1-p)*like)
        was=w
        if alarm and dead<.5: alarm=False; SA=1.
        elif dead>=.8 or alarm:
            if not alarm or abs(2*dead-1-(1-SA)/.5)>.2: SA=1-.5*strength(dead)
            alarm=True
        if held<100: continue
        A=max(max(G,0.)/G2,alive/math.sqrt(G2/held)); best=-1; bu=0.; new=np.zeros(K)
        for k in range(K):
            if acts[k]<20: continue
            t=0.
            for i in range(ng): t+=B[k,i]*GRID[i]
            E[k]=t; y=N/ppy; best_at=A*q[k]/y; u=0.
            if t>0:
                a=min(1.,t/best_at)
                if kn[k]!=nt: kc[k]=keptf(G_,Cut[k],nt); kn[k]=nt
                if kc[k]<.9: a=min(a,.1/(1-kc[k]))
                st=.25
            else: a=-min(.3,max(0.,-(t+2*cs[k]/y))/best_at); st=.075
            if abs(a-f[k])>.8*st or (a*f[k]<0): f[k]=np.floor(a/st+.5)*st
            u=a*t-.5*a*a*best_at; new[k]=f[k]
            if f[k]!=0 and (best<0 or u>bu): best=k; bu=u
            # the label "proven": evidence ratio valid at every look; never moves the size
            if v0[k]==0 and acts[k]>=100: v0[k]=5*q1[k]/y
            if v0[k]>0:
                sd=0 if s1[k]>0 else 1; ss=s1[k] if s1[k]>0 else min(0.,s1[k]+2*cs[k])
                if not done[k,sd] and .5*math.log(v0[k]/(v0[k]+q1[k]))+ss*ss/2/(v0[k]+q1[k])>math.log(K/alpha):
                    done[k,sd]=True; ev[ne]=(float(j),float(2*k+sd),3.); ne+=1
        if coord>0:                                                                      # one budget: all cuts together keep 90% of the best trades
            t=0.
            for k in range(K):
                if new[k]>0: t+=new[k]*max(0.,1-kc[k])
            if t>.1:
                for k in range(K):
                    if new[k]>0 and kc[k]<1: new[k]=math.floor(new[k]*.1/t/.25)*.25
        if coord>0: use[:]=new
        else:
            use[:]=0.
            if best>=0: use[best]=new[best]
    return x,sz,F,ev[:ne],EB
def run(r,ppy=365,spread=.02,years=0.,coord=0,alpha=.025,cue=0.,vw=0,nothing=0.,nu=0.,dl=30.): return walk(*r,float(ppy),ALIVE[ppy],GRID,prior(spread,nothing),1/years if years else 0.,float(coord),alpha,float(cue),float(vw),float(nu),float(dl))
