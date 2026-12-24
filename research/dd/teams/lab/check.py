import sys;sys.path.insert(0,"/home/user/mint/research/dd/teams/lab")
import lab;from lab import *
import dataclasses
m=0
for c in WORLDS:
  M=world(c,1000003);w=mint(M);m=max(m,abs(_acc_(M,w)-account(M,w)).max()) if False else max(m,float(abs(lab._acc(M,w,np.ones(N))-account(M,w)).max()),float(abs(lab._acc(M,w,np.ones(N)*3)-account(M,w,3.)).max()))
R=dd.real();w=mint(R);m=max(m,float(abs(lab._acc(R,w,np.ones(R.n))-account(R,w)).max()));print("wrapper max diff",m)
for c in ("0 base","9 illiquid","10 adverse funding"):
  q=[(lambda M,x:(100*cagr(x),100*mdd(x),M.stress.mean(),M.fund.mean()))(M,acct(M,mint(M)).values) for M in (world(c,1000000+i) for i in range(100))];print(c,np.median(q,0).round(3))
z=[]
for i in range(300):
  M=world("11 no edge",1000000+i);r=rf(M).values;z.append([36500*(acct(M,c,k).values-r).mean() for c in (mint(M),dict(wb=np.zeros(4*N),wg=np.zeros(N)),dict(wb=np.full(4*N,.5),wg=np.full(N,.5))) for k in (0.,1.)])
z=np.array(z);print("no edge: mint cost0,cost1; empty; half",z.mean(0).round(2),(z.std(0)/300**.5).round(2))
t=time.time()
for i in range(20):M=world("0 base",i)
t1=time.time()
for i in range(20):w=mint(M)
t2=time.time()
for i in range(20):acct(M,w)
print("gen,mint,acct ms",(t1-t)*50,(t2-t1)*50,(time.time()-t2)*50)
