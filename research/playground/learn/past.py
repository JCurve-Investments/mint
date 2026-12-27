"""Used-up past to 30 June 2025: harm check of the frozen forms; and how much independent evidence four books and gold hold."""
from lab import *
import core as C,stream,learner as L
Z=json.load(open(H+'/FROZEN.json')); A={k:[r for r in v if r['date']<='2025-06-30'] for k,v in jl0.reals().items()}; out={}; rng=np.random.default_rng(1)
for a,ppy in (('btc',365),('gold',252)):
    assert max(r['date'] for r in A[a])<='2025-06-30'
    r=jl0.arr(A[a]); g,w,f,u,c,_=r; ge=g-w*f; k=400; sh=[z[k:] for z in r[:4]]+[r[4][:-k].copy(),r[5][:-k].copy()]; t=np.cumsum((w>0)&(np.r_[0,w[:-1]]==0)); tr=np.bincount(t,g); top=np.argsort(-tr)[:max(3,round(.1*len(tr)))]
    def eq(x,ge,i=None): i=slice(None) if i is None else i; q=(ge+x)[i]; p=ge[i]; return 100*ppy*(q.mean()/q.std()-p.mean()/p.std())*p.std()
    def er(x,ge): 
        m=len(ge)//90; return np.std([eq(x,ge,(rng.integers(0,m,m)[:,None]*90+np.arange(90)).ravel()) for _ in range(2000)])
    fall=lambda x:float((1-np.cumprod(1+x)/np.maximum.accumulate(np.cumprod(1+x))).max()*100)
    print(a,'years',round(len(g)/ppy,1),'trades',t[-1],'book points',round(100*ppy*ge.mean(),1),'fall',round(fall(g),1))
    for nm,o in (('unchanged',None),('P1',Z['P1']),('P2',Z['P2'])):
        R=jl0 if o is None else soft; o=o or {}; q=R.run(r,ppy,**o); x,sz=q[:2]; y=R.run(sh,ppy,**o)[0]; rec=slice(int(np.argmax([d['date']>='2020-01-01' for d in A[a]])),None)
        d=dict(gain=eq(x,ge),err=er(x,ge),since2020=eq(x,ge,rec),err2020=er(x[rec],ge[rec]),foreign_situations=eq(y,(ge)[k:]),plain=100*ppy*x.mean(),fall=fall(g+x),best_kept=1+np.bincount(t,x)[top].sum()/tr[top].sum(),mean_size=sz[w>0].mean(),proven=[(int(e[0]),str(jl0.MENU[int(e[1])])) for e in q[3] if e[2]==3])
        if R is soft: d['belief_points_end']=dict(zip(L.CONDS,(100*q[4][-1]).round(1).tolist())); d['in_force_end']=dict(zip(L.CONDS,q[2][-1].round(2).tolist()))
        out[a+' '+nm]=d; print(nm,{k:(round(v,2) if isinstance(v,float) else v) for k,v in d.items()})
# evidence of the lessons in the four books and in gold
b=json.load(open(jl0.I0+'/data/btc_past.json')); days,grid=stream.btc_books({k:v for k,v in b.items() if k<='2025-06-30T23:00:00Z'}); s=days.index('2016-03-15'); V=[]
for h in range(4):
    p=grid[h]; on,_=C.trend('btc',days,p); H_,cst=C.book('btc',p,on,s); q=C.conditions('btc',days,p); j=np.arange(s+3,len(p)); w=H_[j-1]; ge=w*(p[j]/p[j-1]-1)-cst[j-1]-w*.03/365; Al=ge.sum()/(ge**2).sum(); V.append([-.5*ge*(1-Al*ge)*q[k][j-2] for k in L.CONDS[:4]])
V=np.array(V); wk=lambda x:x[:len(x)//7*7].reshape(-1,7).sum(1); res={}
for i,k in enumerate(L.CONDS[:4]):
    M=np.corrcoef([wk(V[h,i]) for h in range(4)]); rho=M[np.triu_indices(4,1)].mean(); res[k]=dict(corr=round(rho,2),worth_of_four_books=round(4/(1+3*rho),2))
print('four books',res); out['four_books']=res
dg={r['date']:r for r in A['gold']}; db={r['date']:r for r in A['btc']}; m=sorted(set(x[:7] for x in dg)&set(x[:7] for x in db)); z={}
for k in L.CONDS[:4]:
    e=lambda d:np.array([sum(-.5*(r['gain']-r['weight']*r['finance'])*r['cond'][k] for t_,r in d.items() if t_[:7]==mm) for mm in m]); x,y=e(db),e(dg); z[k]=round(float(np.corrcoef(x,y)[0,1]),2)
print('gold against bitcoin, monthly evidence',z); out['gold_btc']=z
json.dump(out,open(H+'/out/past.json','w'),indent=1,default=float)
