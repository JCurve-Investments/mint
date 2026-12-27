"""2: ceiling with real-sized lessons: all four situations carry a lasting lesson at once, sizes drawn from Normal(0, spread). Perfect learner knows every size from day 1 and picks the best cut after costs."""
from two import *
lab.ready(); PD=P1|dict(dl=1); R=[]
def plant(r1,r6,k,p):
    X=r6[4][:,k]; w=r6[1]; inn=w*X; per=-2/100/365/max(inn.mean(),1e-9); d=np.where(X,per,-per*inn.sum()/max((w-inn).sum(),1e-9))*p; r1[0]=r1[0]+r1[1]*d; r6[0]=r6[0]+w*d
for b in 'ABC':
    for tau in (.15,.6,2.3,5.):
        for s in range(30000,30000+int(sys.argv[1])):
            r1,r6,h,*_=world(b,'none',s); z=np.random.default_rng([s,5]).standard_normal(4)*tau; g,w,f,u=r6[:4]; ge=g-w*f; A=ge.sum()/(ge**2).sum(); base=ge.copy()
            for k in range(4):
                if (w*r6[4][:,k]).sum()>.03*w.sum(): plant(r1,r6,k,z[k])
                else: z[k]=0
            g=r6[0]; ge=g-w*f; m=np.ones(n)
            for k in range(4):
                X=r6[4][:,k]; best_at=100*A*((.5*base*X)**2).sum()/20; c=-100*aw.follow(np.where(X,.5,1.),w*f,w,f,u).sum()/20      # yearly cost of the full cut: a flat book pays only for changes
                v=[(a*z[k]-abs(a)*c-.5*a*a*best_at,a) for a in (-.3,-.15,0,.25,.5,.75,1.)]; m-=.5*max(v)[1]*X
            m=np.clip(m,.5,1.15); R.append(dict(b=b,spread=tau,perfect=eq(lay(r6,m),ge),D=eq(lay(r6,soft2.run(r1,**PD)[1]),ge),today=eq(lay(r6,jl0.run(r1)[1]),ge)))
D=pd.DataFrame(R); T=D.groupby(['spread','b']).agg(['mean','sem']); print(T.round(2).to_string()); a=D.groupby('spread')[['perfect','D','today']].mean()/2; print('points of the ACCOUNT, mean of A, B, C'); print(a.round(3).to_string()); T.round(3).to_csv(H2+'/out/real_sized.csv')
