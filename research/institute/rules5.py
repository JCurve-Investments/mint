"""INSTITUTE-1: E1 with published methods built in, one switch each. Everything off = fusion's E1 to the last digit (python3 rules5.py)."""
import sys; sys.path.insert(0,'/home/user/mint/research/fusion')
from rules4 import *
import itertools
L5=(20,25,30,35,40)
@njit(cache=True)
def bookf(p,f,w0,m,mult,brake,ma,ppy,line,lag=0):
    """f size factor from the signal (0 = out), w0 size by swing, mult any extra factor, line = no-trade width"""
    n=len(p); H=np.zeros(n); e=k=1.; h=o=0.; pb=pl=False       # lag 1: the holding follows one session after the decision (gold)
    for i in range(n):
        if i: e*=1+(o if lag else h)*(p[i]/p[i-1]-1); k=max(k,e)
        o=h
        b=e<(1-brake)*k; lo=bool(ma>0 and m[i]==m[i] and p[i]<m[i]); w=0.
        if f[i]>0 and w0[i]==w0[i]: w=min(w0[i]*f[i]*((.5 if b else 1.)*(.5 if lo else 1.))*mult[i],.85)
        if abs(w-h)>line or (w==0 and h>0) or (ma>0 and lo!=pl and w!=h) or (w>0 and (h==0 or b!=pb)): h=w
        pb=b; pl=lo; H[i]=o if lag else h
    return H
def sw(p,hl=20):
    if hl==20: return eng.evol(p)
    r=np.r_[np.nan,p[1:]/p[:-1]-1]; return np.sqrt(pd.Series(r*r).ewm(halflife=hl,adjust=False,ignore_na=True).mean().values)
def soft(y): return np.where(y>0,(1+np.clip(np.nan_to_num(y),0,1))/2,0.)
def raw(q,v,L):
    y=np.zeros(len(q)); y[L:]=(q[L:]/q[:-L]-1)/(v[L:]*L**.5); return np.nan_to_num(y)
def signal(q,v,L,c):
    """strength y in swings, then the factor f"""
    if c.get('own'): z=np.r_[0.,q[1:]/q[:-1]-1]/np.r_[np.nan,np.fmax(v[:-1],1e-6)]; y=np.nan_to_num(pd.Series(np.nan_to_num(z)).rolling(L).sum().values/L**.5); y[:L]=0
    elif c.get('clip'): r=np.r_[0.,np.diff(np.log(q))]; s=np.r_[np.nan,v[:-1]]; r=np.where(s==s,np.clip(r,-c['clip']*s,c['clip']*s),r); y=np.nan_to_num(np.expm1(pd.Series(r).rolling(L).sum().values)/(v*L**.5)); y[:L]=0
    else: y=raw(q,v,L)
    f=soft(y)
    if c.get('hump'): g=lambda u:u*np.exp(-u*u/4); r=2**.5; f=np.where(y>r,(1+g(np.maximum(y,r))/g(r))/2,f)
    if c.get('corr'): s=np.zeros(len(q),bool); s[365:]=q[365:]>q[:-365]; s=s if not c.get('c200') else np.nan_to_num(roll(q,200),nan=1e18)<q; f=np.where((y<=0)&s,c['corr'],f)
    return f
def macd(q,S,L):
    x=pd.Series(q); a=(x.ewm(alpha=1/S).mean()-x.ewm(alpha=1/L).mean())/x.rolling(63).std(); y=np.nan_to_num((a/a.rolling(252,min_periods=126).std()).values); return y
def atten(v):
    x=pd.Series(v)/pd.Series(v).rolling(2500,min_periods=10).mean(); q=x.expanding(min_periods=100).rank(pct=True); return ((2-1.5*q).ewm(span=10).mean()/1.25).fillna(1.).values
def floorv(v): return np.fmax(v,pd.Series(v).rolling(500,min_periods=100).quantile(.05).values)
# nine settings that cover every pair of (half-life, 200-day length, brake) once: Taguchi L9
L9=[(h,m,b) for i,h in enumerate((10,20,40)) for j,m in enumerate((150,200,250)) for b in ((.10,.15,.20)[(i+j)%3],)]
def btc5(M,c):
    p=M.p[::6][:-1]; n=len(p); W=[]; V=np.zeros(n); looks=c.get('looks',L5); S=c.get('sets') or ((c.get('hl',20),c.get('m',200),c.get('brake',.15)),); ones={}
    for h in range(4):
        q=p[h::4]; v20=eng.evol(q); V[h::4]=np.nan_to_num(v20,nan=.04); one=np.ones(len(q)); v={a:sw(q,a) for a in {s[0] for s in S}}; m={a:roll(q,a) for a in {s[1] for s in S}}; mult=atten(v20) if c.get('att') else one
        F=[soft(macd(q,a,b)/c.get('mdiv',1.)) for a,b in c.get('msp',((8,24),(16,48),(32,96)))] if c.get('macd') else [signal(q,v20,L,c) for L in looks]
        for hl,mm,br in S:
            vv=floorv(v[hl]) if c.get('floor') else v[hl]; w0=np.minimum(.4/(vv*365**.5),1.)
            for f in F: W.append(np.repeat(np.r_[0.,bookf(q,f,w0,m[mm],mult,br,1.,365.,.2)],4)[4-h:][:n])
    return np.mean(W,0),V
