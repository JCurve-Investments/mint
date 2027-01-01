"""choices on TRAIN only: learnt to 2010, compared 2011-16; f: start mix to 2008, scored 2009-16"""
from run import *
import time
P,K,S,C,M,F=pickle.load(open('/tmp/arch3.pkl','rb')); TR={m:P[m][:'2016-12-31'] for m in P if S[m]=='A'}; TR={m:D for m,D in TR.items() if len(D)>500}
def go(nm,SET,sp='2010-12-31',a='2011',**k):
    t=time.time(); L=Learner(nm,TR,K,SET); R,I,_=panel(L,TR,K,T(sp),T(a),T('2017'),**k); m,e,s,g=summ(R); st=summ(R,'still'); sm=summ(R,'small'); lab='' if k.get('learn',True) else ' FROZEN'
    print(f'{nm:14s}{lab} {SET} gain {m:+.2f} ({e:.2f}) kinds {g.round(2).to_dict()} still {st[0]:+.2f} ({st[1]:.2f}) small {sm[0]:+.2f} | low {I.low.min():.3f} fall {I.fall.median():.2f} corr {I["corr"].mean():.2f} size {I["size"].mean():.2f} {time.time()-t:.0f}s',flush=True); return L
if __name__=='__main__':
    go('b BAYES',{}); go('b BAYES',{},learn=False); go('c SELECT',dict(z=1.64)); go('a POLICY',dict(pull=np.inf)); go('d SPECIALISTS',dict(eta=4.,etac=12.)); go('e STATE',dict(pull=.1)); go('f META',dict(a=0,b=0),'2008-12-31','2009')
