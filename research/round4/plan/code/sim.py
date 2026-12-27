"""PLAN's own planning simulator, written from words only (refine/final PLAN and REPORT 1, 2, 5; review B's table of falls)."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/round4/plan/code'); from eng import *; import json
def load():
    S=pd.read_parquet('/tmp/run/plan/series.parquet'); C=pd.read_parquet('/tmp/run/plan/core.parquet'); P=btc6(); g=gold('fund'); G,gv=gold_size(g); q=P.values[:-1]; sv=np.zeros(len(q))
    for h in range(4): sv[h::4]=np.nan_to_num(evol(q[h::4]),nan=.04)
    vb=sv.reshape(-1,4).mean(1); vg=gv.fillna(.01).values*(252/365)**.5; G0=np.r_[0,G.values[:-1]]; R={}
    for nm,ma in(('m',False),('l',True)): w=books(P,ma)[0].mean(0).reshape(-1,4).mean(1); R[nm]=np.hypot(.5*w*vb,.5*G0*vg)
    R['f']=np.hypot(C.W.values*vb,C.G.values*vg); D=cut(pd.read_csv(REP+'grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True)).reindex(DAYS); tb=bill().reindex(DAYS).values/365; tf=D['T-bills'].values
    def sleeve(c,own): x=(D[c].values-tf)*1.; m=np.nanmean(x); return np.where(np.isfinite(x),x-m,0.)      # shape without its mean; quiet before 2020
    X=dict(m=S['MINT|fund|3%|record'].values,l=S['MINT+200|fund|3%|record'].values,f=C.ft.values,rm=R['m'],rl=R['l'],rf=R['f'],tb=tb,crash=sleeve('crash orders cautious',.1),res=sleeve('fund reserve cautious',1),ins=sleeve('SHRIX cautious',1))
    k=DAYS>=T('2015-10-01'); X={a:b[k] for a,b in X.items()}; X['i20']=int((DAYS[k]<A).sum()); X['days']=DAYS[k]; return X
def pool_w(X,share20=.5):
    n=len(X['m']); w=np.full(n,(1-share20)/n); w[X['i20']:]+=share20/(n-X['i20']); return w
def price(X,m,w,key='m',rk='rm'):
    """price per unit of risk that brings the shape's compound growth to m% a year (vector m)"""
    f=lambda l:100*np.expm1(365*(w*np.log1p(X[key]-l*X[rk])).sum()); L=np.linspace(-.3,.6,181); y=np.array([f(l) for l in L]); return np.interp(-np.asarray(m,float),-y,L)
def draw(rng,B,n,X,L=91,share20=.5):
    N=len(X['m']); nb=-(-n//L); late=rng.random((B,nb))<share20; a=np.where(late,rng.integers(X['i20'],N-L+1,(B,nb)),rng.integers(0,N-L+1,(B,nb))); return (a[...,None]+np.arange(L)).reshape(B,-1)[:,:n]
# name: (trend key, share of trend, cheaper form, crash dollars, reserve, insurance)
CAND={'MINT original':('m',1,0,0,0,0),'MINT refined':('m',1,1,0,0,0),'CORE original':('f',.6,0,.1,.2,.1),'CORE refined':('f',.6,1,.1,.2,.1),'GROWTH original':('l',.9,0,.1,0,0),'GROWTH refined':('l',.9,1,.1,0,0),'Full trend + crash':('l',1,1,.1,0,0),'CORE refined, no insurance':('f',.6,1,.1,.2,0),'60% refined MINT+200':('l',.6,1,0,0,0)}
def beliefs(rng,B,mid=14.,sd=4.6): z=rng.standard_normal((5,B)); return dict(m=mid+sd*z[0],cheap=.5+.36*z[1],crash=.5+.3*z[2],res=.5+.3*z[3],ins=3+1.8*z[4])
def account(X,ix,lam,b,c):
    k,s,ch,cr,re,ins=c; cash=1-s-cr-re-ins if s+cr<=1 else 0.
    x=s*(X[k][ix]-lam[:,None]*X['r'+k][ix])+s*ch*b['cheap'][:,None]/36500; t=X['tb'][ix]
    if cr: x+=(cr/.1)*(X['crash'][ix]+b['crash'][:,None]/36500)+(cr*t if s+cr<=1 else 0)
    if re: x+=re*(X['res'][ix]+b['res'][:,None]/36500+t)
    if ins: x+=ins*(X['ins'][ix]+b['ins'][:,None]/36500+t)
    return x+cash*t
def many(X,cands=CAND,B=6000,n=(2008,3650),seed=1,L=91,share20=.5,mid=14.,sd=4.6,chunk=500,drawer=None,hook=None):
    out={k:{d:[] for d in n} for k in cands}; rng=np.random.default_rng(seed); w=pool_w(X,share20)
    for i in range(0,B,chunk):
        b=beliefs(rng,chunk,mid,sd); lam=price(X,b['m'],w); ix=(drawer or draw)(rng,chunk,max(n),X,L,share20)
        for k,c in cands.items():
            x=account(X,ix,lam,b,c)
            if hook: x=hook(rng,x,k,c,ix,lam,X)
            e=np.cumsum(np.log1p(x),1); u=np.maximum(np.maximum.accumulate(e,1),0); f=np.maximum.accumulate(u-e,1)
            for d in n: out[k][d].append(np.c_[100*np.expm1(e[:,d-1]*365/d),100*-np.expm1(-f[:,d-1])])
    return {k:{d:np.concatenate(v) for d,v in o.items()} for k,o in out.items()}
def summary(o):
    a,b=o[2008],o[3650]; q=np.quantile; return dict(ret=q(a[:,0],.5),lo=q(a[:,0],.05),hi=q(a[:,0],.95),f5=q(a[:,1],.5),f5lo=q(a[:,1],.05),f5hi=q(a[:,1],.95),f10=q(b[:,1],.5),f10lo=q(b[:,1],.05),f10hi=q(b[:,1],.95),one5=q(b[:,1],.8),ret10=q(b[:,0],.5))
