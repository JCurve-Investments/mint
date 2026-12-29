"""the one lead (bad next 5 days, pool without shares): does it hold on other coins and unseen markets as money, and over the six order hours?"""
from e_trend import *
mk=load(); names=list(mk); g=np.random.default_rng(47001); unseen={m for m in names if mk[m][0]!='coin' and g.random()<1/3}; J=lambda y:(pd.Timestamp(f'{y}-01-01')-pd.Timestamp('1980-01-01')).days
F={}
for m in names:
    s=mk[m][1]; X,Y,ok=feats(s.values); F[m]=(expand(X),Y,ok,(s.index-pd.Timestamp('1980-01-01')).days.values)
M=world(); P=pd.Series(M.p[::24][1:],RD); X,Y,ok=feats(P.values); FB=(expand(X),Y,ok,(RD-pd.Timestamp('1980-01-01')).days.values)
tr=[m for m in names if mk[m][0]!='share' and m not in unseen]; O=[]
def factor(b1,ok): q=pd.Series(b1); q[~ok]=np.nan; z=(q-q.expanding(60).mean())/q.expanding(60).std(); return np.clip(1-.25*z.fillna(0),.5,1.5).values
def fit(train,k,h=0,yrs=range(2008,2026)):
    A_=np.concatenate([F[m][0][F[m][2]] for m in train]); y_=np.concatenate([F[m][1][F[m][2],h] for m in train]); d_=np.concatenate([F[m][3][F[m][2]] for m in train]); w=1/np.bincount(d_,minlength=20000)[d_]; A_=np.c_[np.ones(len(A_)),A_]; t={'direction':y_,'bad':(y_<-1)*1.}[k]; C={}
    for y in yrs: i=(d_<J(y)-11)&np.isfinite(y_); q=A_[i]*w[i,None]; C[y]=np.linalg.solve(A_[i].T@q+np.diag(np.r_[1e-6,np.full(A_.shape[1]-1,30000.)]),q.T@t[i])
    return C
def use(C,f): 
    p=np.full(len(f[3]),np.nan)
    for y,b in C.items(): j=(f[3]>=J(y))&(f[3]<J(y+1)); p[j]=np.c_[np.ones(j.sum()),f[0][j]]@b
    return p
Cb=fit(tr,'bad'); Cd=fit(tr,'direction'); nocoin=[m for m in tr if mk[m][0]!='coin']; Cb2=fit(nocoin,'bad'); Cd2=fit(nocoin,'direction')
hold=None
for lab,Cx,Cy in(('with coins',Cb,Cd),('without coins',Cb2,Cd2)):
    pb,pd_=use(Cx,FB),use(Cy,FB); r0,l,e,c=base(M); hold=c[kb()][0].reshape(-1,4)[:,3][:len(RD)]; i=FB[2]&np.isfinite(FB[1][:,0])&np.isfinite(pb)&(RD>='2016-01-01'); y=FB[1][i,0]; A=np.c_[np.ones(i.sum()),hold[i],FB[0][i,2]]; res=lambda v:v-A@np.linalg.lstsq(A,v,rcond=None)[0]
    print(lab,'Bitcoin: bad-event link %.3f (%.3f)'%bl(pb[i],(y<-1)*1.),'direction %.3f (%.3f)'%bl(pd_[i],y),'direction beyond size and strength %.3f (%.3f)'%bl(res(pd_[i]),res(y)),'bad forecast to direction, beyond %.3f (%.3f)'%bl(res(-pb[i]),res(y)))
    for s in range(6):
        Ms=world(s); r0,l,e,c=base(Ms); Ps=Ms.p[::24][1:]; Xs,Ys,oks=feats(Ps); f=factor(use(Cx,(expand(Xs),Ys,oks,FB[3])),oks); f=np.r_[1,f[:-1]]; w0=c[kb()][0]; O+=[d|dict(hour=s,lab=lab) for d in judge(with_btc(Ms,c,np.minimum(w0*np.repeat(f,4)[:len(w0)],.85))[0],r0,Ms.ir,'bad 5',False)]
