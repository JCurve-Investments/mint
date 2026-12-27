import pandas as pd,numpy as np,os,sys,json
D="/home/user/w/data/r3/principle/y/"
MU="NEA NVG NZF NAD NUV MYI MQY MHD VKQ VGM VMO IIM EIM PML LEO DSM IQI MUA NMZ NIO BFK BLE MUI MVF MYD BTT KTF PMM PMO MMU SBI PCQ PMF".split()
BO="PTY PCN PDI PFN PHK PFL HYT DSU BGT FRA EFT EFR DHF JQC JFR NCV NCZ CHI CHY EDD MIN MMT DBL WIW WIA EVV BTO PDT HTD".split()
EQ="ADX PEO GAM TY USA ASG UTG UTF RQI RNP ETV ETW EXG ETY EOI EOS BDJ BGY BME BST CSQ GAB GDV HQH HQL TEI EMF IFN CEE SWZ KF TWN JOF TDF MXF RVT RMT ZTR STK BOE NFJ DPG KYN".split()
SPECIAL={"PEO":"XPEOX","TY":"XTYCX","ADX":"XADEX","GAM":"XGAMX"}
def nav(p):
    for c in (SPECIAL.get(p),"X"+p+"X"):
        if c and os.path.exists(D+c+".csv"): return c
def load():
    P,N,T={},{},{}; miss=[]
    for g,L in (("mu",MU),("bo",BO),("eq",EQ)):
        for p in L:
            n=nav(p)
            if not n or not os.path.exists(D+p+".csv"): miss.append(p); continue
            a=pd.read_csv(D+p+".csv",parse_dates=["date"]).drop_duplicates("date").set_index("date"); b=pd.read_csv(D+n+".csv",parse_dates=["date"]).drop_duplicates("date").set_index("date")
            k=a.index.intersection(b.index)
            if len(k)<700: miss.append(p); continue
            P[p],N[p],T[p]=a,b,g
    return P,N,T,miss
def frames(end):
    P,N,T,miss=load(); cl=pd.DataFrame({p:x.close for p,x in P.items()})[:end]; ad=pd.DataFrame({p:x.adj for p,x in P.items()})[:end]; nv=pd.DataFrame({p:x.close for p,x in N.items()}).reindex(cl.index)
    vol=pd.DataFrame({p:x.volume for p,x in P.items()})[:end]
    q=cl/nv-1; dq=q.diff().abs(); q=q.where((q>-.6)&(q<1.0)); 
    ret=ad.pct_change(); ret=ret.where(ret.abs()<.5); return cl,nv,q,ret,T,miss,vol
def zed(q): 
    r=q.rolling(252,min_periods=150); return (q-r.mean())/r.std()
def book(z,ret,T,frac=.2,H=4,cost=.002,lag=1,a=None,b=None,skip=0):
    ix=ret.index; wk=pd.Series(range(len(ix)),ix).groupby(ix.to_period("W-FRI")).last().values
    grp={g:[c for c in ret.columns if T[c]==g] for g in ("mu","bo","eq")}; W=pd.DataFrame(0.,ix,ret.columns); B=W.copy(); n=len(ix); w=np.zeros((n,ret.shape[1])); bb=w.copy(); col={c:i for i,c in enumerate(ret.columns)}
    has=ret.notna().values
    for i in wk:
        zi=z.iloc[i]
        s=i+lag
        if s+1>=n: continue
        nxt=wk[min(np.searchsorted(wk,i)+H,len(wk)-1)]+lag; e=min(nxt,n-1)
        G=[g for g in grp if zi[grp[g]].notna().sum()>=5]
        for g in G:
            x=zi[grp[g]].dropna().sort_values(); k=max(1,round(len(x)*frac))
            for c in x.index[:k]: w[s+1:e+1,col[c]]+=1/k/len(G)/H
            for c in x.index: bb[s+1:e+1,col[c]]+=1/len(x)/len(G)/H
    R=ret.fillna(0).values; g1=(w*R).sum(1); g0=(bb*R).sum(1); tr=np.abs(np.diff(w,axis=0,prepend=w[:1])).sum(1)
    o=pd.DataFrame(dict(long=g1,base=g0,cost=tr*cost,ex=g1-g0-tr*cost,inv=bb.sum(1)),ix); return o[a:b],pd.DataFrame(w,ix,ret.columns),pd.DataFrame(bb,ix,ret.columns)
def st(x):
    x=x.dropna()*100; m=x.mean()*252; n=len(x)//126; bl=[k.mean()*252 for k in np.array_split(x.values,n)]; se=np.std(bl,ddof=1)/n**.5; return dict(pts=round(float(m),2),se=round(float(se),2),t=round(float(m/se),2),blocks=n)
