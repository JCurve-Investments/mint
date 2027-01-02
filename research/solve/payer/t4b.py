"""D1 and D2 beside MINT"""
from world import *
import pickle
e,l,(Rs,ss)=shares(); e1,l1,(R1,s1)=shares(put=False); g=bonds(); gs=O.stats(g,.1)[1]; fe,f1,fg=(O.cal(x) for x in(e,e1,g)); ll=l.reindex(CAL).ffill().fillna(0).values; l11=l1.reindex(CAL).ffill().fillna(0).values; rho=pd.DataFrame(dict(a=fe,b=fg),CAL).resample('ME').sum().corr().iloc[0,1]; rows=[]
def eng(W,f,R,sw,z,loss=None):
    i=W.S['i']; F=(f-f.mean()).astype(np.float32)[i]+((R+.15*z)*sw/365).astype(np.float32)[:,None]
    if loss is not None: F[W.ev[:,0],W.ev[:,1]]-=loss[i[W.ev[:,0],W.ev[:,1]]].astype(np.float32)
    return F
z=np.random.default_rng(21).standard_normal((3,N))
def lev(mu,k=0): return ((mu+1.5*z[k])/36500).astype(np.float32)[:,None]
def weights(mu,sc,RB,Rsh):
    """money (shares of account) per unit: proportional to inverse covariance times planned reward"""
    s=np.array([sc,ss,gs]); C=np.eye(3); C[1,2]=C[2,1]=max(rho,.1); m=np.array([mu/100,Rsh*ss,RB*gs]); w=np.maximum(np.linalg.solve(C*np.outer(s,s),m),0); return w,m,C*np.outer(s,s)
def design(mu,sc,Sm,RB=.2,Rsh=None,cap=.2,use=(1,1,1)):
    Rsh=Rs if Rsh is None else Rsh; w,m,V=weights(mu,sc,RB,Rsh); w=w*np.array(use); 
    if w@m<=0: return w*0,0
    R=(w@m)/np.sqrt(w@V@w); u=w/np.sqrt(w@V@w); return u,R     # u has swing 1 (=100%)
def scale(u,R,Sm,link,base=.52): return size(Sm,R,link,ss=1.)*base*u
if __name__=='__main__':
    for plan in(.14,.10):
        W=World(plan); A,sc,i=cats(W.S,W.ev,W.S['f']); SH=eng(W,fe,Rs,ss,z[1],ll); BD=eng(W,fg,.20,gs,z[2]); print(plan,'base',{k:round(v,1) for k,v in W.b.items()},'cat swing %.3f'%sc,flush=True)
        for mu in(1.2,2.0):
            C=A+lev(mu); u,R=design(mu,sc,W.Sm,use=(1,0,0)); c0=scale(u,R,W.Sm,0.)[0]; 
            for tag,c in [('D1 formula',min(c0,.2))]+[(f'D1 {c}',c) for c in(.1,.2,.3)]: rows+=W.cmp(c*C,tag,plan=plan,mu=mu,c=round(c,3),sh=0,bd=0,R=round(mu/100/sc,2))
            u,R=design(mu,sc,W.Sm); k0=scale(u,R,W.Sm,.1)
            for tag,q in(('D2 formula',1.),('D2 x1.5',1.5),('D2 x2',2.),('D2 x.6',.6)):
                k=k0*q; k[0]=min(k[0],.2); rows+=W.cmp(k[0]*C+k[1]*SH+k[2]*BD,tag,plan=plan,mu=mu,c=round(k[0],3),sh=round(k[1],3),bd=round(k[2],3),R=round(R,2))
            print(pd.DataFrame(rows[-16:]).to_string(index=False),flush=True)
    pd.DataFrame(rows).to_csv(HERE+'out_t4b.csv',index=False)
