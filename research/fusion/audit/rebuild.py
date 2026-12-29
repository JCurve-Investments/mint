"""Part 2: own small account of Full Trend, with and without the gentler entry. Raw files only, plain Python, no project code.
Taken from the written rules: signals, sizes, brake, 200-day rule, gentler entry, half/half, four Bitcoin books. Taken from reading the engine because the brief is silent: a book trades only if
its size moves by more than .20, or on entry, exit, or a switch of brake or 200-day rule; gold trades one session after its signal; 50/200 days are calendar days; swing = 20-day half-life.
Own and simpler: no exchange, no transfers, no margin. Coins fixed at 37.5% of the account, futures bring the holding to target; the futures difference earns or pays funding; the rest earns T-bills."""
import os,numpy as np,pandas as pd
OUT=os.path.dirname(os.path.abspath(__file__))+'/'; END='2025-07-01'
def rd(f): x=pd.read_csv(f,index_col=0,parse_dates=True).sort_index(); return x[x.index<END]
CB,BN=rd('/tmp/ext/coinbase_btcusd_1h.csv').close,rd('/tmp/ext/binance_btcusdt_1h.csv').close; FU=rd('/tmp/ext/binance_btcusdt_funding.csv').iloc[:,0]; GLD=rd('/tmp/e8/raw/y_GLD.csv').close.dropna(); GLD.index=GLD.index.normalize(); BILL=pd.to_numeric(rd('/tmp/ext/dtb3.csv').iloc[:,0],errors='coerce').dropna()
DAY=pd.date_range('2015-07-21','2025-06-30'); SIX=pd.date_range('2015-07-21','2025-07-01',freq='6h')
def price(kind):
    s=CB if kind=='coinbase' else pd.concat([CB[CB.index<BN.index[0]],BN]); s=s[~s.index.duplicated(keep='last')]; s.index=s.index+pd.Timedelta('1h')      # an hourly close is known one hour after the hour opens
    return s.reindex(SIX,method='ffill').values
def swing(q): 
    v=None; o=[np.nan]
    for i in range(1,len(q)): r2=(q[i]/q[i-1]-1)**2; v=r2 if v is None else v*2**(-1/20)+r2*(1-2**(-1/20)); o.append(v**.5)
    return np.array(o)
def one_book(q,up,vol,avg,target,per_year,gentle,band,strength=None):
    """sizes decided at each price, held until the next"""
    size=0.; val=top=1.; was_b=was_l=False; out=[]
    for i in range(len(q)):
        if i: val*=1+size*(q[i]/q[i-1]-1); top=max(top,val)
        b=val<.85*top; l=avg is not None and avg[i]==avg[i] and q[i]<avg[i]; want=0.
        if up[i] and vol[i]==vol[i]:
            want=min(target/(vol[i]*per_year**.5),1.)
            if gentle: want*=(1+min(strength[i]/(vol[i]*30**.5),1.))/2
            want=min(want*(.5 if b else 1)*(.5 if l else 1),.85)
        if want==0: size=0.
        elif size==0 or abs(want-size)>band or b!=was_b or l!=was_l: size=want
        was_b,was_l=b,l; out.append(size)
    return np.array(out)
def bitcoin(p,gentle,band):
    n=len(p); W=np.zeros((4,n)); V=np.full((4,n),.04)
    for h in range(4):
        q=p[h::4]; up=np.r_[np.zeros(30,bool),q[30:]>q[:-30]]; st=np.r_[np.zeros(30),q[30:]/q[:-30]-1]; a=pd.Series(q).rolling(200).mean().values; v=swing(q); w=one_book(q,up,v,a,.40,365,gentle,band,st)
        for k in range(4): j=np.arange(len(q))*4+h+k; ok=j<n; W[h,j[ok]]=w[ok]; V[h,j[ok]]=np.nan_to_num(v,nan=.04)[ok]
    return W.mean(0),V.mean(0)
def gold(band,cal=True):
    g=GLD; c=g.reindex(pd.date_range(g.index[0],DAY[-1])).ffill() if cal else g; up=(c.rolling(50).mean()>c.rolling(200).mean()).reindex(g.index).values; q=g[g.index>=DAY[0]]; k=len(g)-len(q); v=swing(g.values)[k:]; q_=q.values; u=up[k:]
    # the brake follows the book as held, one session late
    size=held=0.; val=top=1.; wb=False; dec=[]; hold=[]
    for i in range(len(q_)):
        if i: val*=1+held*(q_[i]/q_[i-1]-1); top=max(top,val)
        b=val<.85*top; w=min(min(.12/(v[i]*252**.5),1.)*(.5 if b else 1),.85) if u[i] else 0.; held=size
        if w==0: size=0.
        elif size==0 or abs(w-size)>band or b!=wb: size=w
        wb=b; hold.append(held)                                                                    # traded at this close: decided at the close before
    return pd.Series(hold,q.index).reindex(DAY).ffill().fillna(0).values,g.reindex(pd.date_range(g.index[0],DAY[-1])).ffill().reindex(DAY).values
