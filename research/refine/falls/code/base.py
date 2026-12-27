"""Shared parts: MINT and MINT + 200-day (bench), CORE and GROWTH rebuilt by part, all cut at 30 June 2025. Run from /tmp/run/falls."""
import os,sys,json; os.environ.setdefault('E8_RAW','/tmp/e8/raw'); sys.dont_write_bytecode=True
sys.path.insert(0,"/home/user/mint/research/refine/bench"); from dd import *
OUT='/home/user/mint/research/refine/falls/out/'; RP='/home/user/mint/research/'; F_=RAW+'/refine_falls/'; T=pd.Timestamp; A20='2020-01-01'
def cutc(x): x=x[x.index<END]; assert x.index.max()<END; return x
@njit(cache=True)
def _bk(px,sg,vol,low,band,cap,dd,cut,half,hasma):
    """one book with the 200-day rule; returns holding, brake state"""
    n=len(px); w=np.zeros(n); br=np.zeros(n); eq=pk=1.; h=0.; was=False
    for i in range(n):
        if i: eq*=1+h*(px[i]/px[i-1]-1); pk=max(pk,eq)
        b=eq<(1-dd)*pk; t=0.
        if sg[i]>0 and vol[i]==vol[i]: t=min(min(.4/(vol[i]*365**.5),1.)*(half if (hasma and low[i]) else 1.)*(cut if b else 1.),cap)
        if abs(t-h)>band or (t==0 and h>0) or (hasma and low[i]!=was and t!=h): h=t
        was=low[i]; w[i]=h; br[i]=b
    return w,br
def books(p6,ma=True,step=4,brake=True,half=.5,look=30):
    """p6 on a grid with `step` marks a day (closing mark included). Returns step books held on the grid, brake and below-200 states."""
    p=np.asarray(p6,float)[:-1]; n=len(p); W=np.zeros((step,n)); B=W.copy(); L=W.copy()
    for h in range(step):
        q=p[h::step]; v=ewsd(np.r_[np.nan,q[1:]/q[:-1]-1]); m=pd.Series(q).rolling(200).mean().values; low=np.where(np.isnan(m),False,q<m); s=np.zeros(len(q)); s[look:]=q[look:]>q[:-look]
        w,b=_bk(q,s,v,low,.2,.85,.15 if brake else 9.,.5,half,ma)
        for X,x in((W,w),(B,b),(L,low.astype(float))): X[h]=np.repeat(np.r_[0.,x],step)[step-h:][:n]
    return W,B,L
def long200(M): W,B,L=books(M.p6); return dict(wb=W.mean(0),wg=gold_hold(M)),W,B,L
def daily(): d=pd.read_csv(RP+'grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True); return cutc(d)
def episodes(x,least):
    e=(1+x).cumprod(); pk=np.maximum(e.cummax(),1); u=(e/pk-1).values; O=[]; i=0; n=len(u)
    while i<n:
        if u[i]<0:
            j=i
            while j<n and u[j]<0: j+=1
            q=i+int(np.argmin(u[i:j])); 
            if -u[q]>=least: O.append((i,q,j,-u[q]))
            i=j
        else: i+=1
    return O                                   # first losing day, lowest day, first day back at a high, depth
def hourly():
    """Coinbase to Aug 2017 then Binance, bar OPEN time index: o,h,l,c"""
    a=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True); b=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv',index_col=0,parse_dates=True); a.columns=b.columns=list('ohlc'); x=pd.concat([a[a.index<b.index[0]],b]).astype(float); x.index=x.index.floor('h'); x=cutc(x[~x.index.duplicated(keep='last')])
    g=pd.date_range('2015-07-20',END-pd.Timedelta('1h'),freq='h'); x=x.reindex(g); c=x.c.ffill(); q=c.shift(1).fillna(c); bad=(x.l<.6*np.minimum(q,c)); x.loc[bad,'o']=q[bad]; x.loc[bad,'l']=np.minimum(q,c)[bad]   # false print (15 April 2017: six cents)
    return pd.DataFrame({k:x[k].fillna(c) for k in 'ohlc'}|{'c':c})
