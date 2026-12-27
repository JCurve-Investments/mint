"""SAFE, REFINE-1: one hourly ledger for every building form of MINT's Bitcoin half, with margin cash, forced closing and money held per company. Paper research; data to 30 June 2025.
run(M, wb, wg, form) -> frame per 6-hour mark (shares of the account) and daily returns. MINT's holdings wb, wg are inputs and never changed here."""
import os,sys,json,warnings; warnings.filterwarnings('ignore'); os.environ.setdefault('E8_RAW','/tmp/e8/raw'); sys.dont_write_bytecode=True
sys.path[:0]=[f"/home/user/mint/research/refine/{q}" for q in("bench","cost","falls/code")]
from dd import *; import costlib as K
import base as FB
OUT='/home/user/mint/research/refine/safe/out/'; WIN={'2020':('2020-01-01','2025-06-26'),'2022':('2022-01-01','2025-06-26'),'2015':('2015-10-01','2025-06-30')}
hh=FB.hourly()
def hours(M):
    """ratios to the price at the 6-hour mark: close, high, low of each of the six hours; last close = next mark"""
    x=hh.reindex(pd.date_range(M.days[0],periods=24*M.n,freq='h')); p=np.repeat(M.p6[:-1],6); f=lambda k:(x[k].values/p).reshape(-1,6)
    c,h,l=f('c').copy(),f('h'),f('l'); c[:,5]=M.p6[1:]/M.p6[:-1]; c=np.where(np.isfinite(c),c,1.); return c,np.maximum(np.nan_to_num(h,nan=1.),c),np.minimum(np.nan_to_num(l,nan=1.),c)
