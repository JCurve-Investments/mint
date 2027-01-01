"""H2. python3 h2.py table | xdev | sdev | exam"""
import sys; sys.dont_write_bytecode=True; A=sys.argv[1:]; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
import spec as S0, real as RL; from rules5 import L5; sys.path[:0]=['/home/user/mint/research/six/c2/learn']
from h1 import *; import warnings; warnings.filterwarnings('ignore'); T=pd.Timestamp; NY='America/New_York'
@njit(cache=True)
def learn(rv,cand,a):   # from ../learner/swing.py, unchanged
    n,m=cand.shape; w=np.ones(m)/m; o=np.zeros(n); W=np.zeros((n,m))
    for t in range(n):
        o[t]=(w*cand[t]).sum(); W[t]=w; l=np.zeros(m)
        for i in range(m): l[i]=-.5*(24*np.log(cand[t,i])+24*rv[t]/cand[t,i])
        w=w*np.exp(l-l.max()); w/=w.sum(); w=(1-a)*w+a/m
    return o,W
# ---------- engines
def goldw(p,v):
    """gold rule: 50 over 200 calendar days, size 12% / swing, half at a 15% fall. v: swing known at each close"""
    d=252/365; q=p[:-1]; a=S0.mean(q,int(round(50*d))); b=S0.mean(q,int(round(200*d))); w0=np.minimum(.12/(np.fmax(v[:len(q)],1e-5)*252**.5),1.); return S0.book(q,np.where(a>b,1.,0.),w0,np.zeros(len(q)),.15)
def btcw(p,sv=None):
    q0=p[:-1]; n=len(q0); O=[]
    for h in range(4):
        q=q0[h::4].copy(); v=S0.evol(q); vv=np.fmax(v,1e-5); m=S0.mean(q,200); lo=np.where(m==m,np.where(q<m,1,2),0); s=vv if sv is None else np.where(np.isfinite(sv[h::4][:len(q)]),sv[h::4][:len(q)],vv); w0=np.where(v==v,np.minimum(.4/(np.fmax(s,1e-5)*365**.5),1.),np.nan)
        O.append(np.repeat(np.r_[0.,np.mean([S0.book(q,S0.soft(S0.mv(q,vv,L)),w0,lo,.15) for L in L5],0)],4)[4-h:][:n])
    return np.mean(O,0)
def V4(p): 
    V=np.full(len(p)-1,np.nan)
    for h in range(4): V[h::4]=S0.evol(p[:-1][h::4].copy())
    return np.nan_to_num(V,nan=.03)
def turn(w,k,ppy): return np.abs(np.diff(w)).sum()/len(w)*k*ppy
# ---------- minute swing
def rvday(g,stamps):
    """sum of squared 5-minute moves (gaps in) between stamps; price at each stamp"""
    l=np.log(g); r2=(l.diff()**2).cumsum(); i=g.index.searchsorted(stamps,side='right')-1; ok=(i>=0); i=np.maximum(i,0); stale=(stamps-g.index[i])>pd.Timedelta('4D'); c=np.where(ok&~stale,r2.values[i],np.nan); return np.r_[np.nan,np.diff(c)]+1e-8
def minswing(p,rv):
    """p daily closes, rv minute variance of the day ENDING at each close. swing known at each close"""
    d=np.r_[np.nan,p[1:]/p[:-1]-1]; fr2=S0.evol(p)**2; o=np.full(len(p),np.nan); ok=np.isfinite(rv)&np.isfinite(fr2)
    if ok.sum()<200: return o
    s=np.flatnonzero(ok); R=pd.Series(rv[s]); D2=pd.Series(d[s]**2); H=[R.ewm(halflife=h).mean().values for h in(5,10,20,60)]; ra=np.clip((D2.clip(upper=D2.expanding(30).quantile(.99)).expanding(60).sum()/R.expanding(60).sum()).values,.3,2.)
    C=np.c_[np.array(H).T,fr2[s]/ra]; k=70; nx=R.values   # cand row t known at close t, tested on rv of t+1
    y,_=learn(nx[k+1:],np.maximum(C[k:-1],1e-9),1/252); _,W=learn(np.r_[nx[k+1:],nx[-1]],np.maximum(C[k:],1e-9),1/252); z=(W*C[k:]).sum(1)*ra[k:]; o[s[k:]]=np.sqrt(z); return o
