"""Test B engine. usage: thin.py design | (import)"""
import sys,json,os,numpy as np,pandas as pd;from numba import njit;from scipy import stats
D='/home/user/w/data/r2/runaway2/';F2='/home/user/w/data/r2/forced2/';OUT='/home/user/w/r/research/grand2/runaway2/out/';RUN='/home/user/w/run/r2/runaway2/'
def gate(m):
    """share of the 100 leading pairs down over 2% in 15 minutes, by minute of the month"""
    f=RUN+f'gate_{m}.npy'
    if os.path.exists(f): return np.load(f)
    A=np.load(F2+f'b_{m}.npy',mmap_mode='r')[:,:,3];r=A[:,15:]/A[:,:-15]-1;k=np.isfinite(r);g=np.r_[np.zeros(15),np.where(r<-.02,1,0).sum(0)/np.maximum(k.sum(0),1)];np.save(f,g);return g
def roll(c):
    x=np.diff(np.log(c));x=x[np.isfinite(x)];x=np.clip(x,-.02,.02);v=np.mean((x[1:]-x[1:].mean())*(x[:-1]-x[:-1].mean()));return np.sqrt(max(-v,0))
@njit(cache=True)
def run(o,h,l,c,v,cf,live,depth,form,H,rnd):
    n=len(c);R=[];t=20;last=n-120
    while t<last:
        k=t-2
        ref=cf[k] if form==1 else cf[((t-1)//5)*5-1]
        if not(live[k] and v[t]>0 and np.isfinite(ref)): t+=1;continue
        P=ref*(1-depth)
        if not l[t]<P*.999: t+=1;continue
        e=P;g=0
        if o[t]<P: e=o[t];g=1
        u=t+1;hit=False;x=np.nan;w=c[t]/e-1
        while u<n:
            if v[u]>0:
                if hit or u-t-1>=H: x=o[u];break
                w=min(w,c[u]/e-1)
                if c[u]>=e+.5*(ref-e): hit=True
            u+=1
        if not np.isfinite(x): x=0.;u=n-1
        R.append((t,e,g,u,x,w,ref,c[t],v[t],l[t]));t=u+1
    return R
def month(m,combos,pre='c_',calm=None,plant=False):
    J=json.load(open(D+pre+m+'.json'));A=np.load(D+pre+m+'.npy',mmap_mode='r');br=gate(m);X=[];rng=np.random.default_rng(int(m.replace('-','')))
    for i,s in enumerate(J['syms']):
        z=np.array(A[i],'f8');c=z[:,3]
        if plant and np.isfinite(c[5000:-300]).all():   # one order runs 10% through the book at 20 random minutes, price back at the next minute
            q=5000+np.random.default_rng(i).choice(len(c)-5400,20,replace=False);z[q,2]=c[q-1]*.90;c[q]=z[q,3]=c[q-1]*.92;z[q+1,0]=c[q-1]*.92
        if np.isfinite(c).sum()<3000: continue
        tr=(z[:,5]>0)&np.isfinite(c);v=np.where(tr,z[:,4],0.);cf=pd.Series(np.where(tr,c,np.nan)).ffill().values;cs=np.r_[0,np.cumsum(v)];n=len(c);t=np.arange(n)
        traded=cs[t+1]-cs[np.maximum(t-14,0)]>0;day=cf/cf[np.maximum(t-1440,0)]-1;live=(br<.25)&traded&~(day<-.4);hr=cf/cf[np.maximum(t-60,0)]-1;live&=(np.abs(hr)<=calm) if calm else True;h=max(.0015,2*roll(c))
        for dep,form in combos:
            r=run(*z[:,:4].T,v,cf,live,dep,form,60,None)
            if not r: continue
            r=pd.DataFrame(np.array(r),columns='t e g x px worst ref ct usd low'.split());a=r.t.astype(int).values;r['sym']=s;r['rank']=J['rank'][i];r['depth']=dep;r['form']=form;r['h']=h;r['ts']=J['t0']+a*60000;r['tx']=J['t0']+r.x.astype(int)*60000;r['raw']=r.px/r.e-1
            r['soon']=[br[q:q+16].max()>=.25 for q in a];r['brk']=br[a-2];r['pre']=(cf[a-2]/cf[np.maximum(a-62,0)]-1);r['volx']=v[a]/np.maximum((cs[a]-cs[np.maximum(a-1440,0)])/1440,1)
            b=rng.integers(1500,n-300,len(r));du=np.minimum(r.x.astype(int).values-a,120);r['rnd']=cf[b+du]/cf[b]-1;X.append(r)
    r=pd.concat(X,ignore_index=True) if X else pd.DataFrame();return r
def net(r,mu=1): return r.raw-mu*(.001+np.where(r.g>0,r.h,0)+.001+r.h)*np.where(r.px>0,1,.5)
def cap(r,w=.001,mx=.05):
    import heapq
    r=r.sort_values(['ts','rank']);op=[];tot=0;K=[]
    for a,b in zip(r.ts,r.tx):
        while op and op[0]<=a: heapq.heappop(op);tot-=1
        k=(tot+1)*w<=mx+1e-12;K.append(k)
        if k: heapq.heappush(op,b);tot+=1
    return r[np.array(K,bool)] if len(r) else r
def stat(r,n,a,b,txt='',w=.001):
    s=(w*n).groupby(pd.to_datetime(r.tx,unit='ms').dt.floor('D')).sum().reindex(pd.date_range(a,b),fill_value=0.);N=len(s);q=s.groupby(np.arange(N)//5).sum();se=max(s.std()*N**.5,q.std()*len(q)**.5);t=s.sum()/se;y=N/365.25
    o=dict(fills=len(r),mean=100*n.mean(),pts=100*s.sum()/y,se=100*se/y,t=t,p=float(stats.t.sf(t,len(q)-1)),no5=100*(s.sum()-s.nlargest(5).sum())/y,worst=100*s.min(),best=100*s.max(),win=(n>0).mean(),worst_fill=100*n.min(),usd=r.usd.median())
    if txt: print(f"{txt:40s} fills {len(r):6d} mean {o['mean']:6.2f}% pts {o['pts']:6.2f} ({o['se']:.2f}) t {t:5.2f} p {o['p']:.4f} no5 {o['no5']:6.2f} worst day {o['worst']:6.2f} best {o['best']:5.2f} win {o['win']:.2f} worst fill {o['worst_fill']:.0f}% usd/min {o['usd']:.0f}",flush=True)
    return o,s
CO=[(d,f) for d in(.03,.05,.08,.12) for f in(1,5)]
if __name__=='__main__' and sys.argv[1]=='design':
    ms=[str(p) for p in pd.period_range('2021-01','2023-12',freq='M')]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: R=pd.concat(ex.map(month,ms,[CO]*36),ignore_index=True)
    R.to_parquet(RUN+'b_design.parquet');O={}
    for d,f in CO:
        r=cap(R[(R.depth==d)&(R.form==f)])
        for mu in(1,2): O[f'{d} {f} x{mu}']=stat(r,net(r,mu),'2021-01-01','2023-12-31',f'depth {d} form {f} min cost x{mu}')[0]
        stat(r,r.rnd-2*(.001+r.h),'2021-01-01','2023-12-31','   random times')
        q=r[~r.soon];stat(q,net(q),'2021-01-01','2023-12-31','   no gate within 15 min after')
    json.dump(O,open(OUT+'b_design.json','w'),indent=1,default=float)
