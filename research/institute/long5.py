"""python3 -B long5.py <part> <parts> <n>: ten-year histories; E1 with and without the believed-ratio guard, and yearly smaller E1"""
import sys; sys.path.insert(0,'/home/user/exam5'); import exam5long as X5
from rules5 import *; import pickle
sys.path.insert(0,'learn_predict')
SD=.13225/365**.5; B=30; m=B/365; K=m**.5
def guard(r,ir):
    """published in learn_predict/REPORT.md; r full size E1; decides at the end of each 30 days for the next 30"""
    T=len(r)//B; z=np.array([(r[t*B:(t+1)*B]-ir[t*B:(t+1)*B]).sum()/(SD*B**.5) for t in range(T)]); p1,m1=1/(.6*K)**2,.6*K; H=1/120; w=np.ones(1); pr=np.array([1/(.35*K)**2]); me=np.array([.85*K]); s=np.ones(len(r))
    for t in range(T):
        lk=np.exp(-.5*(z[t]-me)**2/(1+1/pr))/np.sqrt(1+1/pr); w=w*lk; w/=w.sum(); me=(me*pr+z[t])/(pr+1); pr=pr+1; e=(w*me).sum(); S=((1-H)*e+H*m1)/K; w=np.r_[w*(1-H),H]; me=np.r_[me,m1]; pr=np.r_[pr,p1]; s[(t+1)*B:(t+2)*B]=np.clip(S/.85,0,1)
    if len(r)>T*B: s[T*B:]=s[T*B-1] if T*B-1>=0 else 1
    return s
if __name__=='__main__':
    p,k,n=map(int,sys.argv[1:4]); O=[]
    for w,h in [(w,h) for w in X5.WORLDS for h in range(n)][p::k]:
        M,x=X5.make_long(w,h); x=dict(x); x.pop('truth'); sh={}; a=S0
        r=acc5(M,x,{},sh)[0][a:]; j=acc5(M,x,__import__('cyc5').J['J1'],sh)[0][a:]; ir=M.ir[a:]; s=guard(r,ir); y=s*(r-ir)+ir-np.abs(np.diff(np.r_[1,s]))*.001*.7; t=np.diff(np.r_[1,s]); d=dict(world=w,h=h,mech=h%3,days=len(r),size=s.mean(),minsize=s.min())
        for q,v in(('E1',r),('guard',y),('J1',j)): e=v-ir; d|={q+'_x':e.mean()*365,q+'_sd':e.std()*365**.5,q+'_fall':float(fall(v)),q+'_ret':float(cagr(v))}
        O.append(d)
    pd.DataFrame(O).to_pickle(f'/tmp/in/long_{p}.pkl')
