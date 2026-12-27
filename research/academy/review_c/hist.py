"""Independent rebuild of the history claims. No import of their code. Data cut before 1 July 2025."""
import sys; sys.dont_write_bytecode=True
import numpy as np, pandas as pd
T=pd.Timestamp; END=T('2025-07-01'); D0=T('2015-07-21'); T0=T('2015-10-01')
def rd(f):
    x=pd.read_csv(f,index_col=0,parse_dates=True); x=x[x.index<END]; assert x.index.max()<END; return x
a,b=rd('/tmp/ext/coinbase_btcusd_1h.csv'),rd('/tmp/ext/binance_btcusdt_1h.csv')
a.columns=b.columns=list('ohlc'); c=pd.concat([a.c[a.index<b.index[0]],b.c]).astype(float); c.index=c.index.floor('h'); c=c[~c.index.duplicated(keep='last')]
c.index=c.index+pd.Timedelta('1h')                       # stamp = time at which the close is known
grid=pd.date_range(D0,END,freq='6h'); px=c.reindex(pd.date_range(c.index[0],END,freq='h')).ffill().reindex(grid); P=px.values
N=len(P)-1; r6=P[1:]/P[:-1]-1; days=pd.date_range(D0,END-pd.Timedelta('1D')); ND=len(days); s0=(T0-D0).days; YR=(ND-s0)/365.25
lam=.5**(1/20)
def swing(q):
    o=np.full(len(q),np.nan); v=None
    for i in range(1,len(q)):
        r2=(q[i]/q[i-1]-1)**2; v=r2 if v is None else lam*v+(1-lam)*r2; o[i]=v**.5
    return o
def onebook(q,brake=True,ma=True,once=False):
    n=len(q); v=swing(q); m=pd.Series(q).rolling(200).mean().values; e=pk=1.; h=0.; pl=pb=False; O={k:np.zeros(n) for k in('sig','z','low','br','H','v')}
    for i in range(n):
        if i: e*=1+h*(q[i]/q[i-1]-1); pk=max(pk,e)
        s=i>=30 and q[i]>q[i-30]; bb=brake and e<.85*pk; lo=bool(ma and q[i]<m[i]) if m[i]==m[i] else False
        z=min(.4/(v[i]*365**.5),1.) if v[i]==v[i] else 0.; w=min(z*(.5 if bb else 1)*(.5 if lo else 1),.85) if s else 0.
        if abs(w-h)>.2 or (w==0 and h>0) or (lo!=pl and w!=h) or (w>0 and (h==0 or bb!=pb)): h=w
        pl,pb=lo,bb
        for k,x in zip(('sig','z','low','br','H','v'),(s,z,lo,bb,h,v[i])): O[k][i]=x
    return O
def books(**k):
    B=[]
    for h in range(4):
        o=onebook(P[:-1][h::4],**k); B.append({x:np.concatenate([np.zeros(h),np.repeat(y,4)])[:N] for x,y in o.items()})
    return {x:np.array([q[x] for q in B]) for x in B[0]}
B=books(); H=B['H']; v=np.nan_to_num(B['v'],nan=.04); dH=np.abs(np.diff(H,axis=1,prepend=0)); cost=.125*dH*(.0008+.02*v); pnl=.125*H*r6
def spells(on): d=np.diff(np.r_[0,on.astype(int),0]); return list(zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)))
ep=[(x,z) for x,z in spells(H.max(0)>0) if z>4*s0]
E=pd.DataFrame([dict(start=grid[x],end=grid[z],days=(z-x)/4,pts=100*(pnl[:,x:z].sum()-cost[:,x:min(z+1,N)].sum())) for x,z in ep])
w=E.pts>0; print('episodes',len(E),'won',w.sum(),E.pts[w].sum().round(1),'lost',(~w).sum(),E.pts[~w].sum().round(1),'net',E.pts.sum().round(1),'ten best share',(E.pts.nlargest(10).sum()/E.pts.sum()).round(3),'under30',E.pts[E.days<30].sum().round(1),(E.days<30).sum(),'30+',E.pts[E.days>=30].sum().round(1),(E.days>=30).sum())
print('open at start:',ep[0][0]<4*s0,E.iloc[0].to_dict(),'| ten best as share of gross wins',(E.pts.nlargest(10).sum()/E.pts[w].sum()).round(3))
# concentration compared with luck: is 97% special? shuffle 6-hour order of days
# gold
g=pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True).close.dropna(); g.index=g.index.normalize(); g=g[g.index<END]
cal=g.reindex(pd.date_range(g.index[0],days[-1])).ffill(); sg=(cal.rolling(50).mean()>cal.rolling(200).mean()).reindex(g.index).values; gv=swing(g.values); st=g.index.searchsorted(D0); gg=g.values
e=pk=1.; h=held=0.; pb=False; GH={}
for i in range(st,len(gg)):
    if i>st: e*=1+held*(gg[i]/gg[i-1]-1); pk=max(pk,e)
    bb=e<.85*pk; wt=min(min(.12/(gv[i]*252**.5),1)*(.5 if bb else 1),.85) if sg[i] else 0.; held=h
    if abs(wt-h)>.2 or(wt==0 and h>0) or(wt>0 and(h==0 or bb!=pb)): h=wt
    pb=bb; GH[g.index[i]]=held                              # held from close i to close i+1 (decision of i-1)
