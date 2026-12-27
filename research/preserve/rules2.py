"""The playground's engine plus the refinements of PREREG.md (A1-A4, B1-B6) and the two rivals (k, kb). All off = playground/rules.py (test_rules2.py).
The two numba books are built from the playground's own source, so that a difference can only come from the lines below."""
import sys,inspect; sys.path.insert(0,'/home/user/mint/research/playground')
import rules; from rules import *
NEW2=dict(HD=0.,NS=0.,cap=.85,joint=0.,kb=1.); K2=list(NEW2)          # half dose; no stacking; Bitcoin cap; shared limit of both halves; rival: Bitcoin half made smaller
def _sub(t,L):
    for a,b,c in L: assert t.count(a)==c,(a,t.count(a)); t=t.replace(a,b)
    t=t.replace('@njit(cache=True)\n',''); d=dict(np=np); exec(t,d); return {k:njit(v) for k,v in d.items() if inspect.isfunction(v)}
SIZE="f=.5+.5*f if HD>0 else f; z=(.5 if %s else 1.)*(.5 if lo else 1.); w=min(w*(min(f,z) if NS>0 else f*z)*f2,cap)"       # f doubt of a weak start, z the two protections
book3=_sub(inspect.getsource(rules.book2.py_func),[('def book2(p,s,v,vs,m,tgt,ppy,ma,ev,lag,O):','def book3(p,s,v,vs,m,tgt,ppy,ma,ev,lag,O,HD,NS,cap):',1),
 ('w=min(tgt/(vs[i]*ppy**.5),1.)','w=min(tgt/(vs[i]*ppy**.5),1.); f=1.',1),('w*=min(s[i]/(F1*v[i]*30**.5),1.)','f=min(s[i]/(F1*v[i]*30**.5),1.)',1),
 ('w=min(w*(.5 if b else 1.)*(.5 if lo else 1.)*f2,.85)',SIZE.replace('%s','b'),1)])['book3']
ny3=_sub(inspect.getsource(rules._ny2.py_func),[('def _ny2(dv,f,m,v,vs,wg,pg,ses,ir,ma,ev,mult,O):','def ny3(dv,f_,m,v,vs,wg,pg,ses,ir,ma,ev,mult,O,HD,NS,cap,joint,kb,tgt):',1),('n=len(f);','n=len(f_);',1),('rb=f[i]/f[i-1]-1','rb=f_[i]/f_[i-1]-1',1),
 ('w=min(.4/(vs[i]*365**.5),1.)','w=min(tgt/(vs[i]*365**.5),1.); f=1.',1),('w*=min(x/(F1*v[i]*30**.5),1.)','f=min(x/(F1*v[i]*30**.5),1.)',1),('w=min(w*(.5 if B else 1.)*(.5 if lo else 1.)*f2,.85)',SIZE.replace('%s','B'),1),
 ('t=.5*h[0]*E-b','J=min(1.,joint/max(.5*kb*h[0]+.5*wg[i],1e-9)) if joint>0 else 1.; t=.5*kb*h[0]*J*E-b',1),('t=.5*wg[i]*E-g','t=.5*wg[i]*J*E-g',1)])['ny3']
def slow(q,v,B1):
    """B1: the larger of the 20-day swing and the root mean square move of the last B1 days (at least 60)"""
    if not B1: return v
    r=np.r_[0.,q[1:]/q[:-1]-1]**2; c=np.r_[0.,np.cumsum(r)]; i=np.arange(1,len(q)+1); a=np.maximum(i-int(B1),1); y=np.where(i-a>=60,(c[i]-c[a])/np.maximum(i-a,1),np.nan)**.5; return np.fmax(v,y)
def btc3(M,ma=True,ev=True,C1=0,tgt=.4,B1=0,HD=0.,NS=0.,cap=.85,floor=None,**o):
    O=tup(o); p=M.p[::6][:-1]; n=len(p); W=np.zeros((4,n)); V=np.zeros(n)
    for h in range(4):
        q=p[h::4]; v=eng.evol(q); vs=slow(q,fast(q,v,C1),B1); vs=vs if floor is None else np.fmax(vs,floor); s=np.zeros(len(q)); s[30:]=q[30:]/q[:-30]-1
        W[h]=np.repeat(np.r_[0.,book3(q,s,v,vs,roll(q,200),tgt,365.,ma,ev,False,O,HD,NS,cap)],4)[4-h:][:n]; V[h::4]=np.nan_to_num(v,nan=.04)
    return W.mean(0),V
def gold3(M,ev=True,C1=0,B1=0,**o):
    O=tup({k:o[k] for k in o if k in('brake','R1','R2')}); g=M.g; D=eng.DAYS; c=g.reindex(pd.date_range(g.index[0],D[-1])).ffill(); cv=c.values; s=np.where(roll(cv,50)>roll(cv,200),1.,0.)[(g.index-g.index[0]).days]; v=eng.evol(g.values); vs=slow(g.values,fast(g.values,v,C1),B1 and 252); A=g.index>=D[0]
    H=book3(g.values[A],s[A],v[A],vs[A],np.full(A.sum(),np.nan),.12,252.,False,ev,True,O,0.,0.,.85); off=(D[0]-g.index[0]).days; di=(g.index-g.index[0]).days.values; ix=np.searchsorted(di,off+np.arange(len(D)),'right')-1; HH=np.r_[np.zeros((~A).sum()),H]; fee=np.exp(.004/365*np.arange(len(D))); return HH[ix],v[ix],cv[off:off+len(D)]*fee,np.isin(off+np.arange(len(D)),di)
