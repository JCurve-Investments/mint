"""Builder A, mix 2: simA plus crash orders"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/solve/mixA')
import simA as A; from simA import *
OUT2=R_+'solve/mix2A/'; CS=pd.read_csv(R_+'grand3/crash/out/daily_bo.csv',index_col=0,parse_dates=True).b_C['2020-01-01':END]
CD=.06; KR=float(.6*CS.mean()*365)      # record on 6% of the account, a year
class H2(Hist):
    def __init__(s,plans=((.14,.06),(.10,.06)),seed=11,record=None,N=N,dates=None):
        super().__init__(plans,seed,record,N); s.cat=None; s.sy.pop('cat'); s.sm.pop('cat'); r=np.random.default_rng([seed,4]); dt=RAW.index if dates is None else dates
        v=CS.reindex(dt).values.astype(np.float32); C=v[s.w.idx]; q=CS.values.astype(np.float32); st=r.integers(0,len(q)-90,(N,D//91+1)); F=q[(st[:,:,None]+np.arange(91)).reshape(N,-1)[:,:D]]; s.linked=float(np.isfinite(C).mean()); C=np.where(np.isfinite(C),C,F); s.C=C/np.float32(C.mean(dtype=np.float64)*365)      # mean 1 a year
        s.zc=r.standard_normal(N); s.x=[np.argwhere(r.random((N,D),dtype=np.float32)<.019/365) for _ in(0,1)]; s.x2=[np.argwhere(r.random((N,D),dtype=np.float32)<.019/365) for _ in(0,1,2)]; s.J2=np.argwhere(r.random((N,D),dtype=np.float32)<1/3650)
    def money(s,size,use,reserve=False):
        idle=1-size*s.held-CD*s.usecrash-(.25*(1 if reserve else s.on) if 'pair' in use else 0); w=np.minimum(.40,np.maximum(idle,0)); w=np.c_[w[:,:1],w[:,:-1]]; return (w*s.hold).astype(np.float32),float((w*s.hold).sum(dtype=np.float64)/s.hold.sum(dtype=np.float64))
    def crash(s,net=.30,loss=.03,inside=True,twice=False,with35=False,token=False,fails=1,doubt=True,const=False,nofail=False):
        gross=net+(100*loss/10 if inside else 0); g=((gross+.18*s.zc*doubt)/100).astype(np.float32)[:,None]; P=s.C*g if not const else s.C*np.float32(KR)+(g-np.float32(KR))/365
        def hit(a,l): P[a[:,0],a[:,1]]-=np.float32(l)
        hit(s.J,loss)
        if twice: hit(s.J2,loss)
        if with35: hit(s.w.ev['crash35'],loss)
        if not nofail:
            for a,k in zip(s.u[:2],s.keep): hit(a[k],.02*(3 if token else 1))
            if not token:
                for a in s.x: hit(a,.02)
            if fails==2:
                for a in s.x2: hit(a,.02)
        return P
    def mix(s,E,size=.5,use=('pair','me','crash'),ck={},**k):
        s.usecrash='crash' in use; u=tuple(x for x in use if x!='crash')
        P=s.payers(E,size=size,use=u,**k) if u else np.zeros((s.N,D),np.float32)
        if not u: s.last=dict(me_size=0.,planned=0.,dayloss=0.)
        if s.usecrash: P+=s.crash(doubt=k.get('doubt',True),**ck); s.last['planned']+=ck.get('net',.30)
        return P
