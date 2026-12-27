"""python3 -B test_bank.py [n]: price facts of every world and the tests. The candidates run once per world only to see that nothing breaks; their results are not printed."""
import sys,time; from bank import *; import lab
n=int(sys.argv[1]) if len(sys.argv)>1 else 40; assert len(WORLDS)==len(set(WORLDS))
make('neutral',0); [make(w,0) for w in WORLDS[:3]]; REAL_ND=eng.ND; rows={}; ALL=[]
for w in WORLDS:
    t0=time.time(); Q=[make(w,h) for h in range(n)]; ms=1000*(time.time()-t0)/n; ALL.append(ms); q=[]
    for h,(M,x) in enumerate(Q):
        assert len(M.p)==24*DT+1 and len(M.H)==len(M.L)==24*DT and len(M.g)<LT and M.g.index[-1]<pd.Timestamp('2025-07-01')
        for k in('ir','fund','kd','km','sh','res','cat','glow'): v=getattr(M,k); assert v.shape==(DT,) and np.isfinite(v).all(),(w,k)
        assert np.isfinite(M.p).all() and np.isfinite(M.H).all() and np.isfinite(M.L).all() and np.isfinite(M.g.values).all() and (M.p>0).all() and (M.g>0).all() and (M.L>0).all()
        assert (M.H>=np.maximum(M.p[1:],M.p[:-1])).all() and (M.L<=np.minimum(M.p[1:],M.p[:-1])).all() and (M.km<=0).all() and (M.kd>=M.km-1e-12).all() and (M.kd>-1).all()
        d=np.diff(np.log(M.p[24*S0::24])); c=np.r_[0,np.cumsum(d)]; g=M.g.reindex(CAL).ffill().bfill().values[S0-1:]; dg=np.diff(np.log(g)); W_=np.arange(N)//7
        q.append(dict(end=np.exp(c[-1]),fall=100*(1-np.exp((c-np.maximum.accumulate(c)).min())),top=np.exp(c.max()),swing=100*d.std()*365**.5,worst=100*np.expm1(d.min()),best=100*np.expm1(d.max()),worst10=100*np.expm1((c[10:]-c[:-10]).min()),gold=100*np.log(g[-1]/g[0])/3,link=np.corrcoef(np.bincount(W_,d),np.bincount(W_,dg))[0,1],fund=100*M.fund[S0:].mean(),crashinc=10*M.kd[S0:].sum()/3,crashday=10*M.kd[S0:].min(),hi_lo=np.exp(np.max(M.H/M.L)-1)))
    M,x=Q[0]; M2,_=make(w,0); assert (M.p==M2.p).all() and (M.kd==M2.kd).all() and (M.g.values==M2.g.values).all() and (M.fund==M2.fund).all(); assert not (make(w,1)[0].p==M.p).all()
    z=pd.DataFrame(q); rows[w]=z.median().to_dict()|dict(crashmean=z.crashinc.mean(),end10=z.end.quantile(.1),end90=z.end.quantile(.9),ms=ms)
    if w in('crash','renewed_crash','parabola_bust','no_recovery'): assert (z.fall>40).all(),z.fall.min()
    if w=='crash': assert (z.worst10<-35).mean()>.95,z.worst10.max()
    if w=='falling_knives': assert z.crashinc.mean()<0
pd.set_option('display.width',250); print(pd.DataFrame(rows).T.round(2).to_string()); print('ms a history: mean %.1f, slowest world %.1f'%(np.mean(ALL),max(ALL)))
# smoke
for w in WORLDS:
    for h in range(4):
        M,x=make(w,h); O=lab.candidates(M,x,only=['2','3','5','6']); assert set(O)=={'2','3','5','6'}
        for c in O.values(): assert len(c.r)==DT and np.isfinite(c.r).all() and (c.r>-1).all(),(w,h)
print('candidates run in all',len(WORLDS),'worlds')
# fair game: mean of simple daily gains over T-bills
for m in 'AB':
    a=[];g=[]; k=400
    for h in range(k):
        M,x=make('no_edge',h,m); a.append((np.expm1(np.diff(np.log(M.p[24*S0::24])))-M.ir[S0:]).mean()); i=M.g.index.get_indexer(CAL[S0:]); i=i[i>0]; v=M.g.values; q=v[i]/v[i-1]-1; g.append(q.sum()/N-M.ir[S0:].mean())
    for nm,v in(('Bitcoin',a),('gold',g)): v=np.array(v)*36500; t=v.mean()/(v.std(ddof=1)/k**.5); print('no edge',m,nm,'%.2f%% a year, t %.2f'%(v.mean(),t)); assert abs(t)<3
print('ALL TESTS PASSED')
