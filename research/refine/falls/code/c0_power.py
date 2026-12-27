import os,sys; os.environ['E8_RAW']='/tmp/e8/raw'; sys.path.insert(0,"/home/user/mint/research/refine/bench"); from dd import *
M=real(); m=mint(M); W=M.books; w=np.arange(4*M.n)//4; s=M.days>=START
R=np.array([np.add.reduceat(.5*W[h]*M.r6,np.arange(0,4*M.n,4)) for h in range(4)])[:,s]; e=R-R.mean(0)
print('phase noise vol %/yr of one book (of account)',100*(e.var(1,ddof=0).mean()*4/3*365)**.5); v=(e.var(1).mean()*4/3*365)
d=(v*(1/4-1/24))**.5; print('expected vol of 4->24 difference',100*d,'se of mean over 9.75y',100*d/9.75**.5)
b=account(M,m); print(metrics(b,rf(M)))
