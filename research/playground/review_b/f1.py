"""F1 against a plainly smaller MINT on the opened exam and the training bank; Bitcoin half + T-bills + crash dollars, own book. Gain over the smaller one at (a) same swing, no loan (b) same median fall; (c) usual ruler with loan."""
import sys; sys.path.insert(0,'/home/user/mint/research/playground'); sys.path.insert(0,'/home/user/mint/research/playground/review_b'); sys.path.insert(0,'/home/user/exam')
from pg import *; import exam; from v import *; import v as V_
n=int(sys.argv[1]); R=[]
L=[('exam',exam.WORLDS[w]['family'],w,lambda h,w=w:exam.make(w,h)) for w in exam.WORLDS]+[('train',FAM[w],w,lambda h,w=w:make(w,h)) for w in WORLDS]
for bank,fam,w,mk in L:
    A=[];B_=[];F=[];U=[]
    for h in range(n):
        M,x=mk(h); p=M.p[::6]; ir=np.asarray(M.ir); k=.1*np.asarray(M.kd)
        for O,f in((A,False),(B_,True)): W,vv=four(p,f1=f); O.append((ir+btc_excess(p,W,vv)[:len(ir)]+k)[S0:]); U.append((f,W[4*S0:].mean()))
        F.append(ir[S0:])
    a,b,f=map(np.array,(A,B_,F)); s=(b-f).std()/(a-f).std(); d=V_.cagr(b)-V_.cagr(f+s*(a-f)); qq=np.linspace(.3,1.1,81); fx=np.median(V_.fall(b)); fq=[np.median(V_.fall(f+q*(a-f))) for q in qq]; q=qq[int(np.argmin(np.abs(np.array(fq)-fx)))]; e=V_.cagr(b)-V_.cagr(f+q*(a-f)); l=V_.cagr(f+(b-f)/s-max(1/s-1,0)*.015/365)-V_.cagr(a)
    U=pd.DataFrame(U); u=U.groupby(0)[1].mean(); R.append(dict(bank=bank,family=fam,world=w,ret=V_.cagr(a).mean(),fall=np.median(V_.fall(a)),retF1=V_.cagr(b).mean(),fallF1=fx,swing=s,size_fall=q,use=u[True]/u[False],same_swing=d.mean(),same_fall=e.mean(),loan=l.mean(),err=d.std()/n**.5))
D=pd.DataFrame(R); D.to_csv('f1.csv',index=False,float_format='%.3f'); g=D.groupby(['bank','family']); T=g.mean(numeric_only=True); T['worlderr']=g.same_swing.std()/g.size()**.5; T['worlderr_fall']=g.same_fall.std()/g.size()**.5; print(T.round(2).to_string()); print(D[D.family.str.contains('false|side',case=False)].round(2).to_string())
