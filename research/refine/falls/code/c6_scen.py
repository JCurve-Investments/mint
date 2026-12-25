"""Part 4: seven scenarios nobody has seen, laid on every real day since 2020 and on the rule's limit. Loss in % of the account."""
from base import *; import warnings; warnings.filterwarnings('ignore')
M=real(); m=mint(M); l,W2,_,_=long200(M); G,Cp,H,dly=mixes(); D=G.index; O={}
at0=lambda w:pd.Series(np.asarray(w)[::4],M.days).reindex(D); g0=lambda c:pd.Series(np.r_[0,c['wg'][:-1]],M.days).reindex(D)
# holdings by day, shares of the account
def exch(w,g,k,crash=0.): return pd.DataFrame(dict(coin=.375*k,cash=.125*k,perp=k*(.5*w-.375),fund=0.,resv=0.,gold=k*.5*g,crash=crash,shrix=0.))
def core(w,g,op): return pd.DataFrame(dict(coin=0.,cash=0.,perp=0.,fund=.3*w,resv=(.2+.3*(1-w))*op,gold=.3*g,crash=.1,shrix=.1))
w1,w2=at0(m['wb']),at0(l['wb']); wg=H.wg_g.shift(1).fillna(0)
P={'MINT':exch(w1,g0(m),1.),'MINT + 200-day':exch(w2,g0(l),1.),'CORE':core(H.wb_c,H.wg_c,H.res_open.astype(float)),'GROWTH':exch(H.wb_g,wg,.9,.1)}
one=pd.Series([1.,1.,0.,0.]); LIM={}
for k,(a,b) in {'full':(.85,.85),'flat':(0.,.85)}.items(): f=lambda x:pd.Series([x]); LIM[k]={'MINT':exch(f(a),f(b),1.),'MINT + 200-day':exch(f(a),f(b),1.),'CORE':core(f(a),f(b),f(1.)),'GROWTH':exch(f(a),f(b),.9,.1)}
FILL=.5                                       # a filled crash book bought about 12% under the start and falls with the coins (beta 1.2)
def crash_loss(s,g): e=max(1+1.2*g,.05)/(1-.12)-1; return s.crash*min(e,0)
def btc(s,g,adl=None):
    sh=np.minimum(s.perp,0); lo=np.maximum(s.perp,0); return s.coin*g+lo*g+sh*(max(g,adl) if adl is not None else g)+s.fund*g
def S(s):
    ex=s.coin+s.cash+s.crash; o={}
    o['S1 Bitcoin -50% in a day, short leg closed at -25%']=btc(s,-.5,-.25)+crash_loss(s,-.5)
    o['S1b the same, short leg kept']=btc(s,-.5)+crash_loss(s,-.5)
    o['S3 Bitcoin -40% and gold -15% together']=btc(s,-.4)+crash_loss(s,-.4)-.15*s.gold
    st=lambda x:-np.minimum(s.cash*x+np.maximum(-s.perp,0)*x,np.where(x>.5,s.cash,s.cash))-s.crash*x
    o['S4 dollar token at .88']=st(.12); o['S4b dollar token at .07']=st(.93)
    o['S5 US funds shut a week, Bitcoin -40%, gold -5%, nothing sold']=btc(s,-.4)+crash_loss(s,-.4)*0-.05*s.gold
    left=(ex+(btc(s.assign(fund=0.),-.5,-.25)+crash_loss(s,-.5))).clip(lower=0); o['S6 exchange fails with nothing back on the day of S1']=o['S1 Bitcoin -50% in a day, short leg closed at -25%']-left
    o['S7 funding -100% a year for two weeks']=s.perp*14/365*1.
    return pd.DataFrame(o)*100
T_=[]
for n,s in P.items():
    z=S(s); a,b=S(LIM['full'][n]).iloc[0],S(LIM['flat'][n]).iloc[0]
    for k in z: worst=min(z[k].min(),a[k],b[k]); T_.append(dict(portfolio=n,scenario=k,average_day=z[k].mean(),one_in_20=z[k].quantile(.05),worst_real_day=z[k].min(),rule_limit_trend_on=a[k],trend_off=b[k],worst=worst,at_60=.6*worst,at_40=.4*worst))
