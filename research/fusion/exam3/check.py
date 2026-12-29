"""python3 -B check.py <histories a world> : unchanged versions 2, 3, 4, 6 only, plus shape checks. No candidate is run."""
import sys,time; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/preserve','/home/user/mint/research/playground','/home/user/mint/research/playground/exam','/home/user/mint/research/academy']
from rules2 import one3; from stats import *; import exam3; from gen import S0,DT
if __name__=='__main__':
    n=int(sys.argv[1]); W=sys.argv[2].split(',') if len(sys.argv)>2 else list(exam3.WORLDS); exam3.make('o1',0); bad=[]; O=[]; T=0; TR=0; first={}; ok=lambda c,t:None if c else bad.append(t); ne=[]
    for w in W:
        q=[]; V=[]; L=[]
        for h in range(n):
            t=time.time(); M,x=exam3.make(w,h); T+=time.time()-t; p=M.p
            ok(len(p)==24*DT+1 and all(np.isfinite(getattr(M,k)).all() for k in('p','H','L','g','ir','fund','kd','km','res','glow')) and (p>0).all() and (M.g>0).all(),(w,h,'finite')); ok((M.H>=np.maximum(p[1:],p[:-1])*(1-1e-9)).all() and (M.L<=np.minimum(p[1:],p[:-1])*(1+1e-9)).all() and (M.L>0).all(),(w,h,'high low')); ok((M.km<=M.kd+1e-12).all() and (M.km>=-1).all(),(w,h,'marks'))
            if h<4: Q=exam3.make(w,h)[0]; ok(all(np.array_equal(getattr(M,k),getattr(Q,k)) for k in('p','H','L','g','fund','kd','km')),(w,h,'repeat')); first[w,h]=np.diff(np.log(p[::24]))
            t=time.time(); c={}; r=[one3(M,x,v,{},c)[0] for v in '2346']; TR+=time.time()-t; ok(all(np.isfinite(z).all() and len(z)==DT and z.min()>-.6 for z in r),(w,h,'engine')); r=[z[S0:] for z in r]
            d=np.diff(np.log(p[::24])); g=M.g.reindex(gen.CAL).ffill().bfill().values; s=st(d[S0-200:],np.r_[0,np.diff(np.log(g))][S0-200:],np.ones(DT-S0+200,bool)); y=d[S0:]; cc=np.r_[0,np.cumsum(y)]
            L+=list(np.abs(zig(cc,5*y.std()))[1:]); wb=one3(M,x,'6',{},c)[1]; e=np.flatnonzero(y<np.log(.86)); ne.append((w,(y<np.log(.80)).sum())); k=M.kd[S0:]
            V.append([base.cagr(z) for z in r]+[base.fall(z) for z in r]); q.append({'btc':100*np.expm1(cc[-1]/3),'btc fall':100*(1-np.exp((cc-np.maximum.accumulate(cc)).min())),'crash':k.mean()*36500,'k worst':100*k.min(),'n<-20%':(y<np.log(.8)).sum(),'gold':100*np.expm1(np.log(g[-1]/g[S0])/3),'gold worst':100*np.expm1(np.log(g[1:]/g[:-1])[S0-1:].min()),'hold on falls':wb[S0:][e].mean() if len(e) else np.nan,'fund':100*x['fund'][S0:].mean()}|{a:s[b] for a,b in(('worst','worst day %'),('swing','swing %'),('vr','variance ratio 30'),('on','pace on %'),('off','pace off %'),('above','on above 200 %'),('under','on under 200 %'),('share under','share on&under %'),('entries','entries a year'),('leg spread','leg spread (sd/mean)'))})
        V=np.array(V); a=pd.DataFrame(q); m=a.mean(); m[['worst','btc fall']]=a[['worst','btc fall']].median(); 
        for i,v in enumerate('2346'): m[f'r{v}']=V[:,i].mean(); m[f'f{v}']=np.median(V[:,4+i])
        m['min6']=V[:,3].min(); m['maxf']=V[:,4:].max(); L=np.array(L); m['leg cv']=L.std()/L.mean(); m['deepest day']=a.worst.min(); O.append(m.to_frame(w).T)
    for h in range(min(n,4)):
        X=np.corrcoef([first[w,h][-1092:] for w in W]); np.fill_diagonal(X,0); ok(np.abs(X).max()<.35 if len(W)>1 else True,('shared path',h,np.abs(X).max()))
    for w in W:
        X=np.corrcoef([first[w,h][-1092:] for h in range(min(n,4))]); np.fill_diagonal(X,0); ok(np.abs(X).max()<.35,('shared path between histories',w,np.abs(X).max()))
    pd.set_option('display.width',330,'display.max_columns',60); print(pd.concat(O).to_string(float_format=lambda v:f'{v:.1f}')); print('ms a history: make',round(1000*T/n/len(W),1),' four versions',round(1000*TR/n/len(W),1)); print('FAILED' if bad else 'ALL PASSED',bad[:12])
