"""(a) planted worlds. python3 worlds.py [bet]"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/six/learner']
import pickle,numpy as np,pandas as pd; from mix import *
B=pickle.load(open('/tmp/six_learner.pkl','rb'))[0]; Y=365; N=2000; n=3650; IR=.03/Y
E_=B.sub(B.C,axis=0)[['F','H','O']].values; Z0=(E_-E_.mean(0)); sd=Z0.std(0)*Y**.5
yr=np.arange(n)/Y
def ratios(kind):
    S=np.zeros((n,3)); S[:]=[.85,.5,.5]
    if kind.startswith('dies'): S[yr>=int(kind[5:])]=[0,.5,0]
    if kind=='reverses 3': S[yr>=3]=[-.5,.5,-.5]
    if kind=='returns 6': S[(yr>=3)&(yr<6)]=[0,.5,0]
    if kind=='no edge': S[:]=0
    return S
KIN=['stays','dies 3','dies 5','dies 8','reverses 3','returns 6','no edge']; CH={'dies 3':3,'dies 5':5,'dies 8':8,'reverses 3':3,'returns 6':3,'no edge':0}
def draw(seed):
    g=np.random.default_rng(seed); st=g.integers(0,len(Z0),(N,n//60+1)); return ((st[:,:,None]+np.arange(60))%len(Z0)).reshape(N,-1)[:,:n]
def fall(R): e=np.cumsum(np.log1p(R),1); return 100*(1-np.exp((e-np.maximum.accumulate(np.maximum(e,0),1)).min(1)))
def decider(xF):
    from numpy import exp,sqrt
    b=30; T=n//b; z=xF[:,:T*b].reshape(len(xF),T,b).sum(2)/(sd[0]*(b/Y)**.5); K=(b/Y)**.5; p0,m0,p1,m1=1/(.35*K)**2,.85*K,1/(.6*K)**2,.6*K; Hh=1/120; w=np.ones((len(z),1)); pr=np.full((len(z),1),p0); me=np.full((len(z),1),m0); k=np.ones(xF.shape)
    for t in range(T-1):
        y=z[:,[t]]; w=w*exp(-.5*(y-me)**2/(1+1/pr))/sqrt(1+1/pr); w/=w.sum(1,keepdims=True); me=(me*pr+y)/(pr+1); pr=pr+1; es=((1-Hh)*(w*me).sum(1)+Hh*m1)/K; k[:,(t+1)*b:]=np.clip(es/.85,0,1)[:,None]; w=np.c_[w*(1-Hh),np.full(len(z),Hh)]; me=np.c_[me,np.full(len(z),m1)]; pr=np.c_[pr,np.full(len(z),p1)]
    return k
if __name__=='__main__':
    forms=['A','B','C','DECIDER'] if len(sys.argv)<2 else ['BET','BET no floor']; idx=draw(601); out=[]
    for kind in KIN:
        e=Z0[idx]+ratios(kind)*sd/Y; F=e[:,:,0]+IR
        X=np.stack([F,np.full_like(F,IR),e[:,:,1]+IR,.5*e[:,:,0]+IR,e[:,:,2]+IR],2); xF=F-IR; mF=xF.mean(1)*Y; sF=xF.std(1).mean()
        for f in forms:
            if f=='DECIDER': K=decider(xF); R=K*F+(1-K)*IR-COST*np.abs(np.diff(K,axis=1,prepend=1)); low=np.exp(np.cumsum(np.log1p(R)-np.log1p(F),1)).min(1); fixd=K.mean(1)[:,None]*xF
            elif f.startswith('BET'): q=[bet(X[i],fl=FLOOR if f=='BET' else 0.) for i in range(N)]; R=np.array([a[0] for a in q]); K=np.array([a[1] for a in q]); low=np.array([a[2] for a in q]); fixd=K.mean(1)[:,None]*xF
            else: q=[dict(A=share,B=track,C=floor)[f](X[i]) for i in range(N)]; R=np.array([a[0] for a in q]); low=np.array([a[2] for a in q]); K=np.array([a[1][:,0]+.5*a[1][:,3] for a in q]); fixd=np.array([(X[i]*q[i][1].mean(0)).sum(1) for i in range(N)])-IR
            x=R-IR; k=x.std(1).mean()/sF; g=x.mean(1)*Y/k-mF; kf=fixd.std(1).mean()/sF; gf=fixd.mean(1)*Y/kf
            t=np.median(fall(R)); G=np.linspace(.2,1.2,51); fl=[np.median(fall(IR+s*xF[:500])) for s in G]; s=np.interp(np.median(fall(R[:500])),fl,G); small=x.mean(1)*Y-s*mF
            c=int(CH.get(kind,0)*Y); a=K[:,c:]<.5; on=a.any(1); wt=np.where(on,a.argmax(1)/Y,99); b4=(K[:,:c]<.5).any(1).mean() if c else np.nan
            er=lambda v:100*v.std()/N**.5; w3=(wt<=3).mean() if n-c>=3*Y else np.nan
            z2=(x-xF)[:,c:]
            out.append(dict(kind=kind,form=f,equal_swing=100*g.mean(),e1=er(g),vs_fix=100*(x.mean(1)*Y/k-gf).mean(),e2=er(x.mean(1)*Y/k-gf),vs_small=100*small.mean(),e3=er(small),plain=100*(x.mean(1)*Y-mF).mean(),plain_after=100*z2.mean()*Y,swing=round(k,2),half_out_3y=100*w3,ever=100*on.mean(),middle=np.median(wt),before=100*b4,mean_F_end=K[:,-1].mean(),lowWF=low.min(),fall=t,fallF=np.median(fall(F)),rev_after=0))
    D=pd.DataFrame(out).drop(columns='rev_after'); pd.set_option('display.width',260,'display.max_columns',40); print(D.round(2).to_string(index=False)); D.to_csv('/home/user/mint/research/six/learner/out_worlds%s.csv'%('_bet' if len(sys.argv)>1 else ''),index=False,float_format='%.4g')
