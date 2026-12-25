"""Q2d: search (labelled as a search) for a world that shows MINT's coin facts AND a large gap. 3-state chains, 72 settings; facts from real coins: win .33, days 11.1, trades 10.8, give-back .38, win/loss 3.45, trend minus hold +.07 (.18), hold about .2."""
from q2b_hmm import *
import itertools as it
def P3(d,w3=None):
    d=np.array(d,float); K=3; P=np.zeros((3,3)); 
    for i in range(3):
        for j in range(3): P[i,j]=1-1/d[i] if i==j else 1/d[i]/2
    return P,np.linalg.matrix_power(P,4000)[0]
def sim(P,mu,sd,pi,s0,n,T,seed):
    g=np.random.default_rng(seed); C=np.cumsum(P,1); k=g.choice(3,n,p=pi/pi.sum()); R=np.zeros((T,n))
    for t in range(T): u=g.random(n); k=np.minimum((u[:,None]>C[k]).sum(1),2); R[t]=np.clip(s0*(mu[k]+sd[k]*g.standard_normal(n)),-.9,2)
    return R
y=365**.5; rows=[]; b0=BASES['repaired, with brake']
def judge(d,s,v,n,seed):
    P,w=P3(d); v=np.array(v); mu=np.array(s)*v/y; s0=.05; R=sim(P,mu,v,w,s0,n,365*12,seed); B=[];H=[];A=[]
    for i in range(n):
        o,W=rule(R[:,i],True,0,0,True,True,.0015,.03/365); B.append(sharpe(o[250:],365)); c=rule(np.abs(R[:,i])*0+R[:,i],True,0,0,True,False,.0015,.03/365); x=R[250:,i]; vv=np.array(ew(R[:,i]))[249:-1]; h=np.minimum(.4/y/vv,.85); H.append(sharpe(h*(x-.03/365),365)); q=np.flatnonzero(np.diff(np.r_[0,W>0,0])); A+=[(e-a,o[a:e].sum(),max(np.cumsum(W[a:e]*R[a:e,i]).max(),0),(W[a:e]*R[a:e,i]).sum()) for a,e in zip(q[::2],q[1::2])]
    A=np.array(A); g=A[:,1]>0; best=max(np.mean([sharpe(pol(R[:,i],*filt(R[:,i]/s0,P,mu,v,w/w.sum(),1),np.full(len(R),s0),c,.3,True,.0015,.03/365,1.)[0][250:],365) for i in range(n)]) for c in(.1,.25,.5))
    ex=[np.mean([sharpe(rule(R[:,i],True,e,1,True,True,.0015,.03/365)[0][250:],365) for i in range(n)])-np.mean(B) for e in(1,2)]
    return dict(gap=best-np.mean(B),best=best,rule=np.mean(B),hold=np.mean(H),trend_minus_hold=np.mean(B)-np.mean(H),win=g.mean(),days=A[:,0].mean(),trades=len(A)/(n*12),giveback=(A[g,2]-A[g,3]).sum()/A[g,2].sum(),win_over_loss=A[g,1].mean()/-A[~g,1].mean(),exit_trailing=ex[0],exit_low20=ex[1])
real=dict(win=.326,days=11.06,trades=10.84,giveback=.381,win_over_loss=3.45)
for d1,d3,s1,s3,v3,s2 in it.product((40,80),(10,20),(2.5,3.5),(-3.,-6.),(1.4,1.9),(0.,.8)):
    if s2==.8 and s3==-3.: pass
    z=judge((d1,50,d3),(s1,s2,s3),(.75,.9,v3),40,1); z|=dict(setting=str(((d1,50,d3),(s1,s2,s3),v3)),misses=sum(abs(z[k]/real[k]-1)>.25 for k in real)+(abs(z['trend_minus_hold']-.07)>.36)); rows.append(z)
T=pd.DataFrame(rows).sort_values(['misses','gap'],ascending=[True,False]); pd.set_option('display.width',250); print(T.round(2).head(12).to_string()); print('settings',len(T),'with at most 0/1 misses',int((T.misses==0).sum()),int((T.misses<=1).sum()))
t=T.iloc[0]; z=judge(*eval(t.setting)[:2],(.75,.9,eval(t.setting)[2]),150,9); print('best one on new draws',clean(z)); save('q2d_search',dict(table=T.to_dict('records'),redrawn=z,setting=t.setting))
