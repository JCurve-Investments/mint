from rows import *; import time; T0=time.time()
ND=24; W0A=w0.copy(); vv=v0; U=np.minimum(.4/(vv*365**.5),1.); h5=n0//5; mv=P[1:]/P[:-1]-1; day=np.arange(n0)
def scaled_to(x,c,f):
    a,b=.001,40.
    for _ in range(45): k=(a+b)/2; a,b=(k,b) if fall(c+k*(x-c))<f else (a,k)
    return cagr(scaled(x,c,k)),k
# next five days' move in units of its swing, less its mean while D2 holds / does not hold
B5=np.arange(0,n0-5,5); m5=np.array([P[i+5]/P[i]-1 for i in B5]); s5=np.r_[.04,vv.reshape(-1,4)[:-1,3]][B5]*5**.5; y=m5/s5; held=np.r_[0.,WD[:-1]][B5]>.001; use=RD[B5]>='2015-10-01'
z=y.copy()
for q in(True,False): j=(held==q); z[j]-=y[j&use].mean()
z/=z[use].std(); G=np.random.default_rng(77).standard_normal((ND,len(B5)))
on={a:win(a) for a in('2015-10-01','2020-01-01')}; F0={a:fall(r0[o]) for a,o in on.items()}; R0_={a:cagr(r0[o]) for a,o in on.items()}
def run_skill(r,a,form,e):
    s=r*z+(1-r*r)**.5*e; q=np.repeat(s,5); q=np.repeat(np.r_[q,np.zeros(n0-len(q))],4)
    w=np.clip(W0A*np.clip(1+a*q,0,2),0,.85) if form=='factor' else np.clip(W0A+a*q*U*.6,0,.85)
    return plug(Mr,C0,wb=w)[0]
