"""Step 2: packages beside MINT in joint ten-year histories. python3 sim2.py choose | final ..."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/doors/options')
from pack import *
import importlib; sys.path.insert(0,'/home/user/mint/research/barrier/third/'); import joint as J
from joint import med,meas,solve,T,D
HERE='/home/user/mint/research/doors/options/'; J.N=4000
def setn(n): J.N=n
t=J.t; CAL=pd.date_range('1928-04-01','2025-06-30')
def cal(x): return x.reindex(CAL).fillna(0.).values
def base(R=.26):
    """share excess returns with the drift moved so that F1 has reward R"""
    from t1 import engines
    f=engines(t).F1; ex=(t.r.fillna(0)-t.tb); u=ex*0
    e,H=engine(ex,u,t.gap); sw=pd.Series(cal(e),CAL).resample('ME').sum().std()*12**.5; yr=len(CAL)/365.25; d=(e[CAL[0]:].sum()/yr-R*sw)/(H[CAL[0]:].sum()/yr); return ex-d,sw,abs(e-f).max()
def eng(M,ex,form,L,mult=1.,crash=(.2,.35),volup=0.,X=None):
    if form=='F1': u=ex*0; e,H=engine(ex,u,t.gap); return e,{c:H*c for c in crash}
    m=model(ex,M,form,L,X,crash,mult,volup); e,H=engine(ex+m.o,m.ohs,t.gap); return e,{c:H*(c-m[f'c{c}']) for c in crash}
def prepare(plan,S,ev,bear=.45,hit=.10,**k):
    MM=J.MINT(plan); E,_=J.join(MM,S,0.,bear=bear,**k); del MM; E1=E.copy(); E1[ev[:,0],ev[:,1]]-=hit; return {0:E,1:E1}
def mat(e,S,sw,loss=None,ev=None):
    f=cal(e).astype(np.float32); F=f[S['i']]+(.15*S['u']*sw/365).astype(np.float32)[:,None]
    if loss is not None: l=loss.reindex(CAL).ffill().fillna(0).values.astype(np.float32); F[ev[:,0],ev[:,1]]-=l[S['i'][ev[:,0],ev[:,1]]]
    return F
GRID=(.05,.1,.2,.3,.45)
def judge(E,F,b,tg,grid=GRID):
    best=None
    for s in grid:
        m=solve(E,F,s,tg)
        if m is None: continue
        x=meas(T/365+m*E+s*F); d=dict(s=s,m=round(m,3),fall=100*(x['fall']/b['fall']-1),fall20=100*(x['fall20']/b['fall20']-1),lose=x['lose']-b['lose']); d['score']=min(-d['fall']/10,-d['lose']/3)
        if best is None or d['score']>best['score']: best=d
    return best
def baseline(E): tg=med(T/365+.52*E); return tg,meas(T/365+.52*E)
def stats(e,sw): x=pd.Series(cal(e),CAL).resample('ME').sum(); return x.mean()*12/(x.std()*12**.5),x.std()*12**.5
def main(surf,settings,n,tag,scen=(0,.2),plans=(.10,.14),R=.26,**kw):
    setn(n); M=pickle.load(open(surf,'rb')); ex,sw,chk=base(R); X=sf.state(ex); S=J.share(); ev=np.argwhere(np.random.default_rng(77).random((n,D),dtype=np.float32)<1/3650); En={}; rows=[]
    for f,L in settings: En[f,L]=eng(M,ex,f,L,X=X,**kw)
    print('check F1 against third/',chk,'swing',round(sw,4),flush=True)
    for p in plans:
        E=prepare(p,S,ev); bb={q:baseline(E[q]) for q in E}
        for k,(e,loss) in En.items():
            for c in scen:
                q=0 if c==0 else 1; F=mat(e,S,sw,loss[c] if c else None,ev); d=judge(E[q],F,bb[q][1],bb[q][0]); rw,s_=stats(e,sw); rows.append(dict(plan=p,form=k[0],L=k[1],crash=c,reward=rw,swing=100*s_,loss=100*(loss[c].mean() if c else 0),base='%.1f/%.1f'%(bb[q][1]['fall'],bb[q][1]['lose']),**d)); print(pd.Series(rows[-1]).to_frame().T.to_string(header=len(rows)==1,index=False,float_format=lambda v:'%.3f'%v if isinstance(v,float) else v),flush=True); del F
        del E
    R_=pd.DataFrame(rows); R_.to_csv(HERE+f'out_{tag}.csv',index=False); return R_
if __name__=='__main__':
    import time; t0=time.time()
    R=main('/tmp/optfull/surf_2008.pkl',[('F1',0)]+[(f,L) for L in(30,91,365) for f in FORMS],int(sys.argv[2]),'choose_'+sys.argv[1],scen=(.2,),plans=(float(sys.argv[1]),)); print(time.time()-t0)