def core3(M,I,x,a,mult,cr):
    bad=np.ones(len(eng.DAYS),bool) if x['late'] else x['bad']; i,b,b2=nyix(len(M.p)); d,f=M.p[i],M.p[b] if bad is None else np.where(bad,M.p[b2],M.p[b]); e=eng.evol(d); v=np.nan_to_num(e,nan=.04); vs=np.nan_to_num(slow(d,fast(d,e,a.get('C1',0)),a.get('B1',0)),nan=.04); vs=vs if a.get('floor') is None else np.fmax(vs,a['floor'])
    r,W,G=ny3(d,f,roll(d,200),v,vs,I.wg,I.pg,I.ses,M.ir,a.get('ma',True),a.get('ev',True),mult,tup({b:a[b] for b in NK if b in a}),*[float(a.get(k,NEW2[k])) for k in K2],a.get('tgt',.4)); res=a.get('res',.2); y=.6*r+res*M.res+(.2-res)*M.ir+.1*M.ir+cr*M.kd+(.1-cr)*M.ir; return y,W,G
SW2=SW+['B1','floor','HD','NS','cap']
def _in3(M,x,a,cache):
    k=(a.get('ma',True),a.get('ev',True),a.get('nob',False),a.get('nog',False),a.get('stop'),a.get('joint') and not a.get('core'),a.get('kb'))+tuple(a.get(b) for b in SW2)
    if k not in cache:
        o={b:a[b] for b in SW2 if b in a}; wb,vb=btc3(M,k[0],k[1],**o); wg,vg,pg,ses=gold3(M,k[1],**{b:o[b] for b in o if b!='tgt'}); wb=wb*a.get('kb',1.)
        if a.get('stop'):                                                        # forensic only: out at the next order once the price is this far under its highest hour of the last day, for 20 days
            p=M.p[::6][:-1]; hi=np.array([M.p[max(6*j-24,0):6*j+1].max() for j in range(len(p))]); z=np.flatnonzero(p<hi*(1-a['stop'])); wb=wb.copy()
            for j in z: wb[j:j+80]=0.
        if a.get('joint') and not a.get('core'):
            d=wb.reshape(-1,4).mean(1); f=np.minimum(1.,a['joint']/np.maximum(.5*d+.5*wg,1e-9)); f=np.where(f>.95,1.,np.round(f/.1)*.1); wb=wb*np.repeat(f,4); wg=wg*f
        I=NS(wb=wb*0 if k[2] else wb,vb=vb,wg=wg*0 if k[3] else wg,vg=np.nan_to_num(vg,nan=.01),pg=pg,ses=ses); bad=np.ones(len(eng.DAYS),bool) if x['late'] else x['bad']; cache[k]=late(I,bad) if bad is not None else I
    return cache[k]
def one3(M,x,ver,sw,cache):
    """daily returns and the Bitcoin holding (share of the Bitcoin half) by day"""
    a=VER[ver]|sw; I=_in3(M,x,a,cache); mult=x['mult']; hurt=x['hurt']; crash=a.get('crash',.10); n=len(M.kd); cr=crashrest(M.kd,a['C2'],size=crash) if a.get('C2') and crash>0 else np.full(n,crash)
    day=I.wb.reshape(-1,4).mean(1)
    if a.get('B3'): cr=np.where(np.r_[0.,day[:-1]]>.5,.5*cr,cr)
    if a.get('core'):
        r,W,G=core3(M,I,x,a,mult,cr); k=a.get('k',1.)
        if hurt is not None: r=r-(hurt-1)*(r-core3(M,I,x,a,2.*mult,cr)[0])
        if x['ev']: r=r.copy(); r[int(x['ev']['ev'])//24]-=.1*float(x['ev']['evK'])
        return M.ir+k*(r-M.ir),W/.5*k
    k=a.get('k',1.); L=ledger(M,I,None,cr,1,**(dict(k=k,coins=a.get('S',.375),crash=max(cr.max(),1e-9),mult=mult)|x['ev'])); E=L[:,CI]; r=E[1:]/E[:-1]-1
    if hurt is not None: r=r-(hurt-1)*np.diff(L[:,CO])/E[:-1]
    return r,day*k
F=dict(F1=1.)
CAND={'F1':F,'shield':F|dict(C2=5.),'A1':F|dict(tgt=.47),'A2':F|dict(HD=1.),'A3':F|dict(NS=1.),'A4':F|dict(NS=1.,tgt=.47),'B1':dict(B1=365.),'B2':dict(cap=.60),'B3':dict(B3=1),'B4':dict(crash=.05),'B5':dict(B1=365.,B3=1),'B6':dict(joint=.60)}
RIV={f'k{int(100*k)}':dict(k=k) for k in(.85,.7,.5,.35)}|{f'kb{int(100*k)}':dict(kb=k) for k in(.8,.6,.4)}
