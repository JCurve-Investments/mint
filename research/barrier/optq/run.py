"""OPTQ: per entry day of one market -> /tmp/opt/r_<m>.pkl. python3 run.py spy"""
import sys,glob,numpy as np,pandas as pd
from scipy.special import ndtr as N
m=sys.argv[1]; IX=dict(spy='VIXCLS',qqq='VXNCLS',iwm='RVXCLS')[m]
U=pd.read_parquet(f'/tmp/opt/{m}.U.ok'); c=[x for x in U.columns if 'date' in x.lower()][0]; U.index=pd.to_datetime(U[c]); U=U.sort_index(); S=U['close'].astype(float); S=S[~S.index.duplicated()][:'2025-06-30']
V=pd.read_csv(f'/tmp/opt/f/{IX}.csv'); V=pd.Series(pd.to_numeric(V.iloc[:,1],errors='coerce').values,pd.to_datetime(V.iloc[:,0])).dropna()/100
_a=pd.to_numeric(U['adjusted_close'],errors='coerce')[~U.index.duplicated()].reindex(S.index); lp=np.log(_a if _a.notna().mean()>.9 else S); r=lp.diff()   # IWM has no adjusted close
def bs(F,K,v,T,c): s=v*np.sqrt(T); d=np.log(F/K)/s+s/2; C=F*N(d)-K*N(d-s); return np.where(c,C,C-F+K)
def delta(F,K,v,T,c): s=np.maximum(v*np.sqrt(T),1e-6); d=np.log(F/K)/s+s/2; return np.where(c,N(d),N(d)-1)
def ivol(p,F,K,T,c):
    a=np.full(len(K),.01); b=np.full(len(K),4.)
    for _ in range(45): h=(a+b)/2; lo=bs(F,K,h,T,c)<p; a=np.where(lo,h,a); b=np.where(lo,b,h)
    return (a+b)/2
days=S.index; out=[]; void={}
def V_(k): void[k]=void.get(k,0)+1
for f in sorted(glob.glob(f'/tmp/opt/{m}.2*.ok')):
    D=pd.read_parquet(f); D['n']=(D.expiration-D.date).dt.days
    for d,g in D.groupby('date'):
        if d not in S.index: V_('no close'); continue
        es=g.drop_duplicates('expiration')[['expiration','n']]; es=es[es.expiration<=pd.Timestamp('2025-06-30')]
        if not len(es): V_('after end'); continue
        e=es.iloc[(es.n-30).abs().argsort(kind='stable').values[0]].expiration; q=g[(g.expiration==e)&(g.bid>0)&(g.ask>g.bid)]; x=e if e in S.index else S.index[S.index<e][-1]; T=(e-d).days/365
        a=q[q.type=='call'].drop_duplicates('strike').set_index('strike'); b=q[q.type=='put'].drop_duplicates('strike').set_index('strike'); k=a.index.intersection(b.index)
        if len(k)<8: V_('few pairs'); continue
        ma=(a.bid+a.ask)[k]/2; mb=(b.bid+b.ask)[k]/2; K0=(ma-mb).abs().idxmin(); F=K0+ma[K0]-mb[K0]
        if abs(F/S[d]-1)>.01: V_('parity off'); continue
        v=ivol(np.array([ma[K0]]),F,np.array([K0]),T,np.array([True]))[0]; sw=v*T**.5; lo,hi=F*np.exp(-2*sw),F*np.exp(2*sw)
        o=pd.concat([b[(b.index<F)&(b.index>=lo*.97)].assign(c=False),a[(a.index>=F)&(a.index<=hi*1.03)].assign(c=True)]).sort_index()
        if len(o)<8 or not o.c.any() or o.c.all(): V_('few strikes'); continue
        K=o.index.values; cc=o.c.values; w=np.r_[K[1]-K[0],(K[2:]-K[:-2])/2,K[-1]-K[-2]]/K**2; w=w.copy(); wp=w[~cc].sum(); wc=w[cc].sum(); W=w.copy(); W[0]-=wp; W[-1]-=wc          # net strip, wings off
        mid=((o.bid+o.ask)/2).values; hs=((o.ask-o.bid)/2).values; cm=(W*mid).sum(); ab=cm-(np.abs(w)*hs).sum()-wp*hs[0]-wc*hs[-1]
        iv=ivol(mid,F,K,T,cc); G=F*np.exp(np.linspace(-6,6,241)*sw); pay=lambda s:(W*np.where(cc,np.maximum(s-K,0),np.maximum(K-s,0))).sum()
        worst=max(pay(s) for s in G); ml=worst-ab
        if ml<=0: V_('no loss possible'); continue
        flat=lambda t:(W*bs(F,K,np.full(len(K),t),T,cc)).sum(); xs=np.linspace(.03,2.,200); fl=np.array([flat(t) for t in xs]); j=int(fl.argmax())+1; sv=lambda p:np.interp(p,fl[:j],xs[:j])
        t=S.loc[d:x]; n=len(t)-1; rem=np.array([(e-z).days/365 for z in t.index]); Ft=t.values*(F/S[d])**(rem/T)
        h=np.array([(W*delta(Ft[i],K,iv,max(rem[i],1e-5),cc)).sum() for i in range(n)]); hg=(h*np.diff(Ft)).sum()-1e-4*(np.abs(np.diff(np.r_[0,h,0]))*F).sum(); P=pay(t.values[-1])
        # condor
        pk=lambda z,c:min(K[cc==c],key=lambda y:abs(y-F*np.exp(z*sw))); L=[pk(-1,False),pk(-2,False),pk(1,True),pk(2,True)]; cr=np.nan; ce=np.nan
        if L[0]>L[1] and L[2]<L[3]:
            B=lambda y,c:o.loc[y] ; z=.65/100; cr=o.bid[L[0]]-o.ask[L[1]]+o.bid[L[2]]-o.ask[L[3]]-4*z; wid=max(L[0]-L[1],L[3]-L[2]); s=t.values[-1]; cp=max(L[0]-s,0)-max(L[1]-s,0)+max(s-L[2],0)-max(s-L[3],0); ce=(cr-cp)/(wid-cr) if wid>cr else np.nan
        V0=V.reindex([d]).iloc[0] if d in V.index else np.nan; rv=(r[t.index[1:]]**2).sum()/n*252
        ixp=lambda cost:max(((V0-cost)**2-rv)/(2*(V0-cost)),-1.5*(V0-cost))/(1.5*(V0-cost))
        out.append(dict(d=d,x=x,n=n,F=F/S[d],atm=v,V=V0,rv=rv**.5,ml=ml,A=(ab-P+hg)/ml,Aun=(ab-P)/ml,C=(cm-P+hg)/(worst-cm),B=ce,D0=ixp(0.),D1=ixp(.01),vb=sv(ab),vm=sv(cm),k=len(o)))
R=pd.DataFrame(out).set_index('d'); p=S; R['gate']=(((p.rolling(50).mean()<p.rolling(200).mean())|((lp-lp.shift(60)).abs()<.5*r.rolling(60).std()*60**.5)).shift(1).reindex(R.index).fillna(False)).astype(bool)
R.to_pickle(f'/tmp/opt/r_{m}.pkl'); print(m,len(R),void,(R.F-1).abs().median(),(R.atm-R.V).median(),R[['A','C','B','D0','D1','vb','vm','V']].mean().round(3).to_dict())
