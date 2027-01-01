"""choices on TRAIN only: learnt to 2010, compared 2011-16; f: start mix to 2008, scored 2009-16"""
from run import *
import time
P,K,S,C,M,F=pickle.load(open('/tmp/arch3.pkl','rb')); TR={m:P[m][:'2016-12-31'] for m in P if S[m]=='A'}; TR={m:D for m,D in TR.items() if len(D)>500}
def go(nm,SET,sp='2010-12-31',a='2011',**k):
    t=time.time(); L=Learner(nm,TR,K,SET); R,I,_=panel(L,TR,K,T(sp),T(a),T('2017'),**k); m,e,s,g=summ(R); st=summ(R,'still'); sm=summ(R,'small'); lab='' if k.get('learn',True) else ' FROZEN'
    print(f'{nm:14s}{lab} {SET} gain {m:+.2f} ({e:.2f}) kinds {g.round(2).to_dict()} still {st[0]:+.2f} ({st[1]:.2f}) small {sm[0]:+.2f} | low {I.low.min():.3f} fall {I.fall.median():.2f} corr {I["corr"].mean():.2f} size {I["size"].mean():.2f} {time.time()-t:.0f}s',flush=True); return L
if __name__=='__main__':
    L=None
    for pull in(np.inf,10.,1.,.1):
        L0=L; L=go('a POLICY',dict(pull=pull))
        if pull==np.inf: print('   t:',L.at(T('2010-12-31'))[0].round(3),L.at(T('2015-12-31'))[0].round(3))
    go('a POLICY',dict(pull=np.inf),learn=False)
    for pull in(np.inf,10.,1.,.1):
        L=go('e STATE',dict(pull=pull))
        if pull==np.inf: print('   t:',L.at(T('2010-12-31'))[0].round(3),L.at(T('2015-12-31'))[0].round(3))
    go('e STATE',dict(pull=np.inf),learn=False)
    L=go('b BAYES',{}); o=L.at(T('2010-12-31')); print('   common',[(x,round(w,3)) for x,w in sorted(o.g,key=lambda z:-z[1])[:5]],'own',[(x,round(w,3)) for x,w in sorted(o.h,key=lambda z:-z[1])[:5]],'noise',round(o.rv,2),round(o.rc,2)); go('b BAYES',{},learn=False)
    for z in(0,1,1.64,2.33): L=go('c SELECT',dict(z=z)); print('   cells acting',len(L.at(T('2010-12-31'))),len(L.at(T('2015-12-31'))))
    go('c SELECT',dict(z=1.64),learn=False)
    for et in(2.,4.,8.):
        for ec in(4.,12.,24.): go('d SPECIALISTS',dict(eta=et,etac=ec))
    go('d SPECIALISTS',dict(eta=4.,etac=12.),learn=False)
    for a in(0,.0005,.002,.005,.01,.02):
        for b in((0,1/2500,1/750,1/250) if a else (0,)): L=go('f META',dict(a=a,b=b),'2008-12-31','2009')
    print('   start',L.at(T('2008-12-31')),L.at(T('2016-12-31')))
