import fixed,hd,numpy as np,pandas as pd
TK,HK,BE,LN,NY='Asia/Tokyo','Asia/Hong_Kong','Europe/Berlin','Europe/London','America/New_York'
# tz, close, entry delay, exit (tz,minute), next day?, cost, own opening, region
M=dict(jpxjpy=(TK,900,5,(LN,480),0,3.,540,'Japan'),hkxhkd=(HK,960,10,(NY,570),0,2.,570,'HongKong'),grxeur=(BE,1050,10,(LN,480),1,1.5,540,'Europe'),frxeur=(BE,1050,10,(LN,480),1,1.5,540,'Europe'),etxeur=(BE,1050,10,(LN,480),1,3.,540,'Europe'),ukxgbp=(LN,990,10,(LN,480),1,1.5,480,'Europe'))
RG=['Japan','HongKong','Europe']; D=pd.bdate_range('2010-11-15','2025-03-20')
def px(x,t,tz,sh=0):
    """price at minute t (array or number) of each day of D in tz, moved sh minutes"""
    t=np.broadcast_to(np.asarray(t)+sh,len(D)); o=pd.Series(np.nan,D)
    for v in np.unique(t): k=t==v; s=hd.at(x,D[k]+pd.Timedelta(days=int(v//1440)),int(v%1440)//60,int(v%1440)%60,tz); o[k]=s.values
    return o
def trades(x,m,sh=0,out='deep'):
    tz,c,dl,(xt,xm),nx,cost,op,r=M[m]; c=np.where((D>='2024-11-05')&(m=='jpxjpy'),c+30,c)
    C,A,E=px(x,c,tz,sh),px(x,c-60,tz,sh),px(x,c+dl,tz,sh)
    if out=='own': xt,xm,nx=tz,op,1
    if out=='lon2ny': E=px(x,480,LN,sh); xt,xm,nx=NY,570,0
    X=px(x,xm,xt,sh); n=pd.Series(0.,D)
    if nx:
        o=X.dropna()
        if len(o)==0: return pd.DataFrame(dict(sig=[],ret=[]))
        i=np.searchsorted(o.index.values,D.values,side='right'); ok=i<len(o); i=np.minimum(i,len(o)-1); g=(o.index[i]-D).days; X=pd.Series(np.where(ok&(g<=5),o.values[i],np.nan),D); n[:]=g
    T=pd.DataFrame(dict(sig=1e4*np.log(C/A),ret=1e4*np.log(X/E),nights=n)).dropna(); T['ss']=(T.sig**2).rolling(60,min_periods=40).mean().shift(1)**.5; T['sr']=(T.ret**2).rolling(61,min_periods=40).mean().shift(2 if nx else 1)**.5; T['cost']=cost; return T.dropna()
def pos(T,side='fall'):
    p=-(T.sig/T.ss).clip(-2,2)
    return p.clip(lower=0) if side=='fall' else (-p).clip(lower=0) if side=='rise' else p*0+p.clip(lower=0).mean()
def one(T,side='fall',k=1.,fin=0.): p=pos(T,side); return (p*T.ret-(k*T.cost+fin*T.nights)*p)/T.sr
def region(TT,r,side='fall',k=1.,fin=0.):
    L={m:one(T,side,k,fin) for m,T in TT.items() if M[m][7]==r}; return pd.DataFrame(L).mean(axis=1) if L else None
def group(TT,side='fall',k=1.,fin=0.,regs=RG):
    B={}
    for r in regs:
        b=region(TT,r,side,k,fin)
        if b is not None: B[r]=b.reindex(D[D>=b.index[0]]).fillna(0)
    return pd.DataFrame(B).mean(axis=1).dropna()
def st(b):
    q=b.groupby(b.index.to_period('M')).sum(); n=len(b)/((b.index[-1]-b.index[0]).days/365.25); return b.mean()/b.std()*n**.5,q.mean()/q.std()*len(q)**.5
def bp(TT,side='fall',ms=None,mask=None,a='1900',z='2100',unit=False):
    """gross bp per unit of size, error from monthly sums; markets pooled"""
    R,W=[],[]
    for m,T in TT.items():
        if ms and m not in ms: continue
        p=pos(T,side); p=p[p>0]
        if mask is not None: p=p[mask[m].reindex(p.index).fillna(False).astype(bool)]
        if unit: p=p*0+1
        R.append(p*T.ret.reindex(p.index)); W.append(p)
    R,W=pd.concat(R),pd.concat(W); k=(R.index>=a)&(R.index<=z); R,W=R[k],W[k]; mu=R.sum()/W.sum(); q=R-mu*W; q=q.groupby(q.index.to_period('M')).sum(); return mu,(q**2).sum()**.5/W.sum(),len(R)
