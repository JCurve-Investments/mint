"""Copy of review_1/own.py, frozen here. Reviewer's own short rebuild: Bitcoin book (four daily tranches) and CORE's New York account. Only raw prices, the gold weights and the two unchanged sleeves (reserve, crash orders) are taken from the study."""
import sys; sys.path[:0]=['/home/user/mint/research/preserve']
import rules2; from rules2 import *
MODE=dict(base=(0,.4),F1=(1,.4),A2=(2,.4),A3=(3,.4),A4=(3,.47),A1=(1,.47))      # 0 full size, 1 product, 2 half dose, 3 no stacking
@njit(cache=False)
def hold(q,m200,v,mode,tgt,k30,ev,ses):
    """share of the Bitcoin half after the order at step i. ev: also trade on every entry and every flip of the brake (versions 5, 6); else only past the .2 band, at zero, or when the 200-day state flips (versions 3, 4)"""
    n=len(q); H=np.zeros(n); e=top=1.; h=0.; was_b=was_l=False
    for i in range(n):
        if i: e*=1+h*(q[i]/q[i-1]-1); top=max(top,e)
        if i>=30 and v[i]==v[i] and ses[i]:
            up=q[i]>q[i-30]; low=m200[i]==m200[i] and q[i]<m200[i]; b=e<.85*top; w=0.
            if up:
                z=(q[i]/q[i-30]-1)/(v[i]*30**.5*k30); f=min(z,1.) if mode else 1.; prot=(.5 if b else 1.)*(.5 if low else 1.)
                if mode==2: f=(1+f)/2
                w=min(min(tgt/(v[i]*365**.5),1.)*(min(f,prot) if mode==3 else f*prot),.85)
            if abs(w-h)>.2 or w==0. or low!=was_l or (ev and (h==0. or b!=was_b)): h=w
            was_b=b; was_l=low
        H[i]=h
    return H
def tranche(M,name,k30=1.):
    mode,t=MODE[name]; p=M.p[::6][:-1]; n=len(p); S=np.zeros(n)
    for a in range(4):
        q=p[a::4]; x=np.repeat(hold(q,roll(q,200),eng.evol(q),mode,t,k30,True,np.ones(len(q),np.bool_)),4)
        S+=np.r_[np.zeros(a),x][:n]
    return S/4
@njit(cache=False)
def account(f,w,wg,pg,ses,ir,v,kb):
    """60% New York account rebased to 1: half Bitcoin x w, half gold x wg, trade when the target changes or drifts 2%"""
    n=len(f); o=np.zeros(n); E=1.; b=g=0.; lw=lg=0.
    for i in range(n):
        s=E
        if i: x=f[i]/f[i-1]-1; y=pg[i]/pg[i-1]-1; E+=b*x+g*y+(E-b-g)*ir[i]-(.0025*b+.001*g)/365; b*=1+x; g*=1+y
        if ses[i] and i>=30:
            d=.5*kb*w[i]*E-b
            if w[i]!=lw or abs(d)>.02*E: E-=abs(d)*(.0008+.02*v[i]); b+=d; lw=w[i]
            d=.5*wg[i]*E-g
            if wg[i]!=lg or abs(d)>.02*E: E-=abs(d)*.0005; g+=d; lg=wg[i]
        o[i]=E/s-1
    return o
def core(M,I,name,kb=1.,k30=1.,shift=0,crash=.1,ev=False,band=.2):
    a,b,_=nyix(len(M.p)); d=M.p[np.clip(a+shift,0,len(M.p)-1)]; f=M.p[np.clip(b+shift,0,len(M.p)-1)]; v=np.nan_to_num(eng.evol(d),nan=.04); mode,t=MODE[name]
    # the brake reads the fills price path f, the signal the order price d
    w=hold2(d,f,roll(d,200),v,mode,t,k30,I.ses,ev,band); return .6*account(f,w,I.wg,I.pg,I.ses,M.ir,v,kb)+.2*M.res+.1*M.ir+crash*M.kd+(.1-crash)*M.ir,w
@njit(cache=False)
def hold2(q,f,m200,v,mode,tgt,k30,ses,ev,band):
    n=len(q); H=np.zeros(n); e=top=1.; h=0.; wb=wl=False
    for i in range(n):
        if i: e*=1+h*(f[i]/f[i-1]-1); top=max(top,e)
        if i>=30 and ses[i]:
            low=m200[i]==m200[i] and q[i]<m200[i]; b=e<.85*top; w=0.
            if q[i]>q[i-30]:
                z=(q[i]/q[i-30]-1)/(v[i]*30**.5*k30); c=min(z,1.) if mode else 1.; prot=(.5 if b else 1.)*(.5 if low else 1.)
                if mode==2: c=(1+c)/2
                w=min(min(tgt/(v[i]*365**.5),1.)*(min(c,prot) if mode==3 else c*prot),.85)
            if abs(w-h)>band or w==0. or low!=wl or (ev and (h==0. or b!=wb)): h=w
            wb=b; wl=low
        H[i]=h
    return H
def real():
    calendar(RD); import run; run.DT=len(RD); X0=dict(mult=1.,late=0,bad=None,ev={},hurt=None); return REAL,rules2._in3(REAL,X0,VER['3'],{}),X0
