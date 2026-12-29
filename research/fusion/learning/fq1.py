from rows import *; import time; t=time.time()
q=learn(Q0); m=q[1]; fac=np.ones(n0); fac[IX]=m; R=plug(Mr,C0,fac)[0]; Mh=[(s,world(s)) for s in range(6)]; O=[]
def cmp(x,y,on,err=True):
    x,y,c=x[on],y[on],ir[on]; z,u=eq(x,y,c); f=fall(x); o=dict(ret=cagr(x),fall=fall(x),ret0=cagr(y),fall0=fall(y),gain_sw=cagr(x)-cagr(z),gain_fall=cagr(x)-same_fall(y,c,f))
    if err: ix=eng.cb(on.sum(),2000,seed=5); o['err']=(cagr(x[ix])-cagr(z[ix])).std()
    return o
if __name__=='__main__':
    for a in('2015-10-01','2020-01-01'):
        on=win(a); sh=[cmp(plug(M,{},fac)[0],plug(M,{})[0],on,False)['gain_sw'] for s,M in Mh]; w=WD[on]>.001; O.append(dict(start=a[:4])|cmp(R,r0,on)|dict(hours_min=min(sh),hours_mean=np.mean(sh),hours_max=max(sh),cut=((fac[on]<1)&w).sum(),more=((fac[on]>1)&w).sum(),held=w.sum(),overlap=(HD_[on]<=.75)[(fac[on]<1)&w].mean()))
    D=pd.DataFrame(O); pd.set_option('display.width',250,'display.max_columns',40); print(D.round(2).to_string()); D.round(3).to_csv(ME+'out/q1_past.csv',index=False); print('proven',[z for z in q[3] if z[2]==3],'belief',dict(zip(LN.CONDS,np.round(100*q[4][-1],2))),time.time()-t,flush=True)
    print('own-row check: account rebuilt from half book + rest exact; mean rest/yr',36500*REST.mean(),'book/yr',36500*GD.mean(),'std ratio',(.5*GD).std()/r0.std()); Z=[]
    for b in'AB':
        fit(b); print(b,'fit',time.time()-t,flush=True)
        for k in KI:
            for s in range(300):
                L,D_,rest,ci,pts=world_(b,k,52000+s); z=learn(L); y=.5*(D_[0]-D_[1]*D_[2])+rest; F=z[2][:,ci]
                x=y+.5*lab.aw.follow(z[1],*D_); X=L[4][:,ci]; tr=y+.5*lab.aw.follow(np.where(X&(pts>0),.5,np.where(X&(pts<0),1.15,1.)),*D_); h=n//2; ff=lambda r:fall(r+.02/365)
                pr=[e for e in z[3] if e[2]==3]; Z.append(dict(b=b,k=k,s=s,ret=36500*y.mean(),fall=ff(y),fallL=ff(x),fallT=ff(tr),gain=eqs(x,y),truth=eqs(tr,y),g1=eqs(x[:h],y[:h]),g2=eqs(x[h:],y[h:]),use10=F[h-1]>=.249,months=12*lab.below(F,h) if k=='reversing' and F[h-1]>=.249 else np.nan,proved=len(pr)>0,cut=((z[1]<1)&(D_[1]>0)).sum()/(D_[1]>0).sum()))
            print(b,k,time.time()-t,flush=True)
    Z=pd.DataFrame(Z); Z.to_pickle('/tmp/fu_learn_q1.pkl'); G=Z.groupby(['b','k'],sort=False); T=G.agg(ret=('ret','mean'),fall=('fall','median'),fallL=('fallL','median'),fallT=('fallT','median'),gain=('gain','mean'),err=('gain','sem'),sd=('gain','std'),truth=('truth','mean'),first10=('g1','mean'),last10=('g2','mean'),use10=('use10','mean'),months=('months','median'),proved=('proved','mean'),cut=('cut','mean')); print(T.round(3).to_string()); T.round(3).to_csv(ME+'out/q1_worlds.csv')