def limited(tw,le,stop=.92):
    """back to the twin for good once wealth is under stop x twin"""
    x=np.cumsum(np.log1p(le)-np.log1p(tw)); hit=np.flatnonzero(x<np.log(stop)); y=le.copy()
    if len(hit): y[hit[0]+1:]=tw[hit[0]+1:]
    return y,np.exp(np.cumsum(np.log1p(y)-np.log1p(tw)).min()),bool(len(hit))
def dd(r): e=np.cumsum(np.log1p(r)); return 1-np.exp((e-np.maximum.accumulate(np.maximum(e,0))).min())
def er(x,ix,per,ppy):
    g=pd.Series(x,ix).groupby(ix.to_period(per)).agg(['sum','size']); m=x.mean()*ppy*100; u=(g['sum']-x.mean()*g['size']); return m,(u**2).sum()**.5/len(x)*ppy*100*(len(g)/(len(g)-1))**.5
TBL=(pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30'].dropna()/100)
def score(tw,le,ir,ix,a,b,ppy):
    s=(ix>=a)&(ix<b); t=tw[s]-ir[s]; l,low,hit=limited(tw[s],le[s]); l0=l; l=l-ir[s]; u=t.std()/l.std(); return dict(x=u*l-t,ix=ix[s],u=u,low=low,hit=hit,fall=dd(u*l+ir[s])/dd(tw[s]),srt=t.mean()/t.std()*ppy**.5,srl=l.mean()/l.std()*ppy**.5)
def goldset(sym,kind='learn',scale=1.):
    """twin and learner with the gold rule. xauusd -> GLD closes at 16:00; others their own price at 16:00 New York, futures style"""
    g=get(sym)
    if sym=='xauusd': W=RL.gld(); p=W['p']; ix=pd.DatetimeIndex(W['days']); full=ix.append(pd.DatetimeIndex([ix[-1]+pd.Timedelta('1D')])); ir=W['ir']
    else:
        st=pd.bdate_range(g.index[0].normalize()+pd.Timedelta('1D'),g.index[-1].normalize()); t=(st+pd.Timedelta('16h')).tz_localize(NY).tz_convert('UTC').tz_localize(None); i=g.index.searchsorted(t,side='right')-1; ok=(t-g.index[i])<pd.Timedelta('8h'); full=st[ok]; p=g.values[i[ok]].astype(float); ix=full[:-1]; ir=np.zeros(len(ix))
    st=(full+pd.Timedelta('16h')).tz_localize(NY).tz_convert('UTC').tz_localize(None); rv=rvday(g,st); v=S0.evol(p); nat=1.
    if sym!='xauusd':   # size so that the plain swing is like gold: same share of the time at the limit
        nat=.16/(pd.Series(v).expanding(60).median().bfill().values*252**.5)
    if kind=='learn': m=minswing(p,rv)
    elif kind=='oracle': d=np.r_[np.diff(p)/p[:-1],np.nan]; m=pd.Series(d**2)[::-1].rolling(20,min_periods=5).mean()[::-1].values**.5
    sv=np.where(np.isfinite(m),m,v); tw=goldw(p,v*nat); lw=goldw(p,sv*nat); W=dict(asset='gold',p=p,lo=np.ones(len(p)-1),ir=ir,fund=ir*0,hurt=np.ones(len(ir)),stop=np.zeros(len(ir),bool),fail=None); V=np.nan_to_num(v[:-1],nan=.01); 
    nt=nat if np.isscalar(nat) else nat[:-1]; f=lambda w:(S0.one(W,w,V)[0]-ir/252)*1+ir/252; return f(tw),f(lw),ir/252,ix,(p,rv,v,sv,tw,lw)
def btcset(kind='learn'):
    g=get('btc'); W=RL.btc(); p=W['p']; d0=pd.DatetimeIndex(W['days']); n=len(p)-1; bt=d0[0]+np.arange(n+1)*pd.Timedelta('6h'); sv=np.full(n+1,np.nan)
    for h in range(4):
        q=p[h::4]; st=bt[h::4]; v=S0.evol(q.copy())
        if kind=='oracle': d=np.r_[np.diff(q)/q[:-1],np.nan]; sv[h::4]=pd.Series(d**2)[::-1].rolling(20,min_periods=5).mean()[::-1].values**.5
        else: sv[h::4]=minswing(q.copy(),np.where(st>=g.index[0]+pd.Timedelta('1D'),rvday(g,st),np.nan))
    V=V4(p); tw=btcw(p); lw=btcw(p,sv); r,_=S0.one(W,tw,V); l,_=S0.one(W,lw,V); return r,l,W['ir'][:len(r)]/365,d0[:len(r)],(tw,lw,sv,V,p)
def showS(a,b,ba,bb,kind='learn'):
    o=[]; e=lambda m:f'{m[0]:+.2f} ({m[1]:.2f})'
    r,l,ir,ix,_=btcset(kind); q=score(r,l,ir,ix,T(ba),T(bb),365); print(f"S {kind} Bitcoin {ba[:4]}: gain {e(er(q['x'],q['ix'],'M',365))} low {q['low']:.3f} stop used {q['hit']} swing x{1/q['u']:.2f} fall ratio {q['fall']:.2f} ratio {q['srt']:.2f}->{q['srl']:.2f}"); X=[]
    for s in ALL:
        r,l,ir,ix,(p,rv,v,sv,tw,lw)=goldset(s,kind); s0=(ix>=T(a))&(ix<T(b))
        if s0.sum()<300: continue
        q=score(r,l,ir,ix,T(a),T(b),252); X.append(pd.Series(q['x'],q['ix'],name=s)); 
        d=np.r_[np.diff(np.log(p))][s0]; ql=lambda z: (np.log(z[:-1][s0]**2)+d**2/z[:-1][s0]**2); g=ql(v)-ql(sv)
        if s in('xauusd','xagusd','spxusd','eurusd'): print(f"S {kind} {s}: gain {e(er(q['x'],q['ix'],'M',252))} low {q['low']:.3f} swing x{1/q['u']:.2f} fall ratio {q['fall']:.2f} ratio {q['srt']:.2f}->{q['srl']:.2f} | forecast gain {np.nanmean(g):+.3f} ({np.nanstd(g)/len(g)**.5:.3f})")
        o.append((s,er(q['x'],q['ix'],'M',252)[0],q['low'],q['hit'],q['fall'],np.nanmean(g)))
    o=pd.DataFrame(o,columns='m gain low hit fall fc'.split()); ot=[x for x in X if x.name!='xauusd']; m=pd.concat(ot,axis=1).mean(axis=1); print(f"S {kind} the {len(ot)} other markets: mean gain {e(er(m.values,m.index,'M',252))}, markets up {(o.gain[o.m!='xauusd']>0).sum()}, lowest {o.low.min():.3f}, stops {o.hit.sum()}, typical fall ratio {o.fall.median():.2f}, forecast gain mean {o.fc.mean():+.3f}, markets better {(o.fc>0).sum()}")
# ---------- execution
LAMR=2500.
def hours(sym):
    g=get(sym); t=pd.date_range(g.index[0].ceil('h'),g.index[-1],freq='h'); ny=t.tz_localize('UTC').tz_convert(NY).hour
    if sym!='btc': keep=~np.isin(ny,(17,18)); t=t[keep]; ny=ny[keep]
    i=g.index.searchsorted(t,side='right')-1; ok=(t-g.index[i])<=pd.Timedelta('5min'); t=t[ok]; ny=np.asarray(ny)[ok]; p=np.log(g.values[i[ok]]); j=np.minimum(g.index.searchsorted(t+pd.Timedelta('5min'),side='right')-1,len(g)-1); return t,ny,p,np.log(g.values[j])
def feats(t,ny,p):
    n=len(p); r=np.diff(p,prepend=p[0]); gap=np.r_[np.diff(t.values)>np.timedelta64(4,'h'),True]; r0=np.where(np.r_[True,gap[:-1]],np.nan,r); v=pd.Series(r0**2).ewm(halflife=120,min_periods=100).mean()**.5; v=v.ffill().values
    L=lambda k:np.r_[np.zeros(k),p[k:]-p[:-k]]/(v*k**.5); D=np.eye(24)[ny]; X=np.c_[L(1),L(4),L(24),D*1.]; X[:,:3]=np.clip(X[:,:3],-4,4); y=np.append(r[1:],0)/v; y=np.where(gap,np.nan,np.clip(y,-6,6)); return X,y,v,gap
def fits(sym):
    t,ny,p,p5=hours(sym); X,y,v,gap=feats(t,ny,p); ok=np.isfinite(y)&np.isfinite(X).all(1); M=t.to_period('M'); ms=M.unique(); XX=[];XY=[]
    for m in ms: s=(M==m)&ok; s[np.flatnonzero(M==m)[-1]]=False; XX.append(X[s].T@X[s]); XY.append(X[s].T@y[s])
    return dict(t=t,ny=ny,p=p,p5=p5,X=np.nan_to_num(X),y=y,v=v,gap=gap,M=M,ms=ms,cx=dict(zip(ms,np.cumsum(XX,0))),cy=dict(zip(ms,np.cumsum(XY,0))))
def forecast(F,sym,prior):
    f=F[sym]; o=np.full(len(f['p']),np.nan); I=np.eye(27)*LAMR; B={}
    for m in f['ms'][6:]:
        pm=m-1; 
        if pm not in f['cx']: continue
        b0=np.zeros(27)
        if prior:
            ot=[F[s] for s in F if s!=sym and s!='btc' and pm in F[s]['cx']]
            if ot: b0=np.linalg.solve(sum(z['cx'][pm] for z in ot)+I,sum(z['cy'][pm] for z in ot))
        b=b0+np.linalg.solve(f['cx'][pm]+I,f['cy'][pm]-f['cx'][pm]@b0); s=(f['M']==m); o[s]=f['X'][s]@b; B[m]=b
    return o,B
def waits(f,o,sym,cap=24):
    """hours index at which a buy / a sell due at i is filled"""
    n=len(o); ok=np.isfinite(o)&~f['gap']
    if sym=='btc': ok&=f['ny']!=16
    R=[]
    for sg in(1,-1):
        w=ok&(sg*o<0); e=np.arange(n); nxt=np.arange(n)
        for i in range(n-2,-1,-1): nxt[i]=nxt[i+1] if w[i] else i
        t=f['t'].values; lim=np.minimum(np.searchsorted(t,t+np.timedelta64(cap,'h'),side='right')-1,n-1); R.append(np.minimum(nxt,lim))
    return R
def showX(F,a,b,ba,bb,detail=('btc','xauusd')):
    for pr in(0,1):
        P=[]; rows=[]
        for s in F:
            f=F[s]; o,B=forecast(F,s,pr); eb,es=waits(f,o,s); gb=(f['p5']-f['p5'][eb])*1e4; gs=(f['p5'][es]-f['p5'])*1e4; z=.5*(gb+gs); w=np.isfinite(o)&(f['t']>=T(ba if s=='btc' else a))&(f['t']<T(bb if s=='btc' else b)); S=pd.DataFrame(dict(z=z,gb=gb,gs=gs,h=f['ny'],m=f['M'],wt=.5*((eb-np.arange(len(o)))+(es-np.arange(len(o))))))[w]
            if len(S)<2000: continue
            y=f['y'][w]; ic=np.corrcoef(o[w][np.isfinite(y)],y[np.isfinite(y)])[0,1]; c=er(S.z.values/100,f['t'][w],'M',1); rows.append((s,c[0],c[1],ic)); 
            if s!='btc': P.append(S.groupby('m').z.mean().rename(s))
            if s in detail: h16=S[S.h==16]; print(f"X{pr+1} {s}: {c[0]:+.2f} ({c[1]:.2f}) bp a unit, buy {S.gb.mean():+.2f} sell {S.gs.mean():+.2f}, mean wait {S.wt.mean():.1f} h, link of forecast and move {ic:+.4f}, due at 16:00 NY {h16.z.mean():+.2f} ({h16.z.groupby(h16.m).mean().std()/h16.m.nunique()**.5:.2f}), hours {len(S)}")
        r=pd.DataFrame(rows,columns='m bp se ic'.split()); q=pd.concat(P,axis=1).mean(axis=1); print(f"X{pr+1} all {len(P)} minute markets {q.mean():+.2f} ({q.std()/len(q)**.5:.2f}) bp; markets up {(r.bp[r.m!='btc']>0).sum()}, above two errors {(r.bp>2*r.se).sum()}:",r.round(2).set_index('m').bp.to_dict())
if __name__=='__main__':
    import pickle,os
    if A[0]=='xfit': pickle.dump({s:fits(s) for s in ALL+['btc']},open('/tmp/c2learn/fits.pkl','wb')); print('ok')
    if A[0]=='xdev': showX(pickle.load(open('/tmp/c2learn/fits.pkl','rb')),'2010','2017','2018','2022')
    if A[0]=='sdev': showS('2010','2017','2018','2022'); showS('2010','2017','2018','2022','oracle')
    if A[0]=='exam': showS('2017','2025-03-22','2022','2025-07-01'); showX(pickle.load(open('/tmp/c2learn/fits.pkl','rb')),'2017','2025-03-22','2022','2025-07-01')
