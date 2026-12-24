"""M1 growth and shares: publication lag, first-published figures, own drift, market link, and what MINT would get."""
from common_b import *; import glob
R="/tmp/e8/raw/f109_slow/fred"; CC="AU CA DK JP KR NZ NO ZA SE CH GB".split(); fr=lambda s:pd.to_numeric(cs(f"{R}/{s}.csv").iloc[:,0],errors="coerce").dropna()
def z_(m,win=36): x=np.log(m).diff(3); return ((x-x.shift(1).rolling(win,min_periods=18).mean())/x.shift(1).rolling(win,min_periods=18).std()).clip(-2.5,2.5)
def bk(z,s,lag,hold=3,cost=.0005,dem=False):
    r=s.pct_change(); v=r.rolling(12,min_periods=6).std().shift(1); q=(z*.1/12**.5/1).rolling(hold,min_periods=1).mean().shift(lag); h=(q.reindex(r.index)/v).clip(-1.5,1.5); e=r-r.shift(1).expanding(24).mean() if dem else r; x=h*e-h.diff().abs()*cost; return x/x.std()
def ev(d,nm,L=12):
    one=d.mean(axis=1).dropna(); a,e=one.mean()*12**.5,boot(lambda q:q[:,0].mean()*12**.5,one.values[:,None],L,2000).std(); b_=sr(one,12); eb=boot(lambda q:sr(q[:,0],12),one.values[:,None],L,2000).std(); print(f"  {nm}: one country {a:+.2f} ({e:.2f}); basket {b_:+.2f} ({eb:.2f}); plus in {(d.mean()>0).sum()}/{d.shape[1]}; {one.index[0].year}-{one.index[-1].year}",flush=True); return one
S={c:fr(f"SPASTT01{c}M661N") for c in CC}; M={c:fr(f"MANMM101{c}M189S") for c in CC}
print("revised data; lag in months after the month measured (2 = published, 3 = team)")
for lag in (1,2,3,4,6,9,12): ev(pd.DataFrame({c:bk(z_(M[c]),S[c][:M[c].index[-1]+pd.Timedelta(days=120)],lag) for c in CC}),f"lag {lag}")
for a,e in (("1955","1984"),("1985","1999"),("2000","2012"),("2013","2025")): d=pd.DataFrame({c:bk(z_(M[c]),S[c][:M[c].index[-1]+pd.Timedelta(days=120)],3) for c in CC})[a:e]; ev(d.loc[:,d.notna().sum()>30],f"lag 3, {a}-{e}")
o=ev(pd.DataFrame({c:bk(z_(M[c]),S[c][:M[c].index[-1]+pd.Timedelta(days=120)],3,dem=True) for c in CC}),"lag 3, own drift removed")
for ct in (.001,.002): ev(pd.DataFrame({c:bk(z_(M[c]),S[c],3,cost=ct) for c in CC}),f"lag 3 cost {ct}")
for k in (1,6,12): 
    d={}
    for c in CC: x=np.log(M[c]).diff(k); z=((x-x.shift(1).rolling(36,min_periods=18).mean())/x.shift(1).rolling(36,min_periods=18).std()).clip(-2.5,2.5); d[c]=bk(z,S[c],3)
    ev(pd.DataFrame(d),f"growth over {k} months, lag 3")
print("FIRST-PUBLISHED: twice-yearly vintages, z from the vintage alone, held six months from the month after")
V={}
for f in glob.glob("/tmp/e8/raw/f109_devil_b/vint/MANMM101*.csv"):
    s,v=f.split("/")[-1][:-4].split("_"); V.setdefault(s[8:10],{})[v]=f
rows=[];Z1={};Z2={}
for c in V:
    for v,f in sorted(V[c].items()):
        q=pd.to_numeric(cs(f).iloc[:,0],errors="coerce").dropna(); z=z_(q).dropna()
        if len(z)<36: continue
        t=pd.Timestamp(v); age=(t.year-z.index[-1].year)*12+t.month-z.index[-1].month
        if age>4: continue
        for j in range(6):                      # forecasts for months t+1..t+6 use only this vintage
            Z1.setdefault(c,{})[t.to_period("M").to_timestamp()+pd.DateOffset(months=1+j)]=z.iloc[-1]
        zr=z_(M[c]).get(z.index[-1],np.nan)
        for j in range(6): Z2.setdefault(c,{})[t.to_period("M").to_timestamp()+pd.DateOffset(months=1+j)]=zr
        rows.append((c,v,age,z.iloc[-1],zr))
T=pd.DataFrame(rows,columns=["c","v","age","first","revised"]); print(T.groupby("c")[["age"]].agg(["mean","count"]).to_string()); print("  link of first-published with revised clue",round(T[["first","revised"]].dropna().corr().iloc[0,1],2))
def bk0(z,s): r=s.pct_change(); v=r.rolling(12,min_periods=6).std().shift(1); h=(z.reindex(r.index)*.1/12**.5/v).clip(-1.5,1.5); x=(h*r-h.diff().abs()*.0005)[z.index[0]:]; return x/x.std()
for nm,ZZ in (("first-published",Z1),("same dates, revised",Z2)): ev(pd.DataFrame({c:bk0(pd.Series(ZZ[c]).sort_index(),S[c]) for c in ZZ if len(ZZ[c])>40}),nm)
print("monthly revised clue 2012 on, same countries"); ev(pd.DataFrame({c:bk(z_(M[c]),S[c],3) for c in V})["2012":],"revised monthly")
print("BITCOIN with the 11-country M1 clue, and link with MINT")
P=btc().resample("MS").last(); P.index=P.index; r=P.pct_change(); zz=pd.DataFrame({c:z_(M[c]) for c in CC}).mean(axis=1); 
for lag in (2,3,4):
    v=r.rolling(12,min_periods=6).std().shift(1); h=(zz.rolling(3).mean().shift(lag).reindex(r.index)*.1/12**.5/v).clip(-1.5,1.5); x=(h*r-h.diff().abs()*.001).dropna(); rep(f"Bitcoin lag {lag} SR",sr(x,12),boot(lambda q:sr(q[:,0],12),x.values[:,None],6))
mm=pd.read_parquet(f"{RAW}/t3/best.parquet").best.dropna(); mm=mm.groupby(mm.index.to_period("M")).sum(); mm.index=mm.index.to_timestamp()
one=pd.DataFrame({c:bk(z_(M[c]),S[c],3) for c in CC}).mean(axis=1).dropna(); z=pd.concat([one,mm],axis=1).dropna(); print("  basket's link with MINT",round(z.corr().iloc[0,1],2),"SR on MINT's months",round(sr(z.iloc[:,0],12),2),len(z))
