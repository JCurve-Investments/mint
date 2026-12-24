"""Review items 3 and 4: carry 1973-85, month-end 1977-2002 (and the same code on later years), night before Fed 1994-99."""
import json, numpy as np, pandas as pd
from scipy.stats import norm
N="/tmp/t2/raw"; R="/tmp/e8/raw"; END=pd.Timestamp("2025-07-01")
f=lambda n:(lambda a:pd.to_numeric(a.iloc[:,0],errors="coerce").dropna())(pd.read_csv(f"{N}/{n}.csv",index_col=0,parse_dates=True))
print("--- carry"); import os
jp=f("f_FX_JP")["1971":"1988"]; dj=f("f_DEXJPUS"); me=1/dj.groupby(dj.index.to_period("M")).last(); av=1/dj.groupby(dj.index.to_period("M")).mean(); q=jp.copy(); q.index=q.index.to_period("M"); i=q.index.intersection(me.index); print("yen file vs daily: average gap to month END %.4f%%, to month AVERAGE %.4f%%"%(100*(q[i]/me[i]-1).abs().median(),100*(q[i]/av[i]-1).abs().median()))
known={"GB":2.27,"JP":1/238.8,"CH":1/1.62,"CA":1/1.157,"DE":1.95583/1.74,"FR":6.55957/4.07,"IT":1936.27/805,"SE":1/4.15,"AU":1.105}
fx={};ir={}
for c in "DE JP GB CH CA AU FR IT NL BE SE NO DK ES AT FI IE NZ PT GR US".split():
    r=None
    for k in ("IR3TIB01","IRSTCI01","IRSTCB01","INTDSR"):
        if os.path.exists(f"{N}/f_{k}_{c}.csv"): s=f(f"f_{k}_{c}"); r=s if r is None else r.combine_first(s)
    ir[c]=r
    if c!="US": fx[c]=f(f"f_FX_{c}")
X=pd.DataFrame(fx); I=pd.DataFrame(ir); X.index=X.index.to_period("M"); I.index=I.index.to_period("M"); X,I=X["1970":"1986"],I["1970":"1986"]
print({c:(round(X[c]["1980-01"],4),round(v,4)) for c,v in known.items()}); print("rate levels 1980-01",I.loc["1980-01"].round(1).to_dict())
def boot(x,ppy,L=12,B=4000): x=np.asarray(x);k=len(x)//L;g=x[:k*L].reshape(k,L);w=np.random.default_rng(3).integers(0,k,(B,k));return g[w].mean((1,2)).std()
def carry(delay=2,flip=False,only=None,a="1973-04",z="1985-12",cost=.001,top=0,ew=False):
    r=(1/X if flip else X).pct_change(fill_method=None).clip(-.3,.3); L=only.split() if only else [c for c in X if I[c].notna().any()]; G=I[L].sub(I.US,axis=0); r=r[L]; W=pd.DataFrame(0.,r.index,L); 
    for t in range(14,len(r)):
        g=G.iloc[t-delay]; h=r.iloc[max(0,t-24):t]; v=h.std().where(h.count()>=12); g=g.where(v.notna()).dropna()
        if len(g)<4: continue
        k=g.rank()-(len(g)+1)/2; w=k/k.abs().sum()/(1 if ew else v[g.index]); W.iloc[t,[L.index(c) for c in g.index]]=w.values
    sp=(W*r.fillna(0)).sum(axis=1); inc=(W*G.shift(1).fillna(0)/1200).sum(axis=1); n=(sp+inc-W.diff().abs().sum(axis=1)*cost)[a:z]; s=n.std(); return "SR %.2f (%.2f) spot %.2f interest %.2f n %d"%(n.mean()/s*12**.5,boot(n,12)/s*12**.5,sp[a:z].mean()/s*12**.5,inc[a:z].mean()/s*12**.5,len(n))
for nm,k in {"rule":{}, "rate one month fresher":dict(delay=1),"UPSIDE DOWN":dict(flip=True),"free seven":dict(only="DE GB CA CH JP NL BE"),"equal money":dict(ew=True),"G7+CH w/o hard controls 1973-85":dict(only="DE GB CA CH JP NL BE SE AU NO DK"),"to 1979-12":dict(z="1979-12"),"1980 on":dict(a="1980-01")}.items(): print(nm,carry(**k))
print("--- month end")
def yj(p):
    r=json.load(open(p))["chart"]["result"][0]; q=r["indicators"]["quote"][0]; ix=pd.to_datetime(r["timestamp"],unit="s",utc=True).tz_convert("America/New_York").tz_localize(None).normalize(); a=pd.DataFrame(dict(o=q["open"],c=q["close"]),ix).dropna(); return a[~a.index.duplicated()]
