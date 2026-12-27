"""Shield against smaller size at the same fall, with and without the 4 best and 4 worst histories. python3 -B trimmed.py"""
import sys; sys.path.insert(0,'/home/user/mint/research/playground/review_a')
from attack import *
Z=[]
for w in WORLDS_:
    R,F,_,_=study(lambda h:make(w,h),{'6':{},'shield':SH},200); a=cagr(R[:,0]); k=np.ones(200,bool); q=np.argsort(a); k[q[-4:]]=False; k[q[:4]]=False; z=samefall(R[k],F[k],1,0,None); y=samefall(R,F,1,0,None); Z.append((KIND[w],w,z)); print(w,'all %.2f (%.2f)  without 4 best and 4 worst %.2f (%.2f)'%(*y,*z),'best history a year',a.max().round(0),flush=True)
for g in((lambda k,w:k=='fair'),(lambda k,w:k!='fair' and w not in('book_hunter','decision_hour_pusher'))): v=[z for k,w,z in Z if g(k,w)]; print(np.mean([x[0] for x in v]).round(2),(sum(x[1]**2 for x in v)**.5/len(v)).round(2))
