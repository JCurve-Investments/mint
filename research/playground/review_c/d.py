"""Reviewer: versions 2,3,4,6 with F1, C2, shield: fresh histories of the study's worlds (seeds 15001) and of the exam (histories 2000+), and the real past. Study engine, own summary, cash and shares from the ledger."""
import sys,time,pickle; sys.path[:0]=['/home/user/mint/research/playground','/home/user/exam']; sys.dont_write_bytecode=True
from train import *
import rules,run
G_COL={k:eng.COL.index(k) for k in eng.COL}; LAST={}
def spy(*a,**k): L=ledger(*a,**k); LAST['L']=L; return L
rules.ledger=spy
F1=dict(F1=1.); C2=dict(C2=5.); N={}
for v in '2346':
    N[v]=(v,{}); N[v+' F1']=(v,F1); N[v+' shield']=(v,F1|C2)
    if v!='2': N[v+' C2']=(v,C2)
N|={'6 btc':('6',dict(nog=True)),'6 btc shield':('6',dict(nog=True)|F1|C2),'6 gold':('6',dict(nob=True)),'6 gold shield':('6',dict(nob=True)|F1|C2)}
def ex(M,x,c,v,s):
    LAST.clear(); r,w,e=one2(M,x,v,s,c); q=dict(use=100*w[S0:].mean()/2)
    if 'L' in LAST: L=LAST['L'][S0:]; E=L[:,CI]; q['cash']=100*((L[:,CQ]+np.minimum(L[:,CD],0))/E).min(); I=rules._in2(M,x,VER[v]|s,c); g=I.wg[S0:]; b=w[S0:]*50; q['gold']=100*np.minimum(g,1)[:len(b)].mean()*.5; q['gshare']=100*(g.mean()*.5)/max(g.mean()*.5+b.mean()/100,1e-9)
    return r,q
if __name__=='__main__':
    kind,n,p,k=sys.argv[1],int(sys.argv[2]),0,1; O=[]; t0=time.time()
    if kind=='exam': import exam; L=list(exam.WORLDS); mk=lambda w,h:exam.make(w,h+2000); fam=lambda w:exam.WORLDS[w]['family']
    else: L=WORLDS; mk=lambda w,h:make(w,h,15001,1.); fam=lambda w:FAM[w]
    for w in L:
        for h in range(n):
            M,x=mk(w,h); c={}; f=M.ir[S0:]; B={}
            for nm,(v,s) in N.items():
                r,q=ex(M,x,c,v,s); y=r[S0:]; b='6 btc' if nm.startswith('6 btc') else '6 gold' if nm.startswith('6 gold') else v; B.setdefault(b,y); z=B[b]; a=(z-f).std()/max((y-f).std(),1e-12); O.append(dict(family=fam(w),world=w,h=h,name=nm,ret=cagr(y),fall=fall(y),eq=cagr(scaled(y,f,a))-cagr(z),es=fall(scaled(y,f,a))-fall(z),noloan=(cagr(y)-cagr(scaled(z,f,1/a))) if a>1 else cagr(scaled(y,f,a))-cagr(z))|q)
    pd.DataFrame(O).to_pickle(f'/tmp/pg_revc_d_{kind}.pkl'); print(kind,len(L),'worlds',round(time.time()-t0),'s')
