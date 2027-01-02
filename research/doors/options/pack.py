"""Packages: real (quotes) and modelled (surface). All returns above T-bills."""
import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
from olib import *; import surface as sf,os,pickle
FORMS=dict(PUT0=[(0.,0,1)],PUT1=[(-1.,0,1)],PS=[(-.5,0,1),(-2.,0,-1)],COL1=[(-1.,0,1),(1.,1,-1)],COLH=[(-.5,0,1),(.5,1,-1)],PSC=[(-.5,0,1),(-2.,0,-1),(1.,1,-1)])   # z, call?, quantity
LN={30:21,91:63,365:252}; BAND={30:(20,45),91:(60,135),365:(260,430)}
def hyst(a):
    h=np.zeros(len(a)); c=0.
    for i,x in enumerate(a):
        if abs(x-c)>.2*max(x,1e-9): c=x
        h[i]=c
    return h
def engine(u,ohs,gap,cost=.0005,fee=.001,target=.10):
    """u daily excess return of one share with its options; ohs: half spread of the open options per share value"""
    v=u.ewm(halflife=20).std()*252**.5; w=(target/v).clip(upper=1).fillna(0).copy(); w.iloc[:60]=0; h=pd.Series(hyst(w.values),u.index); H=h.shift(1).fillna(0); return H*u-H*fee*gap/365-h.diff().abs().fillna(0)*(cost+ohs),H
def model(ex,M,form,L,X=None,crash=(.2,.35),mult=1.,volup=0.):
    """ex: share return above bills (Series). Overlay per share held, open half spread, and change of the options' value in a crash"""
    n=LN[L]; T0=L/365; P=np.r_[1.,np.cumprod(1+ex.values)][1:]; X=sf.state(ex) if X is None else X; XV=X; m=len(P); o=np.zeros(m); co=np.zeros(m); op=np.zeros(m); cr={c:np.zeros(m) for c in crash}; A0=sf.atm(M,XV,np.full(m,T0))
    for z,c,q in FORMS[form]:
        K=P*np.exp(z*A0*T0**.5); i=np.arange(m); iv0=A0*sf.smile(M,np.full(m,z),T0); vg=vega(P,K,iv0,T0); hs=mult*(sf.half(M,np.full(m,z),np.full(m,T0))*vg+2.2e-5*P); co+=hs/P/n; prev=bs(P,K,iv0,T0,c); hv=hs/n
        for s in range(1,n+1):
            j=i[s:]; k=i[:m-s]; tr=(n-s)/n*T0; F=P[j]
            if s<n: a=sf.atm(M,XV.iloc[j],np.full(len(j),tr)) if s%1==0 else a; zz=np.log(K[k]/F)/(a*tr**.5); iv=a*sf.smile(M,zz,tr); V=bs(F,K[k],iv,tr,c)
            else: V=np.maximum(F-K[k],0) if c else np.maximum(K[k]-F,0)
            np.add.at(o,j,q*(V-prev[k])/n/P[j-1]); prev=prev.copy(); prev[k]=V
            if s<n:
                op[j]+=hv[k]/F
                for x in crash: cr[x][j]+=q*(bs(F*(1-x),K[k],iv+volup,tr,c)-V)/n/F
    return pd.DataFrame(dict(o=o-co,ohs=op,**{f'c{x}':cr[x] for x in crash}),ex.index)
