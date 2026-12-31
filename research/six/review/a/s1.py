# own rebuild of START20
import numpy as np,pandas as pd,sys
from numba import njit
END=pd.Timestamp('2025-07-01')
OUT='GLD GC=F IAU SI=F SLV GDX GDXJ SGOL NEM GOLD AEM FNV WPM UGL'.split()
tb=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30'].dropna()/100
@njit(cache=True)
def vol(p):
    v=np.full(len(p),np.nan);a=.5**(1/20);s=-1.
    for i in range(1,len(p)):
        r=p[i]/p[i-1]-1; s=r*r if s<0 else a*s+(1-a)*r*r; v[i]=s**.5
    return v
@njit(cache=True)
def hold(p,f,w0,m,use200):
    n=len(p);H=np.zeros(n);eq=1.;hi=1.;h=0.;b0=False;l0=False
    for i in range(n):
        if i>0: eq*=1+h*(p[i]/p[i-1]-1); hi=max(hi,eq)
        b=eq<.85*hi; l=use200 and m[i]==m[i] and p[i]<m[i]; w=0.
        if f[i]>0 and w0[i]==w0[i]: w=min(.85,w0[i]*f[i]*(.5 if b else 1.)*(.5 if l else 1.))
        ch=abs(w-h)>.2 or (w==0 and h>0) or (use200 and l!=l0 and w!=h) or (w>0 and (h==0 or b!=b0))
        if ch: h=w
        b0=b;l0=l;H[i]=h
    return H
def engine(s,ppy,kind):
    p=s.values.astype(float); k=ppy/365; v=vol(p); va=np.nan_to_num(v,nan=1.)*ppy**.5; tg=.7*pd.Series(va).expanding(60).median().fillna(9).values; w0=np.minimum(1,tg/np.maximum(va,1e-4)); S=pd.Series(p); m=S.rolling(int(200*k)).mean().values
    if kind=='b':
        Hs=[]
        for L in(20,25,30,35,40):
            n=max(2,int(round(L*k))); y=np.nan_to_num(((S/S.shift(n)-1)/(np.nan_to_num(v,nan=1.)*n**.5)).values); Hs.append(hold(p,np.where(y>0,.5+.5*np.minimum(y,1),0.),w0,m,True))
        H=np.mean(Hs,0)
    else: a=S.rolling(int(50*k)).mean().values; H=hold(p,np.where(a>m,1.,0.),w0,m,False)
    H[:int(250*k)]=0; dt=np.r_[1,np.diff(s.index.values)/np.timedelta64(1,'D')]; r=np.r_[0,p[1:]/p[:-1]-1]-tb.reindex(s.index,method='ffill').fillna(.03).values/365*dt; r=np.clip(r,-.9,2)
    h=np.r_[0,H[:-1]]; t=np.maximum(np.r_[9,tg[:-1]],.01); return h*r/t,h
def cases(s,ppy,kind,N,lo=0,frac=.5,scale=True):
    x,h=engine(s,ppy,kind); on=h>1e-6; age=np.zeros(len(h),int); sp=np.zeros(len(h),int); c=0
    for i in range(len(h)):
        if on[i]:
            if i==0 or not on[i-1]: c+=1
            age[i]=(age[i-1] if i else 0)+1; sp[i]=c
    y=x*np.where((age>lo)&(age<=lo+N),frac,1.); f=pd.DataFrame(dict(a=x,b=y,s=sp),index=s.index).iloc[int(ppy):]
    if f.a.std()==0 or f.s.nunique()<4: return None
    if scale: f['b']*=f.a.std()/f.b.std()
    return f
def score(fs,T):
    ch=[];sp=[]
    for m,f in fs.items():
        g=f.groupby(f.index.year)[['a','b']].sum(); g['n']=1; ch.append(g); q=f[f.s>0]; z=q.groupby('s')[['a','b']].sum(); z['m']=m; z['t0']=q.groupby('s').apply(lambda u:u.index[0]); z['days']=q.groupby('s').size(); z['rk']=z.a.rank(ascending=False); sp.append(z)
    C=sum(g.reindex(range(1985,2026)).fillna(0) for g in ch); C=C[C.n>0]; Z=pd.concat(sp); bad=Z[Z.a<0]; top=Z[(Z.rk<=T)&(Z.a>0)]
    d=C.b-C.a; e=d-C.n*d.sum()/C.n.sum(); G=np.random.default_rng(1)
    def by(key,T): # leave one start-year out jackknife on ratio
        u=T.groupby(T.t0.dt.year)[['a','b']].sum(); j=np.array([(u.b.sum()-u.b[i])/(u.a.sum()-u.a[i]) for i in u.index]); return ((len(j)-1)/len(j)*((j-j.mean())**2).sum())**.5
    return dict(n=len(fs),change=round(d.sum()/C.n.sum(),4),err=round((e**2).sum()**.5/C.n.sum(),4),saved=round(1-bad.b.sum()/bad.a.sum(),3),saved_e=round(by(0,bad),3),kept=round(top.b.sum()/top.a.sum(),3),kept_e=round(by(0,top),3)),top,bad,C
