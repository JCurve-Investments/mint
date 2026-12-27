"""Topic 8: CORE's recorded level, and the tax on every win, rebuilt by a second author from raw prices and the written words. No line of the old engines is imported; the bench is used for nothing but dates and T-bills."""
import numpy as np,pandas as pd,json,os
OUT='/home/user/mint/research/round4/partials/out/'; E=pd.Timestamp('2025-07-01'); rd=lambda f:pd.read_csv(f,index_col=0,parse_dates=True)
a=rd('/tmp/ext/coinbase_btcusd_1h.csv').close.astype(float); b=rd('/tmp/ext/binance_btcusdt_1h.csv').close.astype(float); p=pd.concat([a[a.index<b.index[0]],b]); p.index=p.index.floor('h')+pd.Timedelta('1h'); p=p[~p.index.duplicated()].sort_index(); p=p.reindex(pd.date_range(p.index[0],E,freq='h')).ffill(); p=p.where(p>.5*p.rolling(24).median()).ffill(); assert p.index.max()<=E
ny=p.copy(); ny.index=ny.index.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None); ny=ny[~ny.index.duplicated()]
def at(h): x=ny[ny.index.hour==h]; x.index=x.index.normalize(); return x[x.index<E]
s15,s16=at(15),at(16); g=rd('/tmp/e8/raw/y_GLD.csv').adj; g=g[g.index<E]; ses=g.index; tb=pd.to_numeric(rd('/tmp/e8/raw/t3/dtb3.csv').iloc[:,0],errors='coerce').ffill()
cal=pd.date_range('2015-07-21','2025-06-30'); bill=(tb.reindex(cal,method='ffill')/36500); L=.5**(1/20)
def vol(x):
    r=x.pct_change().values; v=np.full(len(r),np.nan); q=np.nan
    for i in range(len(r)):
        if r[i]==r[i]: q=r[i]**2 if q!=q else L*q+(1-L)*r[i]**2
        v[i]=q
    return pd.Series(v**.5,x.index)
def book(sig,fill,s,size,low,open_,band=.2):
    """decided on `sig` price, held from that day's fill; index of the book on fill prices, without costs"""
    H=np.zeros(len(sig)); idx=top=1.; h=0.; was=False
    for i in range(len(sig)):
        if i: idx*=1+h*(fill[i]/fill[i-1]-1); top=max(top,idx)
        if open_[i]:
            t=0. if not s[i]>0 else min(size[i]*(.5 if low[i] else 1)*(.5 if idx<.85*top else 1),.85)
            if (t==0 and h>0) or abs(t-h)>band or (low[i]!=was and t!=h and s[i]>0): h=t
            was=low[i]
        H[i]=h
    return H
# --- trend in funds, 16:00 New York: Bitcoin by the 15:00 price, share-market days only; a coin fund (.25% a year)
S,F=s15.reindex(cal).ffill(),s16.reindex(cal).ffill(); op=np.asarray(cal.isin(ses)); up=(S>S.shift(30)).astype(float).values; v=vol(S).values*365**.5; m=S.rolling(200).mean(); hb=book(S.values,F.values,up,np.minimum(.4/v,1),(S<m).values,op)
G=g.reindex(pd.date_range('2014-06-01','2025-06-30')).ffill(); sg=(G.rolling(50).mean()>G.rolling(200).mean()).astype(float); gs=g['2014-06-01':]; vg=vol(gs)*252**.5; w=book(gs.values,gs.values,sg.reindex(gs.index).values,np.minimum(.12/vg.values,1),np.zeros(len(gs),bool),np.ones(len(gs),bool)); hg=pd.Series(np.r_[0,w[:-1]],gs.index).reindex(cal).ffill().fillna(0).values
rb=F.pct_change().fillna(0).values; rg=g.reindex(cal).ffill().pct_change().fillna(0).values; D='/home/user/mint/research/grand3/portfolio/out/daily.csv'; d=rd(D); d=d[d.index<E]; z=slice('2020-01-01','2025-06-26')
# --- reserve in funds, own reading of rule D: nearest CME contract less coin at 16:00, median of 5 sessions above 10% and T-bills, one session later
c=rd('/tmp/e8/raw/b1/BTCF.csv').close; c=c[c.index<E]; c.index=c.index.normalize(); k=s16.reindex(c.index); 
def expiry(t):
    q=pd.date_range(t.normalize().replace(day=1),periods=31); q=q[q.month==t.month]; e=q[q.dayofweek==4][-1]; 
    if t>e: n=(t+pd.offsets.MonthBegin(1)); q=pd.date_range(n,periods=31); q=q[q.month==n.month]; e=q[q.dayofweek==4][-1]
    return e