def real(m,form,L,a,b,mult=1.,legs=None):
    """real quotes; entries from session one of year a to b; returns DataFrame o (net of half spread), ohs, cover"""
    S,r=under(m); ix=S.index; P=pd.read_pickle(f'/tmp/optfull/p_{m}.pkl'); lo,hi=BAND[L]; p=P.reset_index(); p=p[(p.date.dt.year>=a)&(p.date.dt.year<=b)&(p.n>=lo)&(p.n<=hi)]; p['g']=(p.n-L).abs(); p=p.sort_values(['date','g']).drop_duplicates('date'); ys=[y for y in range(a,b+1) if os.path.exists(f'/tmp/optfull/{m}.{y}.ok')]; E=[]
    exps=set(p.expiration)
    Q=[]
    for y in ys:
        D=pd.read_parquet(f'/tmp/optfull/{m}.{y}.ok'); D=D[D.expiration.isin(exps)].drop_duplicates(['date','expiration','strike','call']); g=D[(D.ask>D.bid)&(D.bid>0)].merge(p[['date','expiration','F','atm','T','df']],on=['date','expiration']); g['z']=np.log(g.strike.astype(float)/g.F)/(g.atm*g['T']**.5)
        for li,(z,c,q) in enumerate(legs or FORMS[form]):
            e=g[g.call==bool(c)].copy(); e['e']=(e.z-z).abs(); e=e.sort_values(['date','e']).drop_duplicates('date'); e=e[e.e<.3]; E.append(e.assign(q=q,li=li))
        Q.append(D[['date','expiration','strike','call','bid','ask']])
    E=pd.concat(E); nl=E.groupby('date').li.transform('size'); E=E[nl==len(legs or FORMS[form])]; Q=pd.concat(Q); keys=E[['expiration','strike','call']].drop_duplicates(); Q=Q.merge(keys,on=['expiration','strike','call']); Q=Q[Q.ask>0]; Q['mid']=(Q.bid.astype(float)+Q.ask)/2; W=Q.set_index(['date','expiration','strike','call']).mid.unstack([1,2,3]).reindex(ix[(ix.year>=a)&(ix.year<=b)]); days=W.index; miss=0; tot=0
    col={k:i for i,k in enumerate(W.columns)}; WV=W.values; sv=S.reindex(days).values; rf=bills(ix).reindex(days).values; m_=len(days); o=np.zeros(m_); op=np.zeros(m_); cov=np.zeros(m_); wd=np.zeros(m_); pos={d:i for i,d in enumerate(days)}; ser={}
    for k,i in col.items():
        x=WV[:,i].copy(); e=np.searchsorted(days.values,np.datetime64(k[0]),side='right')-1; alive=k[0]<=days[-1]; end=e if alive else m_-1; f=np.flatnonzero(np.isfinite(x[:end+1]))
        if not len(f): continue
        st=f[0]; seg=x[st:end+1]; K=float(k[1]); intr=np.maximum(sv[st:end+1]-K,0) if k[2] else np.maximum(K-sv[st:end+1],0); tv=pd.Series(seg-intr); miss+=tv.isna().sum(); tot+=len(tv); seg=(tv.ffill()+intr).values.copy()   # missing quote: keep time value
        if alive: seg[-1]=intr[-1]
        ser[k]=(st,seg,alive)
    for d,e,K,c,bid,ask,q in E[['date','expiration','strike','call','bid','ask','q']].itertuples(index=False):
        i=pos[d]; st,seg,al=ser[(e,K,c)]; n=np.searchsorted(days.values,np.datetime64(e),side='right')-1-i if al else max(int(round((e-d).days*252/365)),1)
        if n<1: continue
        v=seg[i-st:]; l=len(v)-1; 
        if l<1: continue
        o[i+1:i+1+l]+=q/n*(np.diff(v)/sv[i:i+l]-v[:-1]/sv[i:i+l]*rf[i:i+l]/252); h=(mult*(ask-bid)/2+.0065)/sv[i]; o[i]-=h/n; op[i:i+l]+=h/n; cov[i:i+l]+=1/n; wd[i:i+l]-=q*K/sv[i]/n
    nl=len(legs or FORMS[form]); R=pd.DataFrame(dict(o=o,ohs=op,cover=cov/nl,wd=wd),days); gap=pd.Series(ix,ix).diff().dt.days.fillna(1); R['ex']=(r-bills(ix)*gap/365).reindex(days); R['gap']=gap.reindex(days); R.attrs['miss']=miss/max(tot,1); R.attrs['n']=len(E); return R
SR=lambda x:x.mean()/x.std()*252**.5
