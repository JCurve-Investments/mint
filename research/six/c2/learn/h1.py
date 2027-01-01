"""H1: trend strength at several speeds by quarter. python3 h1.py build | dev | exam"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/six/c2/learn']
from clean import *; from numba import njit; import os
LL=(20,25,30,35,40); LAM=.5**(1/20)
@njit(cache=True)
def sw(r):
    o=np.zeros(len(r)); v=0.; k=0
    for i in range(len(r)):
        v=r[i]**2 if i==0 else LAM*v+(1-LAM)*r[i]**2; o[i]=v**.5
    return o
def strength(c,bar,fast):
    """c: prices with known-time index. bar: pandas freq. one row a bar: result of position x next move / swing"""
    g=c.groupby(c.index.ceil(bar) if bar!='1D' else (c.index-pd.Timedelta('22h')).ceil('1D')+pd.Timedelta('22h')).last()
    if bar=='1D' and not c.attrs.get('all'): g=g[g.index.dayofweek<5]
    l=np.log(g.values.astype(float)); r=np.diff(l,prepend=l[0]); v=np.maximum(sw(r),1e-7); pos=np.zeros(len(l))
    for L in LL: pos[L:]+=np.clip((l[L:]-l[:-L])/(v[L:]*L**.5),-1,1)/len(LL)
    nx=np.append(r[1:],np.nan)/v; gap=np.append(np.diff(g.index.values),np.timedelta64(99,'D'))
    if fast: nx[gap>pd.Timedelta(bar).to_timedelta64()*1.5]=np.nan
    x=pd.Series(pos*np.clip(nx,-15,15),g.index); x.iloc[:60]=np.nan; return x.dropna()
def quarter(x,minobs):
    q=x.index.to_period('Q'); G=x.groupby(q); n=G.size(); z=G.sum()/(x**2).groupby(q).sum()**.5; return z[n>=minobs]
SP={'5min':(True,8000),'30min':(True,1400),'3h':(True,200),'1D':(False,50)}
def build():
    O={}
    for s in ALL+['btc']:
        c=get(s); c=c[c.index>='2001'] ; c.attrs['all']=(s=='btc')
        for b,(f,m) in SP.items(): O[(s,b)]=quarter(strength(c,b,f),m if b!='30min' else 1000)
        print(s,{b:len(O[(s,b)]) for b in SP},flush=True)
    pd.DataFrame(O).to_pickle('/tmp/c2learn/h1.pkl')
def panel(Z,ms,a,b):
    R=[]
    for s in ms:
        z=Z[s].copy(); z['F']=z[['5min','30min','3h']].mean(axis=1,skipna=False); z['m']=s; R.append(z)
    P=pd.concat(R); P.index.name='q'; P=P.reset_index(); P['A']=P.groupby('q').F.transform('mean'); P=P.sort_values(['m','q']); g=P.groupby('m')
    for c in('F','5min','30min','3h','1D','A'): P[c+'1']=g[c].shift(1); P[c+'4']=g[c].transform(lambda x:x.rolling(4).mean().shift(1))
    return P[(P.q>=pd.Period(a,'Q'))&(P.q<=pd.Period(b,'Q'))]
def reg(P,y,x,dem=True,days=False):
    d=P[['q','m',y,x]].dropna(); d=d[d.groupby('m')[y].transform('size')>=8]
    Y=d[y]-d.groupby('m')[y].transform('mean') if dem else d[y]-d[y].mean(); X=d[x]-d.groupby('m')[x].transform('mean') if dem else d[x]-d[x].mean()
    b=(X*Y).sum()/(X*X).sum(); u=(X*(Y-b*X)).groupby(d.q).sum(); G=len(u); se=(u**2).sum()**.5/(X*X).sum()*(G/(G-1))**.5; return b,se,len(d),G,X.std()
def report(P,lab,Z=None):
    print('\n==',lab,'markets',P.m.nunique(),'quarters',P.q.nunique()); print('mean z by speed (ratio a year = 2z):',{c:f"{P[c].mean():+.3f} ({P.groupby('q')[c].mean().std()/P.q.nunique()**.5:.3f})" for c in('5min','30min','3h','1D')},'spread of z',P[['5min','30min','3h','1D','F']].std().round(2).to_dict())
    for nm,y,x in(('(a) FAST on FAST last quarter','F','F1'),('    5min on itself','5min','5min1'),('    30min on itself','30min','30min1'),('    3h on itself','3h','3h1'),('    SLOW on SLOW last quarter','1D','1D1'),('(b) SLOW on FAST same quarter','1D','F'),('    on 5min','1D','5min'),('    on 30min','1D','30min'),('    on 3h','1D','3h'),('(c) MAIN SLOW on FAST last quarter','1D','F1'),('    5min','1D','5min1'),('    30min','1D','30min1'),('    3h','1D','3h1'),('    FAST last 4 quarters','1D','F4'),('    all markets mean, last quarter','1D','A1'),('    all markets mean, last 4','1D','A4')):
        b,se,n,G,sx=reg(P,y,x); b2,se2,*_=reg(P,y,x,False); print(f'{nm:38s} slope {b:+.3f} ({se:.3f}) t {b/se:+.1f} | one spread of x moves z by {b*sx:+.3f} | n {n} q {G} | without taking off market means {b2:+.3f} ({se2:.3f})')
def shiftp(P,x='F',lag=1):
    """move the FAST history against SLOW by k quarters for all markets together"""
    Q=P.pivot_table(index='q',columns='m',values='1D'); F=P.pivot_table(index='q',columns='m',values=x+'1').reindex(Q.index); F=(F-F.mean()); Y=(Q-Q.mean()); o=[]
    for k in range(len(Q)): X=np.roll(F.values,k,0); ok=~np.isnan(X*Y.values); o.append((X*Y.values)[ok].sum()/(X[ok]**2).sum())
    return o[0],(np.array(o)>=o[0]).mean()
if __name__=='__main__':
    if sys.argv[1]=='build': build(); sys.exit()
    Z=pd.read_pickle('/tmp/c2learn/h1.pkl'); MM=ALL
    if sys.argv[1]=='dev':
        P=panel(Z,MM,'2009Q2','2016Q4'); report(P,'DEVELOP 2009 to 2016'); print('shifted quarters, share at least as high',shiftp(P)); cur=[m for m in MM if m in('eurusd','gbpusd','usdjpy','usdchf','usdcad','audusd','nzdusd')]; report(panel(Z,cur,'2001Q2','2009Q1'),'extra: 7 currencies 2001 to early 2009'); report(panel(Z,['btc'],'2017Q4','2021Q4'),'Bitcoin to 2021')
    if sys.argv[1]=='exam':
        P=panel(Z,MM,'2017Q1','2025Q1'); report(P,'EXAM 2017 to March 2025'); print('shifted quarters, share at least as high',shiftp(P)); report(panel(Z,['btc'],'2022Q1','2025Q2'),'Bitcoin 2022 to June 2025')