# ---------- the two old engines, paths moved to this machine
def old():
    d=F_+'tree/'; 
    if not os.path.exists(d+'grand_reg'):
        os.makedirs(d+'grand_reg'); [os.symlink(RAW+'/'+k,d+k) for k in('t3','dd','b1')]; os.symlink(RAW+'/rest/y_GLD.csv',d+'y_GLD.csv')
        a=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True); pd.DataFrame(dict(t=(a.index-T(0))//pd.Timedelta('1s'),c=a.close.values)).to_csv(d+'grand_reg/cb_BTC-USD.csv',index=False)
    O=[]
    for f in('grand/review2/engine.py','grand2/review/challenger/code/eng.py'):
        s=open(RP+f).read().replace('"/tmp/e8/raw/"',f'"{d}"').replace("'/tmp/e8/raw/'",f"'{d}'"); m={'__name__':'x'}; exec(compile(s,f,'exec'),m); O.append(NS(**{k:v for k,v in m.items() if not k.startswith('__')}))
    return O
def reg_w(R,look=30,ma=200,h=16):              # copied from grand3/portfolio/code/lib.py
    s=R.at(h-1); f=R.at(h).values; days=R.CAL.isin(R.SES); v=(R.ewv(s)*365**.5).values; m=s.rolling(ma).mean().values if ma else None; s=s.values
    H=np.zeros(len(s)); BR=H.copy(); LO=H.copy(); a=0.; eq=pk=1.; was=False
    for i in range(len(s)):
        if i: eq*=1+a*(f[i]/f[i-1]-1); pk=max(pk,eq)
        low=bool(ma) and m[i]==m[i] and s[i]<m[i]
        if days[i] and i>=look:
            w=0.
            if s[i]>s[i-look]: w=min(min(1,.4/v[i])*(.5 if low else 1)*(.5 if eq<.85*pk else 1),.85)
            if (w==0 and a>0) or abs(w-a)>.2 or (ma and low!=was and w!=a): a=w
            was=low
        H[i]=a; BR[i]=eq<.85*pk; LO[i]=low
    return pd.Series(H,R.CAL),pd.Series(BR,R.CAL),pd.Series(LO,R.CAL)
def mixes():
    """parts of GROWTH (.9 of MINT + 200-day with GLD, crash orders) and CORE, points of the account by day; rebuilt = record is checked by the caller"""
    X,R=old(); D=pd.date_range(A20,'2025-06-30'); dly=daily(); bill,K,RES,CAT=[dly[k] for k in('T-bills','crash orders cautious','fund reserve cautious','SHRIX cautious')]
    wg=X.gold_hold(); W=X.btc_hold(ma=200); P=X.mint(W,wg,parts=True).reindex(D); z=(RES-bill).round(7); opn=(z-z.mode()[0]).abs()>3e-7
    G=pd.DataFrame({'Bitcoin trend':.9*P.b_gain,'gold':.9*P.g_gain,'costs':.9*(P.b_cost+P.b_drift+P.g_cost+P.g_drift+P.split),'pair, interest':.9*(P.b_pair+P.g_bill),'crash orders':K})
    w,br,lo=reg_w(R); g=R.gold(); px=R.at(16); idle=RES.reindex(R.CAL).fillna(0); full=R.account(w,g,idle,px); r=px.pct_change().fillna(0); hp=w.shift(1).fillna(0); rg=R.gd.reindex(R.CAL,method='ffill').pct_change().fillna(0); wp=g.shift(1).fillna(0)
    C=pd.DataFrame({'Bitcoin trend':.3*hp*r,'gold':.3*wp*rg,'idle trend money in the reserve':.3*(1-hp)*idle,'reserve':.2*idle,'SHRIX':.1*CAT.reindex(R.CAL),'gold idle interest':.3*(1-wp)*(R.bill-.0025/365).clip(lower=0)}).reindex(D); C['crash orders']=K; C['costs']=.6*full.reindex(D)-C[['Bitcoin trend','gold','idle trend money in the reserve','gold idle interest']].sum(axis=1)
    H=NS(wb_g=pd.Series(W.mean(0).reshape(-1,4).mean(1),X.DAYS).reindex(D),wb6_g=W.mean(0),W_g=W,t6=X.btc().index,wg_g=wg.reindex(D),wb_c=hp.reindex(D),wg_c=wp.reindex(D),brake_c=br.reindex(D),low_c=lo.reindex(D),res_open=opn,px16=px,rg=rg.reindex(D),X=X,R=R,w_c_full=w)
    return G,C,H,dly