@njit(cache=True)
def _go(cl,hi,lo,wb,cs,wg,rg,dec,ir,f6,sb,sg,fp,fs,mu,flat,coll,every,off,tol,cfee,pfee,gside,gfee,zone,pband,mm,extra,kap,hair,trig,uevery,dol,settle):
    """flat>=0: constant cash on the exchange (share of the account) instead of mu x contracts; coll: coins back the short, no forced closing"""
    n4=len(wb); E=1.; S=P=A=G=KC=0.; o=np.zeros((n4,17)); dr=np.zeros(n4//4); E0=1.; pc=-1.; pw=-1.; pg=0.; shut=False; want=0; t=0
    for i in range(n4):
        d=i//4; o[i,14]=E
        if i%4==0: E0=E
        # ---- orders at the mark
        Xt=.5*wb[i]*E; X=S+P; dX=0.; chk=False
        if wb[i]!=pw or shut and wb[i]!=pw: dX=Xt-X; o[i,9]+=1; chk=True
        elif not shut and i%4==0 and abs(X-Xt)>zone*E: dX=Xt-X; o[i,9]+=1
        own=cs[i]==wb[i]; St=.5*cs[i]*E; dS=0.
        if own: dS=dX if abs(P)<1e-12 else Xt-S
        elif cs[i]!=pc or abs(S-St)>pband*E: dS=St-S; o[i,9]+=(dX==0.)
        dP=dX-dS; m=min(abs(dS),abs(dP)) if dS*dP<0 else 0.
        c=abs(dX)*(.0003+.02*sb[i])+abs(dP)*fp+abs(dS)*fs+m*.0002
        if dP!=0. : shut=False
        S+=dS; P+=dP; E-=c; o[i,5]=c/E0; o[i,13]=abs(dS)/E0; pc=cs[i]; pw=wb[i]
        if coll==2 and settle and i>0 and dS!=0.: y=max(dS,-KC); KC+=y; A-=y          # corrections of the pair bought or sold at the exchange with the dollars there
        if coll==2 and (i==0 or KC<min(kap*E,S)*(1-tol) and dS!=0. or KC>S): KC=min(kap*E,S)   # new coins stay where they were bought
        if flat>=0: A=flat*E
        elif coll!=2 and chk and A<mu*abs(P)*(1-tol): A=mu*abs(P); o[i,7]+=1
        # ---- six hours
        px=1.; Am=A
        for h in range(6):
            if (t-off)%every==0 and flat<0:                         # planned check
                if shut: y=.5*wb[i]*E-S-P; P+=y; E-=abs(y)*(fp+.0003+.02*sb[i]); o[i,9]+=1; shut=False
                if coll==2:
                    mv=False
                    if abs(A)>trig*E and (uevery==0 or (t-off)%uevery==0): A=0.; mv=True   # winnings swept, losses refilled (dollars may be slower than the check: uevery hours)
                    T=min(kap*E,S)
                    if abs(KC-T)>tol*T: KC=T; mv=True
                    o[i,7]+=mv
                else:
                    T=mu*abs(P)
                    if abs(A-T)>tol*T+.001*E: A=T; o[i,7]+=1
            if coll!=1 and flat<0 and abs(P)>1e-9:
                q=hi[i,h]/px if P<0 else lo[i,h]/px; need=mm*abs(P)*q
                if A+KC*q*hair+dol[i]*E+P*(q-1)<need:                                   # forced: closed where the cash is gone, the rest of the cash is lost
                    E-=(mm*abs(P)*q if coll==2 else A); A=(A+P*(q-1) if coll==2 else 0.); o[i,8]+=1; o[i,15]+=abs(P)/E; P=0.; shut=True
            Am=max(Am,A+P*((lo[i,h] if P<0 else hi[i,h])/px-1))
            g=cl[i,h]/px-1; px=cl[i,h]; fu=-P*f6[i]/6-abs(P)*pfee/8760
            idle=E-S-G-A; it=idle*(ir[d] if idle>0 else ir[d]+.015/365)/24; fu-=max(-A,0.)*.05/8760 if coll==2 else 0.; x=(S+P)*g; E+=x+fu+it-S*cfee/8760-G*gfee/8760
            o[i,10]+=fu/E0; o[i,11]+=it/E0; o[i,12]+=x/E0; A+=P*g+fu if flat<0 else 0.; S*=1+g; P*=1+g; KC=min(KC*(1+g),S); t+=1
        o[i,0]=S/E; o[i,1]=P/E; o[i,2]=A/E; o[i,16]=KC/E; o[i,3]=G/E; o[i,4]=Am/E; o[i,6]=(E-S-G-A)/E
        if i%4==3:
            g=G*rg[d]; G+=g; E+=g; E+=extra[d]*E0; Gt=.5*wg[d]*E; dG=0.
            if wg[d]!=pg or (dec[d] and abs(G-Gt)>zone*E): dG=Gt-G; o[i,9]+=1
            G+=dG; E-=abs(dG)*gside; o[i,5]+=0.; pg=wg[d]; dr[d]=E/E0-1
    return o,dr
COL=['coins','perp','cash_ex','gold','cash_ex_max','btc_cost','idle','transfers','forced','orders','funding','interest','btc','coin_trade','E','forced_size','coins_ex']
D0=dict(c=.75,mu=1/3,flat=-1.,coll=0,every=24,off=0,tol=.3,fp=.0005,fs=.0010,cfee=0.,pfee=0.,gside=.0005,gfee=.001,zone=.02,pband=.0375,mm=.01,kap=0.,hair=.95,trig=.01,uevery=0,dol=0.,settle=0)
_H={}
def run(M,wb,wg,f6=None,extra=None,cs=None,**k):
    q=D0|k; wb=np.nan_to_num(np.asarray(wb,float)); wg=np.nan_to_num(np.asarray(wg,float)); c=q.pop('c'); cs=(wb if c=='trend' else np.full(len(wb),c)) if cs is None else cs
    if id(M.p6) not in _H: _H[id(M.p6)]=hours(M)
    cl,hi,lo=_H[id(M.p6)]; f6=np.repeat(M.fund,4)/1460 if f6 is None else f6; rg=np.r_[0.,M.pg[1:]/M.pg[:-1]-1]; ex=np.zeros(M.n) if extra is None else extra
    o,r=_go(cl,hi,lo,wb,np.asarray(cs,float),wg,rg,M.dec,np.maximum(M.ir,0),f6,np.nan_to_num(btc_vol(M),nan=.04),np.nan_to_num(gold_vol(M),nan=.01),q['fp'],q['fs'],q['mu'],float(q['flat']),q['coll'],q['every'],q['off'],q['tol'],q['cfee'],q['pfee'],q['gside'],q['gfee'],q['zone'],q['pband'],q['mm'],ex,q['kap'],q['hair'],q['trig'],int(q['uevery']),(np.full(len(wb),float(q['dol'])) if np.isscalar(q['dol']) else np.asarray(q['dol'],float)),int(q['settle']))
    return pd.DataFrame(o,M.t6[:-1],COL),pd.Series(r,M.days)
def se(d,L=91,B=2000): d=np.asarray(d); return 36500*float(d[boot(len(d),B,L)].mean(1).std())
def save(n,o): json.dump(clean(o),open(OUT+n+'.json','w'),indent=1)
def cme_gap():
    """yearly gap of the CME front future over the coin (copied from cost/p1b.py)"""
    b=pd.read_csv(f"{RAW}/b1/BTCF.csv",parse_dates=["date"]).set_index("date").close; b=b[b.index<END]; h=hh.c; t=(b.index+pd.Timedelta("16h")).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)-pd.Timedelta("1h"); s=h.reindex(t).values
    def lf(y,m): e=pd.Timestamp(y,m,1)+pd.offsets.MonthEnd(0); return e-pd.Timedelta(days=(e.dayofweek-4)%7)
    ex=[]
    for d in b.index:
        e=lf(d.year,d.month)
        if d>=e: n=d+pd.offsets.MonthBegin(1); e=lf(n.year,n.month)
        ex.append((e-d).days)
    ex=np.array(ex); g=pd.Series((b.values/s-1)*365/ex,b.index); g[ex<5]=np.nan; return g.dropna().rolling(5).median().shift(1)
def hold_until(wb,ok):
    """orders wait for the next mark where ok is True"""
    s=pd.Series(np.where(ok,wb,np.nan)); return s.ffill().fillna(0.).values
