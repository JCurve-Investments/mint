"""Part A engine: whole contracts, commissions, spreads, broker margin, interest actually earned, IBIT's own closes from 2024."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"/home/user/w/r/research/grand/review3")
from engine import panel, signal            # review3's data panel (16:00 New York) and Round I signal
import numpy as np, pandas as pd
DD="/home/user/w/data/r2/reserves/"; T=pd.Timestamp; OUT="/home/user/w/r/research/grand2/reserves/out/"; RUN="/home/user/w/run/r2/reserves/"
SIZE={"BTC":dict(std=(5.,"2017-12-18",11.,1.5e-4),mic=(.1,"2021-05-03",2.25,3.5e-4),nano=(.01,"2022-06-27",.60,5e-4)),
      "ETH":dict(std=(50.,"2021-02-05",11.,1.5e-4),mic=(.1,"2021-12-06",.45,5e-4),nano=(.1,"2022-08-29",.60,5e-4))}      # coins, first day, commission a side, half spread
NOW={"BTC":107135.,"ETH":2486.}                                       # coin price on 30 June 2025, 16:00 New York (checked in main)
def maint(d): return np.where(d<T("2021-01-01"),.43,np.where(d<T("2022-12-20"),.35,.26))
def fund_ret(k,ix):
    d=pd.read_csv(DD+("IBIT" if k=="BTC" else "ETHA")+".csv",index_col=0,parse_dates=True).close; return d.reindex(ix).values
COM={}
def sim(p,want,money,coin="BTC",menu=("std","mic"),scale=False,w=.5,k=1.,broker=1.375,interest=True,etf=True,cushion=1.1,ideal=False,gap=None,trace=False,reset=True,fill=False,settle=False):
    """want: 0/1 state wanted, already lagged (held from this close on). Returns daily extra above T-bills on the money, and a log. ideal: any fraction of a contract, no frictions but spread."""
    F,S,dte,rf=(p[c].values for c in ("F","S","dte","rf")); ix=p.index; n=len(p); days=np.r_[0,np.diff(ix.values).astype("timedelta64[D]").astype(int)]; mt=maint(ix)*broker; E=float(money); fr=fund_ret(coin,ix) if etf else np.full(n,np.nan)
    av={m:(ix>=T(SIZE[coin][m][1])) if not scale else np.ones(n,bool) for m in menu}; order=sorted(menu,key=lambda m:-SIZE[coin][m][0]); pos={}; q=0.; ex=np.zeros(n); cut=0; roll=0; short=0; brk=0; costs=0.; use=np.zeros(n); fee_=0.; notheld=0; intr=0.
    def pick(t,E):
        left=w*E; o={}; f=(next(iter(pos.items()))[1][1]/SIZE[coin][next(iter(pos))][0] if pos else NOW[coin]/S[t]) if scale else 1.
        for m in order:
            if not av[m][t]: continue
            s=SIZE[coin][m][0]*f; c=left/(s*S[t]); c=c if ideal else np.floor(c+1e-9)
            if c>0: o[m]=(c,s); left-=c*s*S[t]
            if ideal: break
        return o
    size=lambda o:sum(c*s for c,s in o.values())
    def fc(o,t): return k*sum(c*(0 if ideal else COM.get((coin,m),SIZE[coin][m][2]))+c*s*S[t]*SIZE[coin][m][3] for m,(c,s) in o.items())
    def cc(x,t):                                                     # coin or fund order worth x dollars
        if x<=0: return 0.
        return k*(x*2e-4+(0 if ideal else 1.)) if ix[t]>=T("2024-01-11") else k*(x*12e-4+(0 if ideal else 5.))
    yr=ix[0].year
    for t in range(n):
        E0=E; tbd=rf[t-1]*days[t]/365 if t else 0.
        if t and q>0:
            a=t-1
            if dte[a]==0: pn=q*S[a]*(F[t]/S[t]-1)*days[t]/max(dte[t],1) if fill else 0.                # fill: next month sold on expiry day at the yearly basis of the next close
            else:
                cg=q*(S[t]-S[a]); fg=q*(F[t]-F[a]) if dte[t]!=0 else q*(S[t]-F[a])
                if fr[t]==fr[t] and fr[a]==fr[a] and ix[a]>=T("2024-01-11"): cg=q*S[a]*(fr[t]/fr[a]-1)           # the fund's own return: its fee, its premium and its clock are inside
                pn=cg-fg
            if ix[a]>=T("2024-01-11") and not (fr[t]==fr[t] and fr[a]==fr[a]): pn-=q*S[a]*.0025*days[t]/365
            cash=E-q*S[a]; need=min(mt[a]*q*F[a],cash); lo=min(need,10000.) if interest and not ideal else 0.; hi=need-lo; i_=(cash-need)*tbd+(hi*max(tbd-.005*days[t]/365,0) if interest else 0.); intr+=(cash*tbd-i_)/E0; E+=pn+i_
        elif t: E+=E*tbd
        g=want[t] if t<n-1 else 0; c=0.
        if gap and q>0 and False: pass
        if g and not pos:
            o=pick(t,E)
            if o: c=fc(o,t)+cc(size(o)*S[t],t); pos=o; q=size(o); short+=1
            else: notheld+=1
        elif not g and pos: c=fc(pos,t)+cc(q*S[t],t); pos={}; q=0.
        elif pos and dte[t]==0:
            o=pick(t,E); c=(0. if settle else fc(pos,t))+fc(o,t)+cc(abs(size(o)-q)*S[t],t); pos=o; q=size(o); roll+=1
        elif pos:
            r=(E-q*S[t])/(q*S[t])
            if r<cushion*mt[t]:                                       # margin call at the close: cut contracts and coin back to w (contract sizes stay as they are)
                o={}; left=w*E
                for m in order:
                    if m in pos: cn,s=pos[m]; x=min(cn,left/(s*S[t]) if ideal else np.floor(left/(s*S[t])+1e-9)); left-=x*s*S[t]; o[m]=(x,s)
                d={m:(pos[m][0]-o[m][0],pos[m][1]) for m in o}; c=fc(d,t)+cc((q-size(o))*S[t],t); pos={m:v for m,v in o.items() if v[0]>0}; q=size(pos); cut+=1
        if ix[t]==T("2024-01-11") and q>0 and etf: c+=k*q*S[t]*14e-4   # move from own custody into the fund
        E-=c; costs+=c/E0; ex[t]=E/E0-1-tbd; use[t]=q*S[t]/E
        if reset and t<n-1 and ix[t+1].year!=yr: yr=ix[t+1].year; E=float(money); 
        if q*S[t]>.95*E: pos={}; q=0.                                  # after a yearly reset the pair must still fit
    r=pd.Series(ex,ix); r.attrs=dict(cuts=cut,rolls=roll,opened=short,days_no_contract_fits=notheld,cost_points_a_year=100*costs/((ix[-1]-ix[0]).days/365.25),interest_lost=100*intr/((ix[-1]-ix[0]).days/365.25),avg_used=float(use.mean()),used_when_on=float(use[use>0].mean()) if (use>0).any() else 0.); r.use=use
    return r
def stat(x,a=None,z=None):
    """points a year and error from 91-day blocks (calendar)"""
    x=x[a:z]; y=((x.index[-1]-x.index[0]).days+1)/365.25; g=(x.index-x.index[0]).days//91; B=x.groupby(g).sum(); B=B.iloc[:-1] if len(B)>4 else B; m=100*x.sum()/y; se=100*B.std()/len(B)**.5*(365.25/91); e=(1+x).cumprod(); from scipy.stats import norm
    return dict(extra=round(float(m),2),se=round(float(se),2),p=round(float(norm.sf(m/se)),4) if se>0 else 1.,fall=round(100*float((1-e/np.maximum(e.cummax(),1)).max()),2))
def lag(st,l=1): return st.shift(l).fillna(0).values.astype(int)