ex=pd.DatetimeIndex([expiry(t) for t in c.index]); gap=(c/k-1)*365/np.maximum((ex-c.index).days,1); md=gap.rolling(5).median(); tb_=bill.reindex(c.index).values*365; st=np.zeros(len(c)); on=0
for i in range(1,len(c)):
    j=i-1
    if on and md.iloc[j]<tb_[j]: on=0
    elif not on and md.iloc[j]>max(.10,tb_[j]): on=1
    st[i]=on
same=np.r_[False,ex[1:]==ex[:-1]]; carry=np.where(same,k.pct_change().fillna(0)-c.pct_change().fillna(0)*(c.shift(1)/k.shift(1)).fillna(1),0); held=np.r_[0,st[:-1]]; ch=np.abs(np.diff(st,prepend=0)); rs=pd.Series(.5*held*carry-.5*ch*.0015-.5*held*(~same)*.0005-.5*held*.0025/252,c.index).reindex(cal).fillna(0)
def account(res):
    e=1.; rows=[]; pb=np.r_[0,hb[:-1]]; pg=np.r_[0,hg[:-1]]; bl=bill.values; cb=.0005+.02*np.nan_to_num(v/365**.5); idle=bl+res
    o=.5*pb*rb+.5*pg*rg+.5*(1-pb)*idle+.5*(1-pg)*np.maximum(bl-.0025/365,0)-.5*pb*.0025/365-.5*np.abs(np.diff(hb,prepend=0))*cb-.5*np.abs(np.diff(hg,prepend=0))*.0005-.5*np.abs(pb*(rb-(.5*pb*rb+.5*pg*rg)))*cb*op-.5*np.abs(pg*(rg-(.5*pb*rb+.5*pg*rg)))*.0005*op; return pd.Series(o,cal)
