"""Never-run histories of bank 4 (150 onward). python3 -B b_sim.py parts|more|walk <n>. Daily returns kept, all statistics made elsewhere."""
import sys,copy,time,pickle; sys.path[:0]=['/home/user/mint/research/fusion','/home/user/exam4']
from rules4 import *; import exam4
O0=tuple(float(OFF[k]) for k in KO); T5=(20,25,30,35,40)
def lagged(M,lags):
    """five copies of the 30-day rule: decided on prices so many hours old, traded at the usual hours"""
    p=M.p[::6][:-1]; n=len(p); W=[]; t=np.arange(n)*6
    for s in lags:
        z=M.p[np.maximum(t-s,0)]
        for h in range(4): q=z[h::4]; v=eng.evol(q); W.append(np.repeat(np.r_[0.,bookx(q,move(q,30),v,roll(q,200),O0)],4)[4-h:][:n])
    return np.mean(W,0),btcx(M)[1]
def two(M,x,V):
    c={}; k0=(('looks','h5'),); out={}
    for q,s in V.items():
        if s in('h5','d5'): c[('B',('looks',str(s)))]=lagged(M,(0,1,2,3,4) if s=='h5' else (0,24,48,72,96)); s=dict(looks=s)
        elif isinstance(s,tuple): s=dict(looks=s) if s else {}
        r,l,e=account(M,x,s,c); out[q]=(r[S0:].astype('f4'),e['hold'][S0:].astype('f4'),e['cost'])
    return out
def walk(M,kind,g,mu):
    """no trend at all. gbm: even swing 73% a year. flip: the world's own days, each with a fair coin for its sign, mean taken out: swing keeps its memory, direction has none. mu: yearly drift (arithmetic)"""
    N=copy.copy(M); n=len(M.p)-1
    if kind=='gbm': s=.0382/24**.5; r=s*g.standard_normal(n)-s*s/2
    else:
        r=np.diff(np.log(M.p)).reshape(-1,24); d=r.sum(1); sg=g.choice([-1.,1.],len(d)); r=(r*sg[:,None]-(np.log(np.cosh(d))/24)[:,None]).ravel()
    r=r+mu/365/24; N.p=20000*np.exp(np.r_[0,np.cumsum(r)]); N.H=np.maximum(N.p[1:],N.p[:-1])*1.002; N.L=np.minimum(N.p[1:],N.p[:-1])*.998; N.kd=0*M.kd; N.km=0*M.km; return N
V1={'X1':(),'E1':T5}
VP=V1|{'S20':(20,),'S25':(25,),'S35':(35,),'S40':(40,),'L10-30':(10,15,20,25,30),'L30-50':(30,35,40,45,50),'L15-60':(15,20,30,45,60),'L28-32':(28,29,30,31,32),'H5':'h5','D5':'d5'}
if __name__=='__main__':
    m,n=sys.argv[1],int(sys.argv[2]); O=[]; t0=time.time(); lo=150 if m!='more' else 210
    for w in exam4.WORLDS:
        for h in range(lo,lo+n):
            M,x=exam4.make(w,h); d=np.diff(np.log(M.p[::24]))[S0:]; b=np.expm1(d).astype('f4'); ir=M.ir[S0:].astype('f4')
            if m=='parts':
                q=two(M,x,VP); y=copy.copy(x); y['mult']=0.; y['hurt']=None; z=two(M,y,V1); q|={'X1free':z['X1'],'E1free':z['E1']}
            elif m=='more': q=two(M,x,V1)
            else:
                if h==lo and w=='f01': pass
                q={}; g=np.random.default_rng([77,h,list(exam4.WORLDS).index(w)]); x0=dict(mult=1.,late=0,bad=None,ev={},hurt=None)
                for kd in('gbm','flip'):
                    for mu in(0.,.40):
                        s=int(g.integers(1<<30)); 
                        N=walk(M,kd,np.random.default_rng(s),mu); a=two(N,x0,V1|({'H5':'h5','L10-30':(10,15,20,25,30)} if mu==0 else {})); y=x0|dict(mult=0.); f=two(N,y,V1)
                        q|={f'{kd}{int(100*mu)}:{k}':v for k,v in a.items()}|{f'{kd}{int(100*mu)}:{k}free':v for k,v in f.items()}
            O.append(dict(w=w,h=h,b=b,ir=ir,q=q if m=='parts' else {k:(v[0],None,v[2]) for k,v in q.items()}))
        if w in('f01','f10','f20'): print(w,round(time.time()-t0),flush=True)
    pickle.dump(O,open(f'/tmp/fu_r2_{m}.pkl','wb'))