gH=pd.Series(GH).reindex(days).ffill().fillna(0).shift(1).fillna(0).values; gr=cal.reindex(days).pct_change().fillna(0).values
gsw=pd.Series(gv,g.index).reindex(days,method='ffill').shift(1).values
# account (approximate cash lines), daily
ir=pd.to_numeric(rd('/tmp/ext/dtb3.csv').iloc[:,0],errors='coerce').dropna().reindex(pd.date_range('2009-01-02',days[-1])).ffill(); ir=np.maximum(ir/100-.0025,0).reindex(days).values/365
dl=rd('/home/user/mint/research/grand3/portfolio/out/daily.csv'); kd=dl['crash orders cautious'].reindex(days).fillna(0).values
D=lambda x:x.reshape(ND,4).sum(1); hb=H.mean(0); btc=D(.5*hb*r6); gold=.5*gH*gr; cst=D(cost.sum(0)); gc=.5*np.abs(np.diff(gH,append=gH[-1]))*.0005
def account(btc,hb,cst):
    hd=hb.reshape(ND,4).mean(1); cash=np.maximum(.625-.5*gH-.1,0); K=np.minimum(.1,np.maximum(.625-.5*gH,0))/.1
    return btc+gold+kd*K-cst-gc-(.5*hd-.375)*.03/365+cash*ir-.135*.0025/365
