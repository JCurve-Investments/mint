"""Claim 2: posterior of the level, every doubt used once or twice"""
from eng import *
rng=np.random.default_rng(1); O={}
# gold rule before MINT's window, gold fund 2004 to Sep 2015
g=gold('gld'); g=g[:'2015-09-30']; cal=pd.date_range(g.index[0],g.index[-1]); gf=g.reindex(cal).ffill(); s=(gf.rolling(50).mean()>gf.rolling(200).mean()).reindex(g.index).values; v=ew(g.values,LAM)
w=book(g.values,np.nan_to_num(s*np.minimum(.12/(v*252**.5),1)),np.zeros(len(g),bool),1.,.2,.85,.15,.5,0); r=np.r_[0,g.values[1:]/g.values[:-1]-1]; pw=np.r_[0,0,w[:-2]]; T=bill(cal); T=pd.Series(T,cal).reindex(g.index).values*365/252
x=(pw*(r-T)-np.abs(np.diff(pw,prepend=0))*.0035-(1-pw)*.0025/252-pw*.004/252)[140:]; O['gold 2005-2015 sharpe']=x.mean()/x.std()*252**.5; O['gold early se']=1/(len(x)/252)**.5
E=json.load(open(OUT+'b1_evidence.json')); yb,sb=E['btc half']['sharpe'],E['btc half']['se']; yc,sc=E['coins']['mean'],E['coins']['se']; rho=.48*.77; tau=E['coins']['spread_true']; print(O,yb,sb,yc,sc,tau)
def post(off=0.,wt=1.,tau=tau,rho=rho,prior=(.3,.4),fade=0.):
    """theta=(btc,coins). off: subtracted from the record for choice. wt: weight of the record (error grows). fade: extra sd between past and future level"""
    S=np.array([[sb**2/wt,rho*sb*sc],[rho*sb*sc,sc**2]]); P=np.array([[prior[1]**2+tau**2,prior[1]**2],[prior[1]**2,prior[1]**2]]); K=P@np.linalg.inv(P+S); m=np.array(prior[0])+K@(np.array([yb-off,yc])-prior[0]); V=P-K@P; return m[0],(V[0,0]+fade**2)**.5
sg=.31; 
def lev(S,G=.32): # points: arithmetic over T-bills, volatility at MINT's own holdings since 2015
    e=.5*(S*E['btc half']['vol']+G*E['gold half']['vol']); return e-.5*E['mint']['vol']**2/100+E['T mean 2015']
gl=lambda: None
rows={'record in full, coins, model spread':dict(),'less .15 for choice':dict(off=.15),'less .27 for choice':dict(off=.27),'half weight only':dict(wt=.5),'half weight AND .27 off (team)':dict(off=.27,wt=.5),'team, spread .25':dict(off=.27,wt=.5,tau=.25),'team, errors unlinked':dict(off=.27,wt=.5,tau=.25,rho=0),'spread .5':dict(off=.27,tau=.5),'spread .5 half weight':dict(off=.27,tau=.5,wt=.5),'flat prior':dict(off=.27,prior=(.3,2.)),'fade: sd .3 added':dict(off=.27,fade=.3)}
for k,a in rows.items():
    m,s=post(**a); e=lev(m); sd=.5*((s*E['btc half']['vol'])**2+(.17*E['gold half']['vol'])**2)**.5; O[k]=dict(sharpe=m,sd=s,level=100*(np.exp(e/100)-1),level_sd=sd); print(f"{k:40s} Sharpe {m:.2f} ({s:.2f}) level {O[k]['level']:.1f} ({sd:.1f})")
# T-bills and funding: MINT's own rebuild with other constants
for F in(.03,.02,.043,.055,'real'):
    for dT in(0,1):
        D=build(1.,goldk='gld',fund=F); 
        if dT: D['T']=np.full(D['n'],4.3/36500)
        r=pd.Series(day(account(D)),D['days']); a,b=r['2015-10':],r['2020':'2025-06-26']; TT=pd.Series(D['T'],D['days']); O[f'F {F} T {"4.3" if dT else "past"}']=dict(all=cagr(a),late=cagr(b),exc=float((a-TT['2015-10':]).mean()*36500)); print(F,dT,O[f'F {F} T {"4.3" if dT else "past"}'])
json.dump(O,open(OUT+'b2_level.json','w'),indent=1,default=float)
