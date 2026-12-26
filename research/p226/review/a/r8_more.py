from own import *
T=tb(); P=px(); M=mint(); cal=lambda s:s.reindex(pd.date_range(s.index[0],END-D)).fillna(0)
def three(name,fn):
    for lab,kw in (("plain",{}),("doubled cost",dict(cm=2.)),("late",dict(late=1))):
        m,n,w=stream(fn(**kw)); show(f"{name} {lab}",m,n)
        if lab=="plain": s=fn(**kw); q=s["2015-09-19":]; print("   sharpe all %.2f, in window %.2f, money %.2f"%(s.mean()/s.std()*365**.5,q.mean()/q.std()*365**.5,w.mean()))
# --- TRENDFUND-BTC
b=(1+P.btc.fillna(0)).cumprod(); l=np.log(b); r=l.diff(); v=np.sqrt((r**2).ewm(halflife=20,min_periods=60).mean())
def tf(K=(21,63,126,252)):
    now=sum(np.tanh((l-l.shift(k))/(v*k**.5)) for k in K); fut=sum(np.tanh((l-l.shift(k-5))/(v*k**.5)) for k in K); return (fut-now)*(1/len(K))   # sign only matters
B=M.best
for lab,lag,cm,K in (("plain",1,1.,(21,63,126,252)),("doubled cost",1,2.,(21,63,126,252)),("late",2,1.,(21,63,126,252)),("30/42/90/180",1,1.,(30,42,90,180)),("15/45/100/200",1,1.,(15,45,100,200)),("25/70/140/280",1,1.,(25,70,140,280)),("10/40/120/240 (mine)",1,1.,(10,40,120,240))):
    s=tf(K).dropna(); m=pd.Series(np.where(s<0,.5,1.),s.index).shift(lag).reindex(B.index).fillna(1.); n=mult(mb=m,cm=cm); show(f"TRENDFUND-BTC {lab}",B,n)
    if lab=="plain":
        on=M.hb>0; c=float(m[on].mean()); show("   over same-exposure twin",mult(mb=pd.Series(c,B.index)),n); print("   avg multiple",round(c,3),"min data for longest look-back:",s.index[0].date()); q=B.index<"2018"; print("   to 2017 %+.2f, from 2018 %+.2f"%(eq(B[q],n[q]),eq(B[~q],n[~q])))
# --- BRK-MONTH
G=pd.read_csv(f"{RAW}/b1/GCF.csv",index_col=0,parse_dates=True).close; G=G[(G>0)&(G.index<END)&(G.index.dayofweek<5)]; G=G[~G.index.duplicated()]; 
gl=pd.read_csv(f"{RAW}/b1/GLD.csv",index_col=0,parse_dates=True).adj; gl=gl[gl.index<END]
def leg(r,on,cost,ann,late,cm,start):
    v=r.ewm(halflife=20,min_periods=20).std().shift(2); h=(on*.10/ann**.5/v).clip(upper=1.5).fillna(0).shift(late).fillna(0); return cal((h*r-h.diff().abs().fillna(0)*cost*cm)[start:])
def month(gold,late=0,cm=1.,always=False):
    rb=P.btc.fillna(0); d=rb.index; nb=((d+D).month!=d.month)|(d.day<=3); g=gold.pct_change().fillna(0); i=pd.Series(np.arange(len(g)),g.index); pe=g.index.to_period("M"); ng=np.r_[pe[1:]!=pe[:-1],False]|((i-i.groupby(pe).transform("min"))<3).values
    if always: nb=nb|True; ng=ng|True
    L=[leg(rb,pd.Series(nb*1.,d),.001,365,late,cm,"2014-10-20"),leg(g,pd.Series(ng*1.,g.index),.0005,252,late,cm,"2005-01-01")]; k=[]
    for x in L: k.append((x*(.10/365**.5/x.rolling(365,min_periods=90).std().shift(2)).clip(upper=3)))
    return pd.concat(k,axis=1).mean(axis=1).fillna(0)["2005-04-04":]
three("BRK-MONTH (gold=GLD, own scaling)",lambda **k:month(gl,**k)); m,n,_=stream(month(gl)); m1,n1,_=stream(month(gl,always=True)); show("   turn-of-month over holding all month",n1,n)
# --- Q8-CARRY
inc="/tmp/e8/raw/income"; fr=lambda i:pd.to_numeric(pd.read_csv(f"{inc}/fred_{i}.csv",index_col=0,parse_dates=True).iloc[:,0],errors="coerce").dropna()
X={"GBP":("DEXUSUK",1,"GB"),"CAD":("DEXCAUS",-1,"CA"),"AUD":("DEXUSAL",1,"AU"),"NZD":("DEXUSNZ",1,"NZ"),"SEK":("DEXSDUS",-1,"SE"),"NOK":("DEXNOUS",-1,"NO"),"JPY":("DEXJPUS",-1,"JP"),"CHF":("DEXSZUS",-1,"CH"),"EUR":("DEXUSEU",1,"EZ"),"DKK":("DEXDNUS",-1,"DK"),"ZAR":("DEXSFUS",-1,"ZA"),"MXN":("DEXMXUS",-1,"MX"),"KRW":("DEXKOUS",-1,"KR"),"INR":("DEXINUS",-1,"IN"),"BRL":("DEXBZUS",-1,"BR")}
C=pd.DataFrame({k:fr(a)**s for k,(a,s,_) in X.items()}).sort_index().ffill(limit=5); C=C[C.index.dayofweek<5]["1985":]; C.loc["1999":,"DKK"]=np.nan; I={}
for k,c in {**{k:x[2] for k,x in X.items()},"USD":"US"}.items():
    s=[fr(q+c+"M156N") for q in ("IR3TIB01","IRSTCI01") if os.path.exists(f"{inc}/fred_{q}{c}M156N.csv")]
    if s: I[k]=s[0] if len(s)==1 else s[0].combine_first(s[1])