R=account(btc,hb,cst); F=np.r_[1,np.cumprod(1+R)]
print('account a year since 2020 %.1f%%'%(100*((F[-6]/F[(T('2020-01-01')-D0).days])**(365.25/2003)-1)),'swing',R[s0:].std()*365**.5)
En=F[s0:]; q=P[::4]; dr=q[1:]/q[:-1]-1; dv=np.nan_to_num(swing(q[:-1]),nan=.04)
reach=np.zeros(ND,bool); greach=reach.copy()
for x,z in ep:
    u=np.flatnonzero(P[x:z+1]/P[x]-1>=dv[x//4]*10**.5)
    if len(u): reach[(x+u[0])//4:(z-1)//4+1]=True
gp=np.r_[1,np.cumprod(1+gr)]
for x,z in spells(gH>0):
    u=np.flatnonzero(gp[x:z+1]/gp[x]-1>=gsw[x]*10**.5)
    if len(u): greach[x+u[0]:z]=True
def falls(k_=2.5,depth=.04):
    sh=np.abs(dr)>k_*dv; gs=np.abs(gr)>k_*np.nan_to_num(gsw,nan=.01); out=[]; i=0
    while i<len(En)-1:
        j=i+1
        if En[j]>=En[i]: i=j; continue
        while j<len(En) and En[j]<En[i]: j+=1
        lo=i+int(np.argmin(En[i:j])); dep=1-En[lo]/En[i]
        if dep>=depth:
            k=slice(s0+i,s0+lo); W=100*F[:-1][k]/En[i]; f=lambda m,n:(W*(btc*m+gold*n)[k]).sum(); tot=-100*dep
            a_,b_,c_=f(sh,gs),f(~sh&reach,~gs&greach),f(~sh&~reach,~gs&~greach); cr=(W*(kd*1.)[k]).sum(); out.append(dict(high=days[s0+i] if s0+i<ND else 0,fall=100*dep,giveback=b_,shock=a_,never=c_,crash=cr,rest=tot-a_-b_-c_-cr))
        i=j
    return pd.DataFrame(out)
for k_ in(2.5,2.,3.):
    X=falls(k_); print('falls; shock border',k_,len(X),X.drop(columns='high').sum().round(1).to_dict())
for d in(.03,.05): print('depth',d,len(falls(2.5,d)))
al=np.abs(dr)>2.5*dv; print('shock days: share of days',al[s0:].mean().round(3),'points a year over ALL days',(100*(btc*al)[s0:].sum()/YR).round(2),'up shocks',(100*(btc*(al&(dr>0)))[s0:].sum()/YR).round(2))
# rises
z=q[:-1][s0:]; L=[]; lo=hi=0; up=False
for i in range(1,len(z)):
    if up:
        if z[i]>z[hi]: hi=i
        elif z[i]<=.9*z[hi]: L.append((lo,hi)); up=False; lo=i
    elif z[i]<z[lo]: lo=i
    elif z[i]>=1.1*z[lo]: up=True; hi=i
if up: L.append((lo,hi))
S=B['sig']; Z=S*B['z']; low=np.where(B['low']>0,.5,1.); br=np.where(B['br']>0,.5,1.); W=[]
for l,h_ in L:
    k=slice(4*(l+s0),4*(h_+s0)); full=50*r6[k].sum(); got=50*(hb*r6)[k].sum(); late=early=0
    for h in range(4):
        f=np.flatnonzero(H[h,k]>0); f0=f[0] if len(f) else k.stop-k.start; o=12.5*(1-S[h,k])*r6[k]; late+=o[:f0].sum(); early+=o[f0:].sum()
    sw=50*((S-Z).mean(0)*r6)[k].sum(); m2=50*((Z-Z*low).mean(0)*r6)[k].sum(); bk=50*((Z*low-Z*low*br).mean(0)*r6)[k].sum(); W.append(dict(rise=z[h_]/z[l]-1,days=h_-l,full=full,got=got,late=late,early=early,size=sw,ma=m2,brake=bk,rest=full-got-late-early-sw-m2-bk))
W=pd.DataFrame(W); m=W.got<.5*W.full; print('rises',len(W),'under half',m.sum(),W[m].sum().round(0).to_dict()); print('a perfect holder at swing size (never late) would still catch under half in',((W.got+W.late+W.early)<.5*W.full).sum(),'; rises by how many days',W[m].days.median())
# brake and 200-day: order, then real removal, then equal swing
f=lambda x:100*.5*(x.mean(0)*r6)[4*s0:].sum()
print('cost given up by plain layers: 200 first then brake: 200',f(Z*low-Z).round(1),'brake',f(Z*low*br-Z*low).round(1),'| brake first: brake',f(Z*br-Z).round(1),'200',f(Z*low*br-Z*br).round(1))
def full(**k):
    b=books(**k); h=b['H']; cc=.125*np.abs(np.diff(h,axis=1,prepend=0))*(.0008+.02*np.nan_to_num(b['v'],nan=.04)); return account(D(.5*h.mean(0)*r6),h.mean(0),D(cc.sum(0)))[s0:]
irs=ir[s0:]; n=len(R)-s0; rng=np.random.default_rng(3); ix=((rng.integers(0,n,(2000,n//91+1))[...,None]+np.arange(91))%n).reshape(2000,-1)[:,:n]
def gain(x,y): x=x-irs; y=y-irs; g=lambda A,C:36500*(A.mean(-1)/A.std(-1)-C.mean(-1)/C.std(-1))*C.std(-1); return round(float(g(x,y)),2),round(float(g(x[ix],y[ix]).std()),2)
dd=lambda x:round(100*(1-np.cumprod(1+x)/np.maximum.accumulate(np.cumprod(1+x))).max(),1); now=R[s0:]
for nm,k in(('no brake',dict(brake=False)),('no 200-day',dict(ma=False)),('neither',dict(brake=False,ma=False))):
    y=full(**k); print(nm,'plain points of present less it',(100*(now-y).sum()).round(1),'| a year at equal swing (error)',gain(now,y),'worst fall now/without',dd(now),dd(y),'swing',(now.std()*1910).round(1),(y.std()*1910).round(1))
res=dl['fund reserve cautious'].reindex(days); u=res.notna()&(res!=0)&(days>='2020-01-01'); x=(100*(res-ir))[u]; print('reserve above bills by year',x.groupby(x.index.year).sum().round(2).to_dict()); y=x['2021':].groupby(pd.PeriodIndex(x['2021':].index,freq='M')).sum(); print('since 2021 a year',(y.mean()*12).round(2),'error',(y.std()/len(y)**.5*12).round(2),'2020 months',x['2020':'2020'].groupby(x['2020':'2020'].index.month).sum().round(2).to_dict())
E.round(3).to_csv('episodes_mine.csv',index=False)