def data():
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj','kind']); y['date']=pd.to_datetime(y.date).values.astype('datetime64[ns]'); y=y[(y.date<END)&~y.m.isin(['^VIX','^IRX'])]; y['p']=y.adj.where(y.adj>0,y.c); y['kind']=y.kind.astype(str); O={}
    for m,g in y.groupby('m',observed=True):
        s=g.set_index('date').p.dropna(); s=s[~s.index.duplicated()]; s=s[s>0].sort_index()
        if len(s)>=1512 and m not in OUT and g.kind.iloc[0]!='share': O[m]=s
    Q={}; h=pd.read_parquet('/tmp/bk/sp/h.parquet',columns=['t','c','s']); h=h[(h.t<END)&(h.t.dt.hour==0)]; h['s']=h.s.astype(str); h=h[h.s.str.endswith('USDT')]
    for m,g in h.groupby('s'):
        s=g.set_index('t').c.dropna(); s=s[s>0]
        if len(s)>=730: Q[m]=s
    d=pd.read_pickle('/tmp/bk/um/d1.pkl'); d=d[d.index<END]
    for m in d:
        x=d[m].dropna(); x=x[x>0]
        if len(x)>=730 and m not in Q: Q[m]=x
    return O,{m:v for m,v in Q.items() if not m.startswith('BTC')}
if __name__=='__main__':
    O,Q=data(); print(len(O),len(Q))
    for lab,X,ppy,kind,N,T in(('gold form markets',O,252.,'g',14,10),('btc form markets',O,252.,'b',14,10),('btc form coins',Q,365.,'b',20,5)):
        fs={m:cases(s,ppy,kind,N) for m,s in X.items()}; fs={m:f for m,f in fs.items() if f is not None}; r,top,bad,C=score(fs,T); print('\n',lab,r); print(' unscaled',score({m:cases(X[m],ppy,kind,N,scale=False) for m in fs},T)[0]); print(' control',score({m:cases(X[m],ppy,kind,N,lo=N) for m in fs},T)[0])
        s=top.sort_values('a',ascending=False); tot=s.a.sum(); print(' top cases',len(s),'biggest 10 share',round(s.a.head(10).sum()/tot,2),'biggest 5 cases kept',(s.b/s.a).head(5).round(2).tolist(),'kept without biggest 10/50',round(s.b[10:].sum()/s.a[10:].sum(),3),round(s.b[50:].sum()/s.a[50:].sum(),3),'median case',round((s.b/s.a).median(),3),'days median',s.days.median())
        u=s.groupby('m')[['a','b']].sum(); print(' median market kept',round((u.b/u.a).median(),3),'share of markets >=90%',round((u.b/u.a>=.9).mean(),2)); w=s.groupby(s.t0.dt.to_period('Q'))[['a','b']].sum(); w['k']=w.b/w.a; w['share']=w.a/w.a.sum(); print(w.sort_values('share',ascending=False).head(6)[['k','share']].round(2).to_string())
        for t in(1,3,5,10): q=s[s.rk<=t]; print(' top',t,round(q.b.sum()/q.a.sum(),3),end='')
        g=pd.concat([f[f.s>0].assign(age=f[f.s>0].groupby('s').cumcount()+1) for f in fs.values()]); print('\n profit per held day, days 1-N %.4f later %.4f; share of all'%(g.a[g.age<=N].mean(),g.a[g.age>N].mean()),round((g.age<=N).mean(),2)); print(' spells',C.n.sum(),'bad',len(bad),' years',len(C),'start-period 1997+ change',round((C.b-C.a)['2000':].sum()/C.n.sum(),4) if 0 else '')
