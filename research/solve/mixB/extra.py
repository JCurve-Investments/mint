from sim import *
def des(**k):
    d=dict(zip(('m','wi','wp','cap','a','b','d','cost'),(.5,.15,.25,.4,PAY['I'],PAY['P'],PAY['B'],0.)));d.update(k);return tuple(d.values())
fs=[.4,.6,.8,.9,1.,1.1,1.2,1.3,1.4,1.5]; ai=[.012,.02,.03,.04,.05]; rb=[.31,.4,.5,.6]
def be(x,y,mark):
    """first x at which y falls to mark"""
    for i in range(1,len(x)):
        if y[i]<=mark<y[i-1]: return round(x[i-1]+(y[i-1]-mark)/(y[i-1]-y[i])*(x[i]-x[i-1]),3)
    return 'below %s'%x[0] if y[0]<=mark else 'above %s'%x[-1]
def either(x,c,k): 
    z=[min(r[k]/10,r[k+1]/3) for r in c]; return be(x,[q if q>-1 else q for q in z],-1)
for w in (1,2):
  for pl in (1.14,1.10):
    W=World(world=w,plan=pl)
    D=[des(a=PAY['I']*f,b=PAY['P']*f,d=PAY['B']*f) for f in fs]+[des(a=a) for a in ai]+[des(d=r*.049) for r in rb]
    o=W.run(D);C=[compare(W.grid,x)[0] for x in o];Rw=[reward(x)[2] for x in o]
    k1,k2,k3=C[:len(fs)],C[len(fs):len(fs)+len(ai)],C[len(fs)+len(ai):]
    print('world',w,'plan',pl)
    for j,n in ((0,'median'),(5,'average')):
        print(' ',n,'pay factor for: fall',be(fs,[c[j] for c in k1],-10),'years',be(fs,[c[j+1] for c in k1],-3),'either',either(fs,k1,j),
         '| bonds pay alone, either',either(ai,k2,j),'| month-end reward alone, either',either(rb,k3,j))
    print('  factor for reward .35',be(fs,[-r for r in Rw[:len(fs)]],-.35),'; ILS pay for .35',be(ai,[-r for r in Rw[len(fs):len(fs)+len(ai)]],-.35),'; month-end reward for .35',be(rb,[-r for r in Rw[len(fs)+len(ai):]],-.35))
    if w==1 and pl==1.14:
        ms=k1[4][2];X=[gen(1000+s,2000,*W.args) for s in range(3)]
        d=[ev(*x,ms,0.,0.,0.,0.,0.,0.,0.,ML)[:3] for x in X];g3=W.grid[:3];c3=compare(g3,d)[0];print('  direct check of interpolation at size',round(ms,3),'fall/years error',np.round(c3[:3],3))
        nt=reward([ev(x[0],x[1],np.where(x[2]<-.025,0,x[2]).astype(np.float32),np.where(x[3]<-.005,0,x[3]).astype(np.float32),np.where(x[4]<-.035,0,x[4]).astype(np.float32),.5,.15,.25,.4,(.012+0)/365,.0053/365,.0152/36,0.,ML) for x in X]);print('  reward without tails (approx.)',np.round(nt,4))
# cause: same pay, one thing taken away (14%)
@njit
def cut(A,t):
    n,T=A.shape;B=A.copy();s=0.
    for h in range(n):
        for d in range(T):
            if A[h,d]<t: B[h,d]=0;s-=A[h,d]
    return B,s/(n*10)
for w in (1,2):
    W=World(world=w,plan=1.14);r=W.rare;G=[];A=[];Bq=[]
    for s in range(5):
        x=gen(1000+s+(500 if w==2 else 0),2000,*W.args);G.append([ev(*x,m,0.,0.,0.,0.,0.,0.,0.,ML)[:3] for m in GR])
        I,l=cut(x[2],-.025);f=lambda I,l:ev(x[0],x[1],I,x[3],x[4],.5,.15,.25,.4,(PAY['I']+l)/365,(PAY['P']+r[1])/365,(PAY['B']+r[2])/36,0.,ML)
        A.append(f(I,r[0]-l));Bq.append(f(x[2],r[0]))
    for n,d in (('as planned',Bq),('no storms, same average pay',A)):
        c,e,q=compare(G,d);print('world',w,n,np.round(c[[0,1,5,6]],2),'reward',round(reward(d)[2],3))