O=pd.DataFrame(O); print(O.groupby(['lab','start'])[['eqswing','eqfall']].agg(['mean','min','max']).round(2)); O.round(3).to_csv('out/lead_hours.csv',index=False)
# E1's own Bitcoin rule (one look a day) on every other market, daily profit in units of its swing, with and without the factor
OO=tuple(float(OFF[k]) for k in KO); G={}; 
for m in names:
    s=mk[m][1]; p=s.values; 
    if len(p)<600: continue
    v=eng.evol(p); vs=v*(1 if mk[m][0]=='coin' else 4.); ma=roll(p,200); w=np.mean([bookx(p,move(p,L),v,ma,OO[:7]+((.4 if mk[m][0]=='coin' else .1),)+OO[8:]) for L in L5],0); f=factor(use(Cb2 if mk[m][0]=='coin' else Cb,F[m]),F[m][2]); a=np.r_[0,p[1:]/p[:-1]-1]; w1=np.minimum(w*f,.85)
    lo=lambda q:np.r_[0,q[:-1]]*a-np.abs(np.diff(np.r_[0,0,q[:-1]]))*(.001 if mk[m][0]=='coin' else .0003); x,y=lo(w),lo(w1); k=(F[m][3]>=J(2009))&(np.arange(len(p))>320); 
    if k.sum()<300 or x[k].std()==0: continue
    x,y=x[k],y[k]; G[m]=pd.Series(y/y.std()-x/x.std(),s.index[k])
D=pd.DataFrame(G); 
for nm,S in(('ten coins',[m for m in D if mk[m][0]=='coin']),('unseen, no shares',[m for m in D if m in unseen and mk[m][0]!='share']),('shares',[m for m in D if mk[m][0]=='share'])):
    z=D[S].mean(axis=1).dropna().values; yr=365 if nm=='ten coins' else 252; print(nm,len(S),'gain in yearly ratio %.3f (%.3f)'%(z.mean()*yr**.5,cbse(z)*yr**.5),'markets gaining',(D[S].mean()>0).mean().round(2))

import pickle; pickle.dump(Cb2[2025],open('/tmp/lpwork/cb2.pkl','wb')); pd.DataFrame(dict(term=['const']+NF+[f'{a} x {b}' for i,a in enumerate(NF) for b in NF[i:]],coef=Cb2[2025])).to_csv('out/lead_coef_2025.csv',index=False)
r0,l,e,c=base(M); w0=c[kb()][0]; f=np.r_[1,factor(use(Cb2,FB),FB[2])[:-1]]; print(pd.DataFrame(judge(with_btc(M,c,np.minimum(w0*np.repeat(f,4)[:len(w0)],.85))[0],r0,M.ir,'lead')).round(2).to_string())
import scen,pg; calendar(CAL); run.DT=pg.DT; O=[]
for w in scen.WORLDS:
    for h in range(8):
        M,x=scen.make(w,h,47001); c={}; r=account(M,x,E1,c)[0]; w0=c[kb()][0]; P=M.p[::24][1:]; X,Y,ok=feats(P); f=np.r_[1,factor(np.c_[np.ones(len(X)),expand(X)]@Cb2[2025],ok)[:-1]]; d={a:b for a,b in c.items() if a[0] in('G','P')}; d[kb()]=(np.minimum(w0*np.repeat(f,4)[:len(w0)],.85),c[kb()][1]); y=account(M,x,E1,d)[0][S0:]; z,u=eq(y,r[S0:],M.ir[S0:]); O.append(dict(world=w,mech=h%4,sw=cagr(y)-cagr(z),fl=float(fall(y)-fall(z))))
O=pd.DataFrame(O); O.round(3).to_csv('out/lead_worlds.csv',index=False)
for k in('sw','fl'): a=O.groupby('world')[k].mean(); b=O.groupby('mech')[k].mean(); print('worlds',k,round(a.mean(),3),'err',round(a.std()/28**.5,3),round(b.std()/2,3))