# ---------- S2: -80% in a year with six false starts, through the real rules
r6=M.r6; d0=pd.Timestamp('2021-11-09'); i0=int((d0-M.days[0]).days)*4; N=365*4; rg=np.random.default_rng(20)
dl=np.log1p(r6); tr=pd.Series(dl).rolling(120,center=True,min_periods=1).mean().values; res=dl-tr; k=res[-4*2500:]; 
def path():
    base=[]
    cuts=np.sort(rg.uniform(.75,1.25,6)); q=rg.uniform(.8,1.2,6); q=q/q.sum()*365
    up=rg.uniform(.2,.34,6); tot=np.log(.2); down=(tot-up.sum())*q/365
    for a,b,c in zip(q,up,down): t1=.7*a; n1=int(round(4*t1)); n2=int(round(4*a))-n1; base+=[c/n1]*n1+[b/n2]*n2
    base=np.array((base+[0.]*N)[:N]); s=np.concatenate([k[j:j+40] for j in rg.integers(0,len(k)-40,N//40+1)])[:N]; s=s*rg.uniform(.7,1.1); s=s-s.mean(); x=base+s; return x+(tot-x.sum())/N
days=pd.date_range(d0,periods=365); Y=[]; F1=[]
for b in range(500):
    x=np.expm1(path()); p=np.r_[M.p6[:i0+1],M.p6[i0]*np.cumprod(1+x)]; w,_,_=books(p,ma=False); W,_,_=books(p); v=ewsd(np.r_[np.nan,p[1:]/p[:-1]-1])*2; y=[]
    for Z in(w,W):
        u=Z.mean(0)[i0:]; u4=u; tb=np.abs(np.diff(u4,prepend=u4[0])); q=.5*u4*x-.5*tb*(.0008+.02*v[i0:-1])+.5*(-(u4-.75)*.03-.01)/1460; e=np.cumprod(1+q); y+=[100*(1-(e/np.maximum.accumulate(np.r_[1,e])[1:]).min()),100*(e[-1]-1)]
    h=W[0][i0:]; q=.3*h*x-.3*np.abs(np.diff(h,prepend=h[0]))*(.0005+.02*v[i0:-1]); e=np.cumprod(1+q); y+=[100*(1-(e/np.maximum.accumulate(np.r_[1,e])[1:]).min()),100*(e[-1]-1)]
    on=(w.mean(0)[i0:]>0).astype(int); y.append(int((np.diff(on)>0).sum())); Y.append(y)
Y=np.array(Y); q=lambda c:[float(np.median(Y[:,c])),float(np.quantile(Y[:,c],.95)),float(Y[:,c].max())]
S2={'MINT':q(0),'MINT + 200-day':q(2),'CORE':q(4),'GROWTH':[.9*z for z in q(2)]}; O['S2 fall, middle, 1 in 20, worst of 500 (gold and side incomes at zero)']=S2; O['S2 year result, middle']={'MINT':float(np.median(Y[:,1])),'MINT + 200-day':float(np.median(Y[:,3])),'CORE':float(np.median(Y[:,5]))}; O['S2 separate starts of a trend, middle']=float(np.median(Y[:,6]))
O['real 2018 for comparison: Bitcoin -73%, MINT']=100*float((1+account(M,m)['2018']).prod()-1); O['real 2022: Bitcoin -64%, MINT']=100*float((1+account(M,m)['2022']).prod()-1)
for n,z in S2.items(): T_.append(dict(portfolio=n,scenario='S2 Bitcoin -80% in a year, six false starts',average_day=-z[0],one_in_20=-z[1],worst=-z[1],at_60=-.6*z[1],at_40=-.4*z[1]))
# real weeks with the funds shut: result of holding whatever was held for 7 days, against what the rule did
px=H.px16.reindex(D); wk=px.shift(-7)/px-1; z=100*(.3*H.w_c_full.reindex(D)*wk); real_=(100*Cp['Bitcoin trend']).rolling(7).sum().shift(-7); O['S5 every real week shut, CORE trend part']=dict(worst=float(z.min()),day=str(z.idxmin().date()),one_in_100=float(z.quantile(.01)),mean=float(z.mean()),rule_worst_week=float(real_.min()),mean_difference=float((z-real_).mean()))
T_=pd.DataFrame(T_); T_.to_csv(OUT+'scenarios.csv',index=False,float_format='%.2f'); pd.set_option('display.width',250,'display.max_columns',20,'display.max_colwidth',70); print(T_.round(1).to_string())
# ---------- exposure: hidden leverage visible
E=[]
for n,s in P.items():
    lg=s.coin+s.perp.clip(lower=0)+s.fund+s.resv/2; sh=(-s.perp).clip(lower=0)+s.resv/2; net=lg-sh; bare=lg-s.resv/2+s.crash; one=s.coin+s.cash+s.crash
    if n=='CORE': one=s.fund+s.resv/2
    for q,f in(('average',lambda v:v.mean()),('largest',lambda v:v.max())): E.append(dict(portfolio=n,what=q,bitcoin_long=f(lg),bitcoin_short=f(sh),gross=f(lg+sh),net=f(net),coins_if_short_leg_goes_and_crash_book_fills=f(bare),gold=f(s.gold),long_everything_after_that=f(bare+s.gold+s.shrix),at_one_company=f(one)))
E=pd.DataFrame(E); E.to_csv(OUT+'exposure.csv',index=False,float_format='%.3f'); print((E.set_index(['portfolio','what'])*100).round(0).to_string())
json.dump(clean(O),open(OUT+'scenarios.json','w'),indent=1); [print(k_,clean(v_)) for k_,v_ in O.items()]