def st_(x,t): e=(1+x).cumprod(); y=x-t; return dict(ret=100*(e.iloc[-1]**(365/len(x))-1),fall=100*float((1-e/np.maximum(e.cummax(),1)).max()),sharpe=float(y.mean()/y.std()*365**.5))
bl=bill[z]; old=d['CORE'][z]; O={}
shift=rs-rs[z].mean()+.5/36500                     # planning reviewers' level: +.5 a year above T-bills
own=.6*account(shift.values)[z]+.2*(bl+shift[z])+.1*d['SHRIX cautious'][z]+.1*0+d['crash orders cautious'][z]; saved=(d['fund reserve cautious']-d['T-bills']).reindex(cal).fillna(0); mid=.6*account(saved.values)[z]+.2*d['fund reserve cautious'][z]+.1*d['SHRIX cautious'][z]+d['crash orders cautious'][z]
O['CORE recorded']=st_(old,bl); O['CORE rebuilt, trend and reserve from raw']=st_(own,bl); O['CORE rebuilt, trend from raw, saved reserve']=st_(mid,bl); O['link, day by day']=float(own.corr(old)); O['trend part alone, rebuilt']=st_(account(0*rs.values)[z],bl); O['reserve before levelling, points a year above T-bills on its own money']=dict(mine=float(36500*rs[z].mean()),share_open=float(st[c.index>='2020'].mean())); yr=lambda x:{int(y):float(100*((1+q).prod()-1)) for y,q in x.groupby(x.index.year)}; O['years recorded']=yr(old); O['years rebuilt']=yr(own)
di=own-old; O['difference a year']=float(36500*di.mean()); q=np.random.default_rng(1).integers(0,len(di)-90,(1000,len(di)//91)); O['its error']=float(36500*np.array([di.values[(i[:,None]+np.arange(91)).ravel()].mean() for i in q]).std())
print(json.dumps(O,indent=0,default=float))
# --- tax on every win, Best MINT as recorded: three instruments (coins .375 always, contract short, gold), average cost, 30% on each winning sale, on funding and interest received, no relief, paid at year's end
import sys; sys.path.insert(0,'/home/user/mint/research/refine/bench'); os.environ['E8_RAW']='/tmp/e8/raw'; sys.dont_write_bytecode=True
import dd; M=dd.real(); mm=dd.mint(M); P=dd.account(M,mm,parts=True,start=None); i0=int(np.flatnonzero(M.days==pd.Timestamp('2020-01-01'))[0]); i1=int(np.flatnonzero(M.days==pd.Timestamp('2025-06-26'))[0])+1; rec=pd.read_csv('/home/user/mint/research/refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True)['Original Best MINT'][z]
Gf=g.reindex(M.days).ffill().values; r=P.total.values.copy(); 
def tax(r,gold,tol,rate=.3,avgday=True):
    e=1.; pos={'c':[0.,0.],'f':[0.,0.],'g':[0.,0.]}; yearwin=0.; net=1.; out=[]; yr0=1.; paid=1.
    def move(k,tar,px):
        nonlocal yearwin
        u,cost=pos[k]
        if abs(tar-u)*px<=tol*e and not (tar==0 and u!=0): return
        if u==0 or u*tar>0 and abs(tar)>=abs(u): cost=(u*cost+(tar-u)*px)/tar if tar else 0.; pos[k]=[tar,cost]; return
        sold=u if u*tar<=0 else u-tar; yearwin+=max(sold*(px-cost),0); pos[k]=[tar,px if u*tar<0 else cost]
    for i in range(i0,i1):
        for q_ in range(4):
            j=4*i+q_; px=M.p6[j]; wt=.5*mm['wb'][j]; chg=j==0 or mm['wb'][j]!=mm['wb'][j-1]
            if q_==0: move('c',.375*e/px,px)          # resets once a day; the contract also moves when a book trades
            if q_==0 or chg: move('f',(wt-.375)*e/px,px)
        move('g',.5*mm['wg'][i-1]*e/gold[i-1],gold[i-1]); e0=e; e*=1+r[i]; f=.5*(.75-P.wb.values[i])*M.fund[i]/365*e0; yearwin+=max(f,0)+max(P.gold_cash.values[i],0)*e0
        d_=M.days[i]
        if i==i1-1 or M.days[i+1].year!=d_.year:
            if i==i1-1:
                for k,px in(('c',M.p6[4*i+4]),('f',M.p6[4*i+4]),('g',gold[i])): yearwin+=max(pos[k][0]*(px-pos[k][1]),0)
            gross=e/yr0; paid*=gross*(1-rate*yearwin/e); out.append((d_.year,round(100*yearwin/e,1))); yr0=e; yearwin=0.
    n=(i1-i0)/365; return 100*(paid**(1/n)-1),out
rr=r.copy(); rr[i0:i1]=rec.values; T={}
for nm,(x,y,t) in {'gold fund, reset zone .4% (as the first author)':(rr,Gf,.004),'no zone, every reset is a sale':(rr,Gf,0.),'zone 1%':(rr,Gf,.01),'gold future':(r,M.pg,.004)}.items(): v_,yw=tax(x,y,t); T[nm]=dict(after_tax=v_,winnings_taxed_by_year=yw)
O['tax on every win, Original Best MINT']=T|{'first author':9.6}; print(json.dumps(T,indent=0,default=float)); json.dump(O,open(OUT+'p8.json','w'),indent=1,default=float)