I=pd.DataFrame(I); print("last rate month by currency",{k:str(I[k].last_valid_index().date())[:7] for k in I})
def q8(late=0,cm=1.,ratelag=1,em_cost=.0004,ex=()):
    L=[k for k in C if k in I and k not in ex]; r=C[L].pct_change(fill_method=None).clip(-.3,.3).fillna(0); v=r.ewm(halflife=60,min_periods=120).std().where(C[L].notna()); g=I[L].sub(I.USD,axis=0); g.index=g.index.to_period("M"); W=pd.DataFrame(np.nan,C.index,L); mo=C.index.to_period("M"); ends=np.r_[np.flatnonzero(mo[1:]!=mo[:-1]),len(mo)-1]
    for e in ends:
        m=mo[e]-ratelag
        if m not in g.index: continue
        s=g.loc[m].where(v.iloc[e].notna()).dropna()
        if len(s)<4: continue
        k=s.rank(); k=k-k.mean(); k=k/k.abs().sum(); W.iloc[e]=0.; W.loc[W.index[e],s.index]=(k/v.iloc[e][s.index]*.01)
    W=W.ffill().fillna(0).shift(late).fillna(0); H=W.shift(2).fillna(0); dd=pd.Series(C.index,C.index).diff().dt.days.fillna(1); gi=g.shift(1).reindex(mo); gi.index=C.index; cst=pd.Series({k:(em_cost if k in ("ZAR","MXN","KRW","INR","BRL") else .0004) for k in L})
    z=(H*r).sum(axis=1)+(H*gi.fillna(0)/100).mul(dd/365,axis=0).sum(axis=1)-(H.diff().abs()*cst).sum(axis=1)*cm; return cal((z*.1/252**.5/z.where(z!=0).expanding(250).std().shift(1)).fillna(0))
three("Q8-CARRY",q8); 
for lab,k in (("rates two months old",dict(ratelag=2)),("emerging cost .10% a side",dict(em_cost=.001)),("without INR KRW BRL (no deliverable forward)",dict(ex=("INR","KRW","BRL")))): m,n,_=stream(q8(**k)); show("Q8 "+lab,m,n)
# --- INDEX-DIPS
Y=pd.read_parquet(f"{RAW}/tech1/yahoo.parquet",columns=["date","o","c","adj","m"]); Y["date"]=pd.to_datetime(Y.date); Y=Y[Y.date<END]
IDX="^AEX ^AXJO ^BSESN ^BVSP ^FCHI ^FTSE ^GDAXI ^GSPC ^GSPTSE ^HSI ^IBEX ^JKSE ^KLSE ^KS11 ^MXX ^N225 ^NZ50 ^SSMI ^STI ^STOXX50E ^TWII".split()
def dip(cm=1.,late=0,close=False,cost=.0003,fin=True):
    O={}
    for m in IDX:
        a=Y[Y.m==m].drop_duplicates("date").set_index("date").sort_index(); a=a[a.c>0]; r=np.log(a.c).diff(); bad=(r.abs()>.3); c=a.c[~bad]; o=a.o.reindex(c.index).where(lambda x:(x>0)&((x/c-1).abs()<.25),c); o=c if close else o
        l=np.log(c); s=l.diff().rolling(60,min_periods=40).std(); sig=((c>c.rolling(200).mean())&((l-l.shift(5))/(s*5**.5)<-1)).values; left=0; w=np.zeros(len(c))
        for i,q in enumerate(sig):
            left=5 if q else left-1; w[i]=left>0
        w=pd.Series(w,c.index).shift(late).fillna(0); ro=o/o.shift(1)-1                      # open j-1 to open j, held if w[j-2]
        h=w.shift(2).fillna(0); x=h*ro.fillna(0)-h.diff().abs().fillna(0)*cost*cm; dd=pd.date_range(c.index[200],c.index[-1]); O[m]=x.reindex(dd).fillna(0)-(h.reindex(dd).ffill().fillna(0)*T.reindex(dd) if fin else 0)
    return pd.DataFrame(O).mean(axis=1)
three("INDEX-DIPS",dip); m,n,_=stream(dip(close=True)); show("INDEX-DIPS next CLOSE in place of the opening print",m,n)
def capd(s):
    m,n,w=stream(s); d=n-m; k=.2/(d.std()/m.std()); return m,m+min(1,k)*d
m,n=capd(dip()); show("INDEX-DIPS cut to 20%",m,n); m,n=capd(dip(close=True)); show("INDEX-DIPS close, cut to 20%",m,n)
