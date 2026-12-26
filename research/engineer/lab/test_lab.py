"""Checks of the laboratory: python3 -B test_lab.py"""
from lab import *
def ok(n,c): print('ok  ' if c else 'FAIL',n); assert c,n
# 1 my runner equals the finished program on the real world
calendar(RD); M=NS(**vars(REAL)); O=candidates(M,only=SIX); P=cand.past(M,only=SIX); ok('real past equal to round4/final (largest daily gap %.1e)'%max(np.abs(O[c].r-P[c].r.values).max() for c in SIX),all(np.abs(O[c].r-P[c].r.values).max()<1e-12 for c in SIX)); calendar(CAL)
# 2 block days carry their own crash income and swing
o=gen1(np.random.default_rng(5)); ok('blocks keep weekdays',(RD[o.ix].weekday.values==np.arange(LT)%7).all()); ok('crash income travels with its hours',np.allclose(o.kd,REAL.kd[o.ix]) and np.allclose(o.r,hR[o.ix])); ok('nothing after June 2025',RD[-1]<T('2025-07-01'))
# 3 same seed, same history; warm-up the same in every world but noedge
for g in(1,2):
    a=make('neutral',g,3)[0]
    for w in WORLDS:
        b,x=make(w,g,3); M=finish(b,x); same=np.allclose(a.r[:W0],b.r[:W0]); ok(f'{w} G{g}: shape, prices, warm-up',len(M.p)==24*DT+1 and np.isfinite(M.p).all() and (M.H>=np.maximum(M.p[1:],M.p[:-1])-1e-9).all() and (M.L<=np.minimum(M.p[1:],M.p[:-1])+1e-9).all() and (same or w.startswith('noedge')) and (M.kd>-1).all() and (M.g>0).all())
# 4 targets are met
e=lambda w,g:(lambda o:np.exp(o.r[W0:].sum()))(make(w,g,4)[0]); f=lambda w:(lambda o:np.exp(o.r[W0:W0+728].sum()))(make(w,1,4)[0])
ok('bull x5, bear -75%, sideways 0, joint -60%',abs(e('bull',1)-5)<1e-6 and abs(f('bear')-.25)<1e-6 and abs(e('sideways',2)-1)<1e-6 and abs(f('joint')-.4)<1e-6)
# 5 no edge: expected move of a day is the T-bill rate; a rule cannot see later prices
m=np.array([np.expm1(q.r[W0:].sum(1)).mean()-q.ir[W0:].mean() for q in(make('noedge',g,h)[0] for g in(1,2) for h in range(100))]).reshape(2,100); t=m.mean(1)/(m.std(1)/10); print('   no-edge daily drift over T-bills, in errors',t.round(1)); ok('no edge: drift within 3 errors of zero',(np.abs(t)<3).all())
A,M,x=one('neutral',1,2,only=['2','5','6','3','1']); Q=NS(**vars(M)); c=900; Q.p=M.p.copy(); Q.p[24*c+1:]*=1.4; Q.H=M.H.copy(); Q.L=M.L.copy(); Q.H[24*c:]*=1.4; Q.L[24*c:]*=1.4; Q.L[24*c]=M.L[24*c]; B=candidates(Q,x,['2','5','6','3','1']); ok('later prices move no earlier return',all(np.allclose(A[k].r[:c-1],B[k].r[:c-1]) for k in A))
# 6 repair A changes nothing where no short is closed
A,M,x=one('neutral',1,5,only=['2','2A','6','6A']); ok('repair A is silent without a closing',all(np.array_equal(A[a].r,A[b].r) for a,b in(('2','2A'),('6','6A'))))
