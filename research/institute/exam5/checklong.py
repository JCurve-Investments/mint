"""python3 -B checklong.py <histories a world, multiple of 3>: checks of the ten-year bank. Version 6 is run for finiteness only; pass or fail is all that is printed about it."""
import sys,time; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/exam5'); import exam5long as E; sys.path[:0]=['/home/user/mint/research/preserve','/home/user/mint/research/playground','/home/user/mint/research/playground/exam','/home/user/mint/research/academy']
import numpy as np,pandas as pd; from rules2 import one3; from gen import DT,S0,N3,CAL
import rules2; assert N3==3640 and len(rules2.eng.DAYS)==DT
def vr(y,k): c=np.r_[0,np.cumsum(y-y.mean())]; return np.mean((c[k:]-c[:-k])**2)/(k*y.var())
n=int(sys.argv[1]); E.make_long('L1',0); E.make_long('L1',1); E.make_long('L1',2); O=[]; bad=[]; ok=lambda c,t:None if c else bad.append(t); F=('p','H','L','g','ir','fund','kd','km','res','glow'); T=[]; keep={}; deep=tot=0; ch={}
for w in E.WORLDS:
    q=[]
    for h in range(n):
        t=time.time(); M,x=E.make_long(w,h); T.append(time.time()-t); p=M.p; k=x['truth']['strength']
        ok(len(p)==24*DT+1 and all(np.isfinite(np.asarray(getattr(M,a),float)).all() for a in F) and (p>0).all() and (M.g>0).all() and np.isfinite(x['fund']).all() and len(k)==DT,(w,h,'finite')); ok((M.H>=np.maximum(p[1:],p[:-1])*(1-1e-9)).all() and (M.L<=np.minimum(p[1:],p[:-1])*(1+1e-9)).all() and (M.L>0).all(),(w,h,'high low')); ok((M.km<=M.kd+1e-12).all(),(w,h,'marks'))
        G=np.diff(np.log(M.g.reindex(CAL).ffill().bfill().values))[S0:]; d=np.diff(np.log(p[::24])); y=d[S0:]
        if h<4: Q,z=E.make_long(w,h); ok(all(np.array_equal(getattr(M,a),getattr(Q,a)) for a in F) and z['truth']['change']==x['truth']['change'],(w,h,'repeat')); keep[w,h]=(y[1:],G)
        if h<6: r=one3(M,x,'6',{},{})[0]; ok(np.isfinite(r).all() and len(r)==DT,(w,h,'engine finite')); del r
        ch.setdefault(w,[]).append(x['truth']['change']); s=k[S0:]; hi=s>=.75; lo=s<=.25; f=lambda m,j:vr(y[m],j) if m.sum()>300 else np.nan; i=np.arange(S0,DT); c=np.r_[0,np.cumsum(d)]; on=c[i]>c[i-30]; deep+=(y<np.log(.5)).sum(); tot+=len(y); a=G[G!=0]
        q.append({'pace %/y log':y.mean()*36500,'swing %':y.std()*1910,'first year swing':y[:365].std()*1910,'last year swing':y[-365:].std()*1910,'kurtosis':((y-y.mean())**4).mean()/y.var()**2-3,'worst day %':100*np.expm1(y.min()),'entries a year':(on[1:]&~on[:-1]).sum()/10,'VR30 all':vr(y,30),'VR30 strong':f(hi,30),'VR30 weak':f(lo,30),'mean strength':s.mean(),'gold pace':G.mean()*36500,'gold swing %':a.std()*252**.5*100,'gold VR21':vr(a,21),'gold VR63':vr(a,63)})
    O.append(pd.DataFrame(q).median().to_frame(w).T)
for z in(0,1): X=np.corrcoef([v[z] for v in keep.values()]); np.fill_diagonal(X,0); ok(np.abs(X).max()<.25,('shared path',z,np.abs(X).max()))
pd.set_option('display.width',260,'display.max_columns',40); print(pd.concat(O).round(2).to_string()); print('spread of the first change day, quantiles 0,25,50,75,100 %:',{w:np.percentile([c[0] for c in v],[0,25,50,75,100]).astype(int).tolist() for w,v in ch.items() if v[0]}); print(f'days {tot}, below -50%: {deep}; ms a history mean {1000*np.mean(T):.0f} slowest {1000*max(T):.0f}'); print('FAILED' if bad else 'ALL PASSED',bad[:12])
