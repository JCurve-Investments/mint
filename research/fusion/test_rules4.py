from rules4 import *; import pg
D=0; E=0
for w in ('ordinary_like_past','all_fall','weak_trend_failure','wrong_prices','sudden_v'):
    for h in range(4):
        M,x=pg.make(w,h,15001); c={}; c2={}
        for s3,s4 in ((dict(),dict(G=0.)),(dict(F1=1.,HD=1),{}),(dict(F1=1.,NS=1.),dict(G=1.,NS=1.)),(dict(brake=9.),dict(G=0.,brake=9.)),(dict(ma=False),dict(G=0.,ma=0.)),(dict(k=.6),None)):
            if s4 is None: continue
            a=one3(M,x,'6',s3,c)[0]; b,l,_=account(M,x,s4,c2); D=max(D,np.abs(a-b).max()); assert (l<=np.minimum(b,0)+1e-12).all()
        a=one3(M,x,'3',dict(ev=True,F1=1.,HD=1),c)[0]; b=account(M,x,dict(home=0.,frame=.6,res=.2),c2)[0]; E=max(E,np.abs(a-b).max())
print('largest daily difference: exchange form',D,' fund form in CORE frame',E)
calendar(RD); run.DT=len(RD); X=dict(mult=1.,late=0,bad=None,ev={},hurt=None); c={}
for n,s in (('X0',dict(G=0.)),('X1',{}),('core X0',dict(G=0.,home=0.,frame=.6,res=.2)),('core X1',dict(home=0.,frame=.6,res=.2))):
    r,l,e=account(REAL,X,s,c)
    for a in('2015-10-01','2020-01-01'): on=(RD>=a)&(RD<='2025-06-26'); t=tidy(r[on],l[on],REAL.ir[on],e); print(n,a,{k:round(v,2) for k,v in t.items()})
