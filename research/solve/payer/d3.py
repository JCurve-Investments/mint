"""D3: disaster bonds + bond rule + MINT's two halves, one formula. Simulation."""
from t4b import *
from sim import World as SW, calib
def half(plan,gold,h):
    """third's MINT class with one half and a chosen gold plan"""
    m=object.__new__(J.MINT); X=J.load(); w=SW(X,N=N,seed=SEED); w.c=calib(X,gold=gold,both=plan); a,b=h; m.X=X; m.E=(w.run(wb=a,wg=b,T=T,full=True)-T/365).astype(np.float32); m.lb=(a*w.level('btc')/365).astype(np.float32); m.mu=m.E.mean(); m.sd=(a*X.g_btc+b*X.g_gold).std(); return m
SEED=1
def outcome(r):
    w=np.cumprod(1+r,1,dtype=np.float64); Y=w[:,364::365]; y=Y/np.c_[np.ones(len(Y)),Y[:,:-1]]-1; return np.log(w[:,-1])/10,(1-w/np.maximum(np.maximum.accumulate(w,1),1)).max(1),(y<0).mean(1)
class W3:
    def __init__(s,plan,gold=.06,sh_seed=11,ev_seed=77,mint_seed=1):
        global SEED; SEED=mint_seed; J.N=N; s.S=J.share(seed=sh_seed); s.ev=np.argwhere(np.random.default_rng(ev_seed).random((N,D),dtype=np.float32)<1/3650); e=s.ev
        s.H=[]
        for h,hit in(((1.,0.),.15),((0.,1.),.05)):
            m=half(plan,gold,h); E,_=J.join(m,s.S,0.); E[e[:,0],e[:,1]]-=hit; s.H.append(E); del m
        s.fused=.5*s.H[0]+.5*s.H[1]; s.o=outcome(T/365+.52*s.fused); s.sdM=s.fused.std()
    def bond(s,R=.20,link=.15,z=z):
        F=(fg-fg.mean()).astype(np.float32)[s.S['i']]; c=link*F.std()/s.sdM; return np.float32((1-link**2)**.5)*F+np.float32(c)*(s.fused-s.fused.mean())+((R+.15*z[2])*gs/365).astype(np.float32)[:,None]
def ym(X): return X[:, :3600].reshape(N,120,30).sum(2)
def weights4(E,mu):
    """E list of engines; mu planned yearly points above T-bills (fractions)"""
    M=np.stack([ym(x).ravel() for x in E]); V=np.cov(M)*365/30; w=np.maximum(np.linalg.solve(V,mu),0); return w,V
def solve_k(E,w,tg,f,cap):
    """w relative sizes; disaster bonds (index 2) at most cap"""
    lo,hi=0.,3.; 
    def book(k): q=k*w; q=np.r_[q[:2],min(q[2],cap),q[3]] if len(w)==4 else q; return sum(np.float32(a)*x for a,x in zip(q,E)),q
    for _ in range(12): m=(lo+hi)/2; lo,hi=(m,hi) if f(T/365+book(m)[0])<tg else (lo,m)
    return book((lo+hi)/2)
def run(W,tag,E,mu,cap=.2,show=True,keep=False,wfix=None,**k):
    w,V=weights4(E,mu) if wfix is None else (wfix,None); w=w/w[:2].sum(); out=[]
    for c,f in(('median',med),('mean',mlog)):
        tg=np.median(W.o[0]) if c=='median' else W.o[0].mean(); b,q=solve_k(E,w,tg,f,cap); o=outcome(T/365+b); fa,la=np.median(o[1]),o[2].mean(); fb,lb=np.median(W.o[1]),W.o[2].mean()
        g=np.random.default_rng(4); B=[]
        for _ in range(400): i=g.integers(0,N,N); B.append((np.median(o[1][i])/np.median(W.o[1][i])-1,o[2][i].mean()-W.o[2][i].mean()))
        eb=np.std(B,0); out.append(dict(tag=tag,by=c,**{n:round(float(v),3) for n,v in zip(('btc','gold','disaster','bonds'),np.r_[q,np.zeros(4-len(q))])},money=round(float(q.sum()),2),fall=round(100*(fa/fb-1),1),fall_e=round(100*eb[0],1),lose=round(100*(la-lb),2),lose_e=round(100*eb[1],2),fall20=round(100*(np.quantile(o[1],.95)/np.quantile(W.o[1],.95)-1),1),fall_pts='%.1f>%.1f'%(100*fb,100*fa),lose_pts='%.1f>%.1f'%(100*lb,100*la))|k)
        if show: print(' '.join(f'{a}={v}' for a,v in out[-1].items()),flush=True)
    return out if not keep else (out,w)
def muM(plan,gold):
    c=calib(J.load(),gold=gold,both=plan); return c
if __name__=='__main__':
    rows=[]
    for plan in(.14,.10):
        W=W3(plan); E0=W.H; A,sc,_=cats(W.S,W.ev,W.S['f']); m0=[float(x.mean()*365) for x in E0]; print('plan',plan,'halves mean',np.round(m0,3),'swing',[round(float(ym(x).std()*(365/30)**.5),3) for x in E0],'link halves %.2f'%np.corrcoef(ym(E0[0]).ravel(),ym(E0[1]).ravel())[0,1],'disaster swing by year %.3f'%sc,flush=True)
        BD=W.bond(); C=A+lev(2.0); rows+=run(W,'free split alone',E0,np.array(m0),plan=plan); mu=lambda c=2.,b=.2: np.array(m0+[c/100,b*gs])
        V2=lambda E:E
        rows+=run(W,'D3 MAIN',E0+[C,BD],mu(),plan=plan)
        rows+=run(W,'disaster bonds + split',E0+[C,BD*0+np.random.default_rng(1).standard_normal(BD.shape,dtype=np.float32)*1e-4],np.array(m0+[.02,0]),plan=plan)
        rows+=run(W,'D3 payers, halves kept equal',[.5*E0[0]+.5*E0[1],E0[1]*0+np.random.default_rng(1).standard_normal(BD.shape,dtype=np.float32)*1e-4,C,BD],np.array([.5*sum(m0),0,.02,.2*gs]),plan=plan)
        for t,c,b in(('disaster 1.2',1.2,.2),('disaster 0, not used',0,.2),('disaster 3',3.,.2),('disaster 4',4.,.2),('bonds .10',2.,.1),('bonds 0, not used',2.,0)): rows+=run(W,t,E0+[A+lev(c),W.bond(b)],mu(c,b),plan=plan)
        del W,A,C,BD
    pd.DataFrame(rows).to_csv(HERE+'out_d3.csv',index=False)