if __name__=='__main__':
    RS=[0,.02,.04,.06,.08,.1,.15,.2,.3,.4,.6,.8,1.]; rows=[]
    for form in('factor','also buys'):
        for r in RS:
            for a in(.03,.06,.12,.25,.5,1.,2.):
                X_=[run_skill(r,a,form,e) for e in G]
                for w,o in on.items():
                    c=ir[o]; gs=[cagr(scaled(x[o],c,(r0[o]-c).std()/(x[o]-c).std()))-R0_[w] for x in X_]; gf=[scaled_to(x[o],c,F0[w])[0]-R0_[w] for x in X_]; one=[scaled_to(x[o],c,1.) for x in X_]
                    rows.append(dict(form=form,start=w[:4],r=r,a=a,swing=np.mean(gs),swing_e=np.std(gs)/ND**.5,fallg=np.mean(gf),fall_e=np.std(gf)/ND**.5,ret=np.mean([cagr(x[o]) for x in X_]),fall=np.median([fall(x[o]) for x in X_]),ret_at1=np.median([q[0] for q in one]),k_at1=np.median([q[1] for q in one])))
    D=pd.DataFrame(rows); D.round(3).to_csv(ME+'out/q3_skill.csv',index=False); pd.set_option('display.width',250,'display.max_rows',500,'display.max_columns',40)
    N=[]
    for (f,w),d in D.groupby(['form','start'],sort=False):
        for col in('swing','fallg'):
            b=d.groupby('r')[col].max(); b=b.cummax(); N.append(dict(form=f,start=w,ruler=dict(swing='equal swing',fallg='same fall')[col],at0=b.iloc[0],**{f'for +{t}':np.interp(t,b.values,b.index.values) for t in(0,1,3,5)}))
        i=d.loc[d.groupby('r').ret_at1.idxmax()]; print(f,w,'return at 1% fall by link',dict(zip(i.r,i.ret_at1.round(1))),'size',dict(zip(i.r,i.k_at1.round(2))))
        i=d.loc[d.groupby('r').fallg.idxmax()]; print('   gain at same fall by link',dict(zip(i.r,i.fallg.round(1))),'strength',dict(zip(i.r,i.a)))
    N=pd.DataFrame(N); print(N.round(3).to_string()); N.round(3).to_csv(ME+'out/q3_need.csv',index=False); print('D2',R0_,F0,'five-day spans',use.sum(),'link error by luck',1/use.sum()**.5,time.time()-T0,flush=True)
    for w,o in on.items(): print('D2 made smaller to 1% fall',w,scaled_to(r0[o],ir[o],1.),'without Bitcoin',[(cagr(x),fall(x)) for x in [plug(Mr,C0,wb=0*W0A)[0][o]]])
    # breakouts
    hd=(WD>.001)&(RD>='2015-10-01'); d=np.diff(np.r_[0,hd.astype(int),0]); E=list(zip(np.flatnonzero(d==1),np.flatnonzero(d==-1))); gn=np.array([(GD-WD*.03/365)[a:b].sum() for a,b in E]); L=gn<0; print('breakouts',len(E),'losers',L.mean(),'sum of losses, wins (points of the book)',100*gn[L].sum(),100*gn[~L].sum()); g=np.random.default_rng(5); UU=g.random((120,len(E))); rows=[]
    for p in(.5,.55,.6,.65,.7,.75,.8,.9,1.):
        for cut in(.5,1.):
            q=[]
            for u in UU:
                fl=np.where(L,u<p,u<1-p); f=np.ones(n0)
                for (a,b),k in zip(E,fl): f[a:b]=1-cut*k
                x=plug(Mr,C0,f)[0]; q.append([v for w,o in on.items() for v in(scaled_to(x[o],ir[o],F0[w])[0]-R0_[w],cagr(scaled(x[o],ir[o],(r0-ir)[o].std()/(x-ir)[o].std()))-R0_[w],scaled_to(x[o],ir[o],1.)[0])])
            q=np.mean(q,0); rows.append(dict(p=p,cut=cut,fall15=q[0],swing15=q[1],one15=q[2],fall20=q[3],swing20=q[4],one20=q[5]))
    H=pd.DataFrame(rows); print(H.round(2).to_string()); H.round(3).to_csv(ME+'out/q3_hits.csv',index=False)
    for c in('fall15','swing15','fall20','swing20'): b=H.groupby('p')[c].max().cummax(); print('hit rate needed',c,{t:round(float(np.interp(t,b.values,b.index.values)),3) for t in(1,3,5)},'top',round(b.iloc[-1],1))
    # measured: do P1-D's opinion and D2's own strength know the next five days, beyond the mean while held?
    q=learn(Q0); op=np.zeros(n0); op[IX]=q[1]-1; st=np.zeros(n0); st[30:]=(P[30:n0]/P[:n0-30]-1); st=np.r_[0,st[:-1]]/np.maximum(np.r_[.04,vv.reshape(-1,4)[:-1,3]]*30**.5,1e-9)
    y1=np.array([P[min(i+5,n0)]/P[i]-1 for i in range(n0)])/(np.r_[.04,vv.reshape(-1,4)[:-1,3]]*5**.5); o=(RD>='2016-07-01')&(np.r_[0,WD[:-1]]>.001)&(day<n0-5); 
    for nm,x in(('P1-D size',op),('strength',st)): a,b=x[o],y1[o]; ix=eng.cb(o.sum(),2000,L=91,seed=4); print('measured link',nm,np.corrcoef(a,b)[0,1],'err',np.nanstd([np.corrcoef(a[i],b[i])[0,1] for i in ix]))
    sz=np.r_[0,HD_[:-1]]
    for a0,a1 in(('2016-07-01','2025-07-01'),('2016-07-01','2020-01-01'),('2020-01-01','2025-07-01')):
        j=o&(RD>=a0)&(RD<a1); a,b,c=st[j],y1[j],sz[j]; A=np.c_[np.ones(j.sum()),c]; res=lambda v,i:v[i]-A[i]@np.linalg.lstsq(A[i],v[i],rcond=None)[0]; al=np.arange(j.sum()); f=lambda i:np.corrcoef(res(a,i),res(b,i))[0,1]; ix=eng.cb(j.sum(),1000,L=91,seed=4); print('strength',a0[:4],a1[:4],'plain',np.corrcoef(a,b)[0,1],'beyond the size D2 already takes',f(al),'err',np.std([f(i) for i in ix]))
    # theory: how good must a steady account be (yearly Sharpe) for today's return with a middle fall of 1% in the same time
    g=np.random.default_rng(6); days=on['2015-10-01'].sum(); Zz=g.standard_normal((200,days)); 
    for w,o in on.items():
        T=o.sum(); R=(R0_[w]-cagr(ir[o]))/100; S0_=((r0-ir)[o].mean()/(r0-ir)[o].std())*365**.5
        def mf(S): s=R/S/365**.5; x=np.cumsum(R/365+s*Zz[:,:T],1); x=np.c_[np.zeros(200),x]; return 100*np.median((np.maximum.accumulate(x,1)-x).max(1))
        a,b=.5,40.
        for _ in range(25): S=(a+b)/2; a,b=(S,b) if mf(S)>1 else (a,S)
        print('theory',w,'Sharpe now',S0_,'needed',S,'link of one five-day bet',((S*S-S0_**2)/73)**.5,'independent bets a year with link .02 / .05',(S*S-S0_**2)/.02**2,(S*S-S0_**2)/.05**2)
    print(time.time()-T0)
