"""python3 -B check.py <histories a world, multiple of 3> [world,..]: shape checks. Version 6 is run for finiteness only; nothing about it is printed but pass or fail."""
import sys,time; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/exam5','/home/user/mint/research/preserve','/home/user/mint/research/playground','/home/user/mint/research/playground/exam','/home/user/mint/research/academy']
from rules2 import one3; from stats import *; import exam5; from gen import S0,DT
if __name__=='__main__':
    n=int(sys.argv[1]); W=sys.argv[2].split(',') if len(sys.argv)>2 else list(exam5.WORLDS); exam5.make('o1',0); bad=[]; O=[]; T=0; tot=deep=over=0; keep={}; slowest=0; ok=lambda c,t:None if c else bad.append(t); F=('p','H','L','g','ir','fund','kd','km','res','glow')
    for h in(1,2): exam5.make('o1',h)
    for w in W:
        q=[]
        for h in range(n):
            t=time.time(); M,x=exam5.make(w,h); t=time.time()-t; T+=t; slowest=max(slowest,t); p=M.p
            ok(len(p)==24*DT+1 and all(np.isfinite(np.asarray(getattr(M,k),float)).all() for k in F) and (p>0).all() and (M.g>0).all(),(w,h,'finite')); ok(np.isfinite(x['fund']).all(),(w,h,'funding'))
            ok((M.H>=np.maximum(p[1:],p[:-1])*(1-1e-9)).all() and (M.L<=np.minimum(p[1:],p[:-1])*(1+1e-9)).all() and (M.L>0).all(),(w,h,'high low')); ok((M.km<=M.kd+1e-12).all() and (M.km>=-1).all(),(w,h,'marks'))
            if h<6: Q,y=exam5.make(w,h); ok(all(np.array_equal(getattr(M,k),getattr(Q,k)) for k in F) and np.array_equal(x['fund'],y['fund']),(w,h,'repeat')); keep[w,h]=(np.diff(np.log(p[::24]))[-1092:],np.diff(np.log(M.g.reindex(gen.CAL).ffill().bfill().values))[-1092:])
            if h<9: r=one3(M,x,'6',{},{})[0]; ok(np.isfinite(r).all() and len(r)==DT,(w,h,'engine finite')); del r
            d=np.diff(np.log(p[::24])); y=d[S0:]; c=np.r_[0,np.cumsum(y)]; b=d[S0-200:]; s=st(b,np.r_[0,np.diff(np.log(M.g.reindex(gen.CAL).ffill().bfill().values))][S0-200:],np.ones(len(b),bool)); L=np.abs(zig(c,5*y.std()))[1:]; tot+=len(y); deep+=(y<np.log(.6)).sum(); over+=(y<np.log(.5)).sum()
            q.append({'btc %/y':100*np.expm1(c[-1]/3),'btc fall %':100*(1-np.exp((c-np.maximum.accumulate(c)).min())),'swing %':s['swing %'],'worst day %':s['worst day %'],'best day %':s['best day %'],'VR30':s['variance ratio 30'],'leg p10':np.percentile(L,10) if len(L) else np.nan,'leg p50':np.median(L) if len(L) else np.nan,'leg p90':np.percentile(L,90) if len(L) else np.nan,'gold %/y':s['gold pace % (log)'],'gold link':s['weekly gold link'],'gold swing %':s['gold swing %']*(365/252)**.5,'funding %':100*x['fund'][S0:].mean(),'crash book %/y':M.kd[S0:].mean()*36500,'cost x':1. if x['hurt'] is None else x['hurt'][S0:].mean(),'late %':0. if x['bad'] is None else 100*x['bad'][S0:].mean()})
        a=pd.DataFrame(q); O.append(a.median().to_frame(w).T.assign(deepest=a['worst day %'].min()))
    for h in range(min(n,6)):
        for z in(0,1):
            if len(W)>1: X=np.corrcoef([keep[w,h][z] for w in W]); np.fill_diagonal(X,0); ok(np.abs(X).max()<.35,('shared path between worlds',h,z,np.abs(X).max()))
    for w in W:
        for z in(0,1): X=np.corrcoef([keep[w,h][z] for h in range(min(n,6))]); np.fill_diagonal(X,0); ok(np.abs(X).max()<.35,('shared path between histories',w,z,np.abs(X).max()))
    pd.set_option('display.width',330,'display.max_columns',60); print(pd.concat(O).to_string(float_format=lambda v:f'{v:.1f}')); print(f'days {tot}, days below -40%: {deep}, below -50%: {over}'); print('ms a history: mean',round(1000*T/n/len(W),1),'slowest',round(1000*slowest,1)); print('FAILED' if bad else 'ALL PASSED',bad[:12])
