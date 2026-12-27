"""python3 -B test_exam.py [histories a world]"""
import sys,time; sys.dont_write_bytecode=True
from stats import *; import exam,run; from gen import S0,DT
n=int(sys.argv[1]) if len(sys.argv)>1 else 40; bad=[]; ok=lambda c,t:None if c else bad.append(t)
fams={}; [fams.setdefault(v['family'],[]).append(k) for k,v in exam.WORLDS.items()]; ok(set(fams)=={'false_breakouts','recovery','crash','sideways','combined','ordinary'},'families')
exam.make('plain',0); T=0; first={}
print(f"{'world':20}{'leg spread':>11}{'next-leg link':>14}{'peak':>6}{'worst day, mildest':>20}{'v6 %':>7}")
for w,i in exam.WORLDS.items():
    L=[];A=[];S=[];W=[];V=[]
    for h in range(n):
        t=time.time(); M,x=exam.make(w,h); T+=time.time()-t; p=M.p
        ok(len(p)==24*DT+1 and len(M.H)==24*DT and len(M.g)==exam.SES.sum() and exam.CAL[0].weekday()==0,(w,h,'shape'))
        ok(all(np.isfinite(getattr(M,k)).all() for k in('p','H','L','g','ir','fund','kd','km','res','glow')) and (p>0).all(),(w,h,'finite'))
        ok((M.H>=np.maximum(p[1:],p[:-1])-1e-9).all() and (M.L<=np.minimum(p[1:],p[:-1])+1e-9).all() and (M.L>0).all(),(w,h,'high/low')); ok((M.km<=M.kd+1e-12).all() and (M.km>=-1).all(),(w,h,'crash marks'))
        if h<5:
            N_=exam.make(w,h); ok(all(np.array_equal(getattr(M,k),getattr(N_[0],k)) for k in('p','H','L','g','fund','kd')) and x['ev']==N_[1]['ev'],(w,h,'repeatable')); first[w,h]=p[24*S0+24:]
        r,e=run.one(M,x,'6',{},{}); ok(np.isfinite(r).all() and len(r)==DT and r.min()>-1,(w,h,'engine')); V.append(base.cagr(r[S0:]))
        c=np.log(p[::24])[S0:]; d=np.diff(c); W.append(np.expm1(d.min())); q=np.abs(zig(c,5*d.std())); L+=list(q[1:]); A+=list(zip(q[1:-1],q[2:])); s=np.where(c[30:]>c[:-30],1.,-1.); f=np.abs(np.fft.rfft(s-s.mean(),1024))**2; S.append(f/f.sum())
    L=np.array(L); cv=L.std()/L.mean(); A=np.array(A); lk=np.corrcoef(np.log(A+1).T)[0,1]; S=np.mean(S,0)[3:60]; sm=np.convolve(np.pad(S,4,'edge'),np.ones(9)/9,'valid'); pk=(S/sm).max(); f=i['family']
    ok(cv>.5,(w,'regular legs',cv)); ok(pk<2.2,(w,'periodic',pk)); ok(abs(lk)<.35,(w,'next leg can be told',lk)); ok(f!='crash' or max(W)<=-.395,(w,'crash day',max(W)))
    print(f'{w:20}{cv:11.2f}{lk:14.2f}{pk:6.2f}{100*max(W):20.1f}{np.mean(V):7.1f}')
ok(all(abs(np.corrcoef(np.diff(np.log(first['plain',h][::24])),np.diff(np.log(first[w,h][::24])))[0,1])<.25 for w in exam.WORLDS if w!='plain' for h in range(5)),'worlds share a path')
# fairness: simple move of the next six hours, by what the past says
for w in('fair_walk','fair_lopsided'):
    U=[]; D=[]; C=[]
    for h in range(300):
        p=exam.make(w,h)[0].p[::6]; j=np.arange(4*S0,len(p)-1); m=(p[j+1]/p[j]-1)*1460*100; on=p[j]>p[j-120]; pr=p[j-1]>p[j-121]; cs=np.cumsum(on&~pr); near=cs-np.r_[np.zeros(20),cs[:-20]]>0; U.append(m[on].sum()/len(m)); D.append(m[~on].sum()/len(m)); C.append(m[near].sum()/len(m))
    z=[np.mean(q)/(np.std(q)/300**.5) for q in(U,D,C)]; print(w,'pace on, off, within 5 days of a breakout, in errors',np.round(z,1)); ok(max(map(abs,z))<3.3,(w,'unfair',z))
# great trends right after series of failures
k=0
for h in range(60):
    c=np.log(exam.make('false_then_great',h)[0].p[::24]); on=c[30:]>c[:-30]; c=c[30:]; e=np.flatnonzero(on[1:]&~on[:-1])+1; e=e[e>S0-30]; g=[c[min(j+120,len(c)-1)]-c[j] for j in e]
    for a in range(3,len(e)): k+=g[a]>np.log(1.6) and all(c[min(e[b]+15,e[b+1])]-c[e[b]]<.04 for b in range(a-3,a))
print('false_then_great: climbs of 60% in 120 days straight after three failed breakouts, in 60 histories:',k); ok(k>=20,('great trends',k))
print('ms a history',round(1000*T/n/len(exam.WORLDS),1)); print('worlds',{k:len(v) for k,v in fams.items()}); print('FAILED' if bad else 'ALL PASSED',bad[:20]); sys.exit(bool(bad))