def account(gentle,kind='spliced',fund='3%',band=.20,cost_b=.0012,cost_g=.0005,coin=.375,fee=.001,cal=True,billcut=.0025,crash=None,coinfee=.0025,late=0,drift=.02,hours=(0,1,2,3)):
    p=price(kind); wb,vol=bitcoin(p,gentle,band); wb=np.r_[np.zeros(late),wb[:-late]] if late else wb; wg,g=gold(band,cal)
    ir=np.maximum(BILL.reindex(pd.date_range('2009-01-02',DAY[-1])).ffill().reindex(DAY).values/100-billcut,0)/365; f=np.full(len(DAY),0. if fund=='zero' else .03/365)
    if fund=='actual': s=FU.groupby(FU.index.floor('D')).sum().reindex(DAY); f=np.where(s.notna(),s,f)
    E=1.; X=G=0.; old=0.; oldg=0.; r=[]; cost=0.; g0=np.r_[g[0],g[:-1]]
    for d in range(len(DAY)):
        E0=E
        for s in range(4):
            i=4*d+s
            if s==0:                                                                                 # midnight: gold as of the last close, yesterday's decision
                w=wg[d-1] if d else 0.; t=.5*w*E-G
                if w!=oldg or abs(t)>drift*E: c=abs(t)*cost_g; E-=c; cost+=c/E; G+=t; oldg=w
            t=.5*wb[i]*E-X
            if wb[i]!=old or (s==0 and abs(t)>drift*E): c=abs(t)*cost_b; E-=c; cost+=c/E; X+=t; old=wb[i]
            m=X*(p[i+1]/p[i]-1); E+=m; X+=m
            E+=((coin*E0-X)*f[d]+max(E0-coin*E0-G-(.1*E0 if crash is not None else 0),0)*ir[d]-coin*E0*coinfee/365)/4
        rg=(g[d]/g0[d]-1)+(.004-fee)/365; E+=G*rg; G*=1+rg                                             # GLD already paid 0.40; charge `fee` instead
        if crash is not None: E+=E0*crash[d]
        r.append(E/E0-1)
    return pd.Series(r,DAY),cost,wb,wg
def m(r,s): x=r[s:'2025-06-26'].values; e=np.r_[1,np.cumprod(1+x)]; return 100*(e[-1]**(365/len(x))-1),100*(1-e/np.maximum.accumulate(e)).max()
if __name__=='__main__':
    K=pd.read_csv('/home/user/mint/research/grand3/portfolio/out/daily.csv',index_col=0,parse_dates=True)['crash orders cautious']; K=K[K.index<END].reindex(DAY).fillna(0).values      # not raw: the project's modelled crash income, used only where said
    T=[('A raw files only, 3% funding',{}),('B = A plus the project\'s crash income',dict(crash=K)),('A, actual funding',dict(fund='actual')),('B, actual funding',dict(fund='actual',crash=K)),('A, zero funding',dict(fund='zero')),('A, Coinbase prices all the way',dict(kind='coinbase')),('A, costs doubled',dict(cost_b=.0024,cost_g=.001)),('A, no .20 band (sizes follow daily)',dict(band=0.)),('A, gold averages in sessions',dict(cal=False)),('A, Bitcoin 6 h late',dict(late=1)),('A, no coins held (futures only, pays funding)',dict(coin=0.)),('A, GLD fee 0.40, no coin fund fee',dict(fee=.004,coinfee=0.))]
    O=[]; D={}
    for t,k in T:
        for z in(0,1):
            r,c,wb,wg=account(z,**k); O.append(dict(run=t,version='gentler' if z else 'Full Trend',**{a+b:v for b,s in(('','2020-01-01'),('_2015','2015-10-01')) for a,v in zip(('ret','fall'),m(r,s))})); 
            if t[:3]in('A r','B ='): D[('own_gentler_' if z else 'own_fulltrend_')+t[0]]=r
            if t[0:3]=='A r': H=pd.DataFrame(dict(btc=wb[:-1].reshape(-1,4).mean(1),gold=wg),DAY); H.to_csv(f'/tmp/own_hold_{z}.csv')
    O=pd.DataFrame(O); O.to_csv(OUT+'rebuild.csv',index=False,float_format='%.3f'); print(O.round(2).to_string()); D=pd.DataFrame(D); D[:'2025-06-26'].to_csv(OUT+'daily_rebuild.csv',float_format='%.8f')