def gold5b(M,c,base):
    wg,vg,pg,ses=base; S=[(c.get('ghl',20),c.get('gb',.15))] if not c.get('gsets') else list(itertools.product((10,20,40),c.get('gbs',(.10,.15,.20))))
    g=M.g; D=eng.DAYS; k=g.reindex(pd.date_range(g.index[0],D[-1])).ffill(); cv=k.values; di=(g.index-g.index[0]).days.values; a,b=roll(cv,50)[di],roll(cv,200)[di]; G=g.values; s=np.where(a>b,1.,0.); v20=eng.evol(G); A=g.index>=D[0]; W=[]
    f=s.copy()
    if c.get('ggent'): f=s*(1+np.clip(np.nan_to_num((a/b-1)/(v20*37.5**.5)),0,1))/2
    mult=atten(v20) if c.get('att') else np.ones(len(G))
    for hl,br in S:
        v=sw(G,hl); v=floorv(v) if c.get('floor') else v; W.append(bookf(G[A],f[A],np.minimum(.12/(v*252**.5),1.)[A],np.full(A.sum(),np.nan),mult[A],br,0.,252.,.2,1))
    off=(D[0]-g.index[0]).days; ix=np.searchsorted(di,off+np.arange(len(D)),'right')-1; return np.r_[np.zeros((~A).sum()),np.mean(W,0)][ix],vg,pg,ses
def overlay(M,wb,wg,pg,top=1.25,hl=20,line=1.,low=.75):
    """portfolio swing target: whole account's expected swing (with the link between both halves) held near its own past mean, .75 to 1.25"""
    P=M.p[::24]; n=len(wg); rb=P[1:n+1]/P[:n]-1; rg=np.r_[0.,pg[1:]/pg[:-1]-1]; H=wb.reshape(-1,4)[:n].mean(1); ew=lambda x: pd.Series(x).ewm(halflife=hl).mean().values
    vb,vg_,cv=[np.r_[np.nan,ew(x)[:-1]] for x in(rb*rb,rg*rg*365/252,rb*rg)]                   # known at the start of the day
    s=np.sqrt(np.maximum(.25*(H*H*vb+wg*wg*vg_+2*H*wg*cv),0)); s=np.nan_to_num(s); on=s>1e-5; past=pd.Series(np.where(on,s,np.nan)).expanding(60).mean().ffill().shift(1).values; k=np.where(on&(past==past),np.clip(line*past/np.maximum(s,1e-9),low,top),1.); o=np.ones(n); z=1.
    for i in range(n):
        if abs(k[i]-z)>.1: z=k[i]
        o[i]=z
    return np.minimum(wb*np.repeat(o,4)[:len(wb)],.85),np.minimum(wg*o,.85)
AK=('home','k','kin','coins','crash','nog','refill')
def acc5(M,x,c,shared):
    """c: switches above; keys in AK go to fusion's account()"""
    c=dict(c); a={k:c.pop(k) for k in list(c) if k in AK}; kb=c.pop('kb',1.); kg=c.pop('kg',1.); key=('W',)+tuple(sorted((u,str(z)) for u,z in c.items()))
    if 'G0' not in shared: shared['G0']=gold3(M,True,brake=.15)
    if key not in shared:
        wb,vb=btc5(M,c); g=gold5b(M,c,shared['G0'])
        if c.get('port'): w1,g1=overlay(M,wb,g[0],g[2],c.get('top',1.25),c.get('phl',20),c.get('pline',1.),c.get('plow',.75)); wb=w1; g=(g1,)+g[1:]
        shared[key]=(wb,vb),g
    (wb,vb),g=shared[key]; return account(M,x,a,{('B',):(wb*kb,vb),('G',.15):(g[0]*kg,)+g[1:]})
E1={}
C1={'E1':E1,'own':dict(own=1),'corr':dict(corr=.5),'macd':dict(macd=1),'ggent':dict(ggent=1),'floor':dict(floor=1),'hump':dict(hump=1),'att':dict(att=1),'gb':dict(gb=.045),'clip':dict(clip=3.),'wide':dict(looks=(10,20,40,80,160)),'sets':dict(sets=L9),'setsg':dict(sets=L9,gsets=1),'port':dict(port=1)}
R1={f'E1k{int(100*k)}':dict(k=k) for k in(1.2,.85,.7,.55,.4)}|{f'E1b{int(100*k)}':dict(kb=k) for k in(1.2,.85,.7,.55,.4)}|{f'E1g{int(100*k)}':dict(kg=k) for k in(1.2,.85,.7,.55,.4,0.)}
if __name__=='__main__':
    X=dict(mult=1.,late=0,bad=None,ev={},hurt=None); import time
    calendar(RD); run.DT=len(RD); a=account(REAL,X,CANDS['H2'],{})[0]; b=acc5(REAL,X,{},{})[0]; print('E1 equal to',np.abs(a-b).max()); sh={}
    on=(RD>='2015-10-01')&(RD<='2025-06-26'); o2=on&(RD>='2020-01-01')
    for n,c in C1.items(): t=time.time(); r=acc5(REAL,X,c,sh)[0]; print(n,*[round(float(z),2) for z in(cagr(r[on]),fall(r[on]),cagr(r[o2]),fall(r[o2]))],round(time.time()-t,2)) if len(sys.argv)>1 else None
