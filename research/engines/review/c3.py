"""frozen selector under fire. Specialists and features come from the team's spec.py/runw.py (the frozen model needs them); allocation, ledger check, scoring are mine"""
import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/exam6']
import numpy as np,pandas as pd,pickle,time,warnings; warnings.filterwarnings('ignore')
from spec import *; import real,runw,worlds as Wd
Ms=pickle.load(open('/tmp/in/frozen_btc.pkl','rb')); N=runw.SP('btc'); K=len(N); iE=1; FN=runw.FN+['60d '+s for s in N]
def alloc(X,T,t): g=np.arange(0,T,5); p=np.array([np.zeros(len(g)) if m is None else m.predict(X[g]) for m in Ms]).T; z=np.exp(np.clip((p-p.max(1,keepdims=True))/t,-50,0)); return (z/z.sum(1,keepdims=True))[np.arange(T)//5]
def simple(al,Y): return (al*Y).sum(1)-np.abs(np.diff(al,axis=0,prepend=al[:1])).sum(1)*.5*.0012
def honest(W,al,w,V,R,S0):
    """the blended position goes through the market's own ledger: costs x hurt, no orders while stopped, exchange loss; crash and funding parts added on"""
    n=len(W['p'])-1; A=np.repeat(al,4,0); x=np.zeros(n); o=S0*4
    for i,s in enumerate(N):
        if s in w: x[o:]+=A[:n-o,i]*w[s][o:]
    r=one(W,x,V)[0][S0:]; c=R['cash'][S0:]
    for s in('crash','funding'): r=r+al[:,N.index(s)]*(R[s][S0:]-c)
    return r
def lg(r): return 100*365*np.log1p(np.clip(r,-.95,None)).mean()
def fl(r): e=np.cumprod(1+np.clip(r,-.95,None)); return 100*(1-e/np.maximum(np.maximum.accumulate(e),1)).max()
# --- future-perturbation test
W=real.btc(); f0,w0,_=None,None,None
def F(W): R,w,V=allspecs(W); return runw.feats(W,w,R),w,R,V
X,w,R,V=F(W); t=2000; W2=dict(W); p=W['p'].copy(); p[4*t+1:]*=np.exp(np.cumsum(np.random.default_rng(0).normal(0,.02,len(p)-4*t-1))); W2['p']=p; W2['lo']=np.minimum(W['lo'],p[1:]/p[:-1]); X2,w2,_,_=F(W2); print('features up to day t change when prices after its first bar change:',np.abs(X[:t+1]-X2[:t+1]).max(),' positions:',max(np.abs(w[s][:4*t+1]-w2[s][:4*t+1]).max() for s in w))
from rules5 import eng
fr=eng.world('real').fund; fd=pd.Series(fr,eng.DAYS[:len(fr)]).reindex(W['days']); known=fd.notna().values; fu=dict(W); fu['fund']=fd.fillna(.03).values; print('days with real funding',known.sum(),'from',eng.DAYS[0]); print('real funding a year: mean %.3f, sd %.3f, 5-95%% %s'%(fr.mean(),fr.std(),np.quantile(fr,[.05,.95]).round(2)))
# --- real Bitcoin
def eq(r,e,c,cap=None,spread=0.):
    x,z=r-c,e-c; k=x.std()/z.std(); return 100*365*(x.mean()-k*z.mean()+max(k-1,0)*spread/365*1),k
def boot(r,e,c,sp=0.,B=500):
    g=np.random.default_rng(1); n=len(r); return np.std([eq(r[i],e[i],c[i],None,sp)[0] for i in(((g.integers(0,n,n//91+1)[:,None]+np.arange(91))%n).ravel()[:n] for _ in range(B))])
d=W['days']
for nm,WW,cut in(('as team',W,None),('real funding shown and paid',fu,None)):
    X,w,R,V=F(WW); Y=np.array([R[s] for s in N]).T
    for t in(.1,):
        al=alloc(X,len(Y),t); r1=simple(al,Y); r2=honest(WW,al,w,V,R,0)
        for s in('2015-10-01','2016-08-01','2020-01-01','2021-06-01'):
            i=np.asarray((d>=s)&(d<='2025-06-26')); e,c=Y[i,iE],Y[i,0]; o=[nm,s]
            for q,r in(('simple',r1[i]),('honest',r2[i])): g,k=eq(r,e,c); g5,_=eq(r,e,c,None,.05); o.append(f'{q}: {100*np.expm1(lg(r)/100):.1f}/{fl(r):.1f} swing ratio {k:.2f} gain {g:.1f} ({boot(r,e,c):.1f}), with 5% dearer borrowing {g5:.1f}')
            f_=fl(r1[i]); ks=np.linspace(0,3,61); ff=[fl(c+k*(e-c)) for k in ks]; kk=np.interp(f_,ff,ks); o.append(f'at equal worst fall (E1 x{kk:.2f}) {lg(r1[i])-lg(c+kk*(e-c)):.1f}'); print(*o,sep=' | ')
        i=np.asarray(d>='2015-10-01'); print('   mean shares',{s:round(float(v),2) for s,v in zip(N,al[i].mean(0)) if v>.02}); yr=pd.Series(np.log1p(r1)-np.log1p(Y[:,iE]),d).groupby(d.year).sum().mul(100).round(0); print('   log points S2 less full E1 by year',yr.to_dict())
# --- hidden exam, 12 histories a family, new seeds 300+ (never seen by anybody)
import exam6 as E
t0=time.time(); O=[]; KS=(0,.1,.25,.4,.55,.7,.85,1,1.2,1.5,2.); ifu=FN.index('fund')
for wd in[x for x in E.WORLDS if x[0]=='b']:
    for h in range(300,314):
        W=E.make(wd,h); X,w,R,V=F(W); S0=W['S0']; Y=np.array([R[s][S0:] for s in N]).T; X=X[S0:]; T=len(Y); al=alloc(X,T,.1); XL=X.copy(); XL[1:,ifu]=X[:-1,ifu]; XC=X.copy(); XC[:,ifu]=.03; al2=alloc(XL,T,.1); al3=alloc(XC,T,.1)
        for f,r in dict(S2=simple(al,Y),S2_fund_yesterday=simple(al2,Y),S2_fund_hidden=simple(al3,Y),S2_honest=honest(W,al,w,V,R,S0),S2_honest_hidden=honest(W,al3,w,V,R,S0)).items(): O.append((wd,h,f,lg(r),fl(r),r.std()*1911))
        for k in KS: r=Y[:,0]+k*(Y[:,iE]-Y[:,0]); O.append((wd,h,k,lg(r),fl(r),r.std()*1911))
    if time.time()-t0>330: print('stopped at',wd); break
O=pd.DataFrame(O,columns='w h f ret fall sw'.split()); O.to_pickle('/tmp/in_review_exam.pkl') if False else None
G=O.groupby(['w','f'],sort=False).agg(ret=('ret','mean'),fall=('fall','median'),sw=('sw','mean')).reset_index(); res=[]
for wd,g in G.groupby('w'):
    g=g.set_index('f'); 
    for f in g.index:
        if isinstance(f,str): res.append(dict(w=wd,f=f,**{m:g.ret[f]-np.interp(g[m][f],[g[m][k] for k in KS],[g.ret[k] for k in KS]) for m in('fall','sw')}))
res=pd.DataFrame(res); res['kind']=np.where(res.w.str[2]=='o','ordinary','hard'); a=res.groupby(['kind','f'])[['fall','sw']]; print(pd.concat([a.mean(),a.sem().add_suffix('_e'),a.size().rename('n')],axis=1).round(2).to_string()); no=['b_06','b_09','b_12','b_14','b_15','b_21']; z=res[(res.kind=='hard')&~res.w.isin(no)].groupby('f').fall; print('hard without the six turning-back families',pd.concat([z.mean(),z.sem()],axis=1).round(2).values.tolist(),list(z.groups)); print(round(time.time()-t0),'s')
# --- how much of the hidden direction the funding input gives away in the training markets
RC=Wd.recipes('btc',extra=220); jf=list(Wd.dims('btc')).index('funding'); x=[];y=[]
for i,r in enumerate(RC):
    if r[jf]==0 and len(x)<60: q=Wd.make('btc',r,0,1); x.append(q['fund'][400:]); y.append(q['phase'][400:])
x,y=np.concatenate(x),np.concatenate(y); print('training markets with positive funding: average funding by hidden phase of the SAME day',{k:round(float(x[y==k].mean()),3) for k in(-1,0,1)},'right guess from funding alone %.2f'%((np.select([x<-.045,x>.205],[-1,1],0)==y).mean()),'base %.2f'%max((y==k).mean() for k in(-1,0,1)))