def bond(y,yrs=30): y=y/100; dt=pd.Series(y.index,y.index).diff().dt.days/365; p=y.shift(1); d=(1+y/2)**(-2*yrs); return (1+(p/y*(1-d)+d-1+p*dt).fillna(0)).cumprod()
y1=yj(f"{N}/tyx.json").c; y1=y1[y1>0]; print("yield range",y1.min(),y1.max(),"biggest day",y1.diff().abs().max()); T1=bond(y1)
tn=pd.read_csv(f"{R}/b1/TNX.csv",index_col=0,parse_dates=True); tn=tn.close.dropna(); tn=tn[(tn>0)&(tn.index<END)]; T2=bond(tn,10)
def mend(T,a,z,back=0,bl=0,hold=4,exits=0):
    P={}
    for m in "AEX AXJO BFX FCHI FTSE GDAXI GSPTSE HSI N225 SSMI".split():
        c=pd.read_csv(f"{R}/early/y_{m}.csv",index_col=0,parse_dates=True).c.dropna(); c=c[(c.index<END)&(c>0)]; B=(T.shift(bl)).reindex(c.index,method="ffill",limit=3); d=pd.concat([c,B],axis=1,keys=["s","b"]).dropna()[:z]; per=d.index.to_period("M"); last=np.flatnonzero(np.r_[per[1:]!=per[:-1],False]); O={}
        for q in range(1,len(last)):
            p,e=last[q-1],last[q]; s=e-hold-back
            if e-p<18 or s<=p+1: continue
            u=np.sign(d.s.iloc[s]/d.s.iloc[p]-d.b.iloc[s]/d.b.iloc[p]); O[per[e]]=-u*(d.s.iloc[s+hold]/d.s.iloc[s]-1)
        P[m]=pd.Series(O)[a:]
    Q=pd.DataFrame(P); x=Q.mean(axis=1).dropna(); return "%.3f%% (%.3f) months %d, markets right %d/%d"%(100*x.mean(),100*boot(x,12),len(x),(Q.mean()>0).sum(),Q.shape[1])
print("rule",mend(T1,"1977","2002-07-31")); print("bond one day older (US yield closes after Asia and Europe)",mend(T1,"1977","2002-07-31",bl=1)); print("10-year bond",mend(T2,"1977","2002-07-31")); print("control",mend(T1,"1977","2002-07-31",back=10)); print("same code, old window 2002-08 to 2025-06, 10-year",mend(T2,"2002-08","2025-06-30")); print("  its control",mend(T2,"2002-08","2025-06-30",back=10)); print("1990-2002",mend(T1,"1990","2002-07-31"))
print("--- Fed"); s=yj(f"{N}/spy9.json"); K="""1994:2-4 3-22 5-17 7-6 8-16 9-27 11-15 12-20;1995:2-1 3-28 5-23 7-6 8-22 9-26 11-15 12-19;1996:1-31 3-26 5-21 7-3 8-20 9-24 11-13 12-17;1997:2-5 3-25 5-20 7-2 8-19 9-30 11-12 12-16;1998:2-4 3-31 5-19 7-1 8-18 9-29 11-17 12-22;1999:2-3 3-30 5-18 6-30 8-24 10-5 11-16 12-21"""
F=pd.DatetimeIndex([pd.Timestamp(f"{l.split(':')[0]}-{d}") for l in K.split(";") for d in l.split(":")[1].split()]); import re; E=[]
for y in range(1994,2000):
    for t in re.findall(r"<h5[^>]*>([^<]*?) Meeting - \d{4}",open(f"{N}/fomc{y}.htm").read()): E.append((y,t))
print(len(F),"from memory; page lists",len(E)); 
D=[]
for y,t in E: w=re.findall(r"[A-Z][a-z]+",t); n=re.findall(r"\d+",t); D.append(pd.Timestamp(f"{w[-1]} {n[-1]} {y}"))
print("dates that differ",set(D)^set(F))
def cmp(x,m,n): a,c=x[m],x[~m]; w=np.sort(a.values)[2:-2].mean(); print(n,"extra %.1f bp (%.1f)"%(1e4*(a.mean()-c.mean()),1e4*(a.var()/len(a)+c.var()/len(c))**.5),"on %.1f off %.1f n %d; without 2 best and 2 worst %.1f"%(1e4*a.mean(),1e4*c.mean(),len(a),1e4*w))
z=s["1993-12-31":"1999-12-31"]; on=(z.o/z.c.shift(1)-1).dropna(); dd=(z.c/z.o-1).reindex(on.index); cc=(z.c/z.c.shift(1)-1).dropna(); m=on.index.isin(F); cmp(on,m,"night before"); prev=np.r_[m[1:],False]; cmp(dd,prev,"day session before decision"); cmp(on,prev,"night one earlier"); cmp(cc,m,"close to close, decision day"); cmp(cc,prev,"close to close, day before"); print("share of opens equal to previous close",(on==0).mean())
