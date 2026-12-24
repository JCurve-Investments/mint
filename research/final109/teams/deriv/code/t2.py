"""Funding at places never used: Binance BUSD and USDC contracts, Deribit USDC perpetuals."""
from cm import *
import carry as K
def daily(f,mn):f=f[f.t<END.value//10**9].drop_duplicates(["s","t"]).copy();f["d"]=(pd.to_datetime(f.t-60,unit="s")).dt.normalize();g=f.groupby(["d","s"]).f.agg(["sum","size"]);return g["sum"].where(g["size"]>=mn).unstack()
ix=pd.date_range("2021-01-01",END-D)
o=pd.read_parquet(f"{NEW}/fund_other.parquet");dr=pd.read_parquet(f"{NEW}/deribit_usdc.parquet");d2=pd.read_parquet(f"{N_}/deribit.parquet")
U=pd.read_parquet(f"{RAW}/income/funding.parquet");U=daily(U,1).reindex(ix)
B_=daily(o[o.s.str.endswith("BUSD")],1).reindex(ix);C_=daily(o[o.s.str.endswith("USDC")],1).reindex(ix);DD=daily(dr,20).reindex(ix)
B_.columns=[c[:-4] for c in B_];C_.columns=[c[:-4] for c in C_];B_.columns=[c for c in B_.columns];
PL=dict(busd=B_,usdc=C_,deribit=DD);T=TB.reindex(ix).ffill()
print({k:(v.shape[1],str(v.dropna(how='all').index[0])[:10],str(v.dropna(how='all').index[-1])[:10],int(v.notna().sum().sum())) for k,v in PL.items()})
def usdt(c):
    for x in(c+"USDT","1000"+c+"USDT"):
        if x in U:return U[x]
sh={}
for k,v in PL.items():
    a=[];
    for c in v:
        u=usdt(c)
        if u is None:continue
        z=pd.concat([v[c],u],axis=1).dropna();z.columns=["n","u"]
        if len(z)>200:a.append((c,z.n.mean()*36500,z.u.mean()*36500,len(z)))
    a=pd.DataFrame(a,columns="c new usdt n".split()).set_index("c");sh[k]=a;w=lambda q:float((a.new*a.n).sum()/(a.usdt*a.n).sum());print(k,"coins",len(a),"share all",round(w(a),3),"mean new",round(a.new.mean(),2),"usdt",round(a.usdt.mean(),2));print(a.loc[[x for x in("BTC","ETH","SOL","XRP") if x in a.index]].round(2))
# rules (r153 code, unchanged)
X={};tot={}
for k,v in PL.items():
    v=v.loc[:,v.notna().sum()>200];ok=v.notna();W=K.rules(v,v*0,ok,.003);X[k]={(r,cm):K.book(W[r],v,v*0,ok,.003,cm) for r in("original","always","park") for cm in(0.,1.,2.)};q={r:X[k][r,1.]-T for r in("original","always")}
    print("==",k,"coins",v.shape[1]);print("  TM-CARRY above bills",r4(boot(q["original"].dropna())),"x2",round(boot((X[k]["original",2.]-T).dropna())["value"],2));print("  always above bills",r4(boot(q["always"].dropna())));p_=(X[k]["park",1.]-X[k]["always",1.]).dropna();print("  PARK minus always",r4(boot(p_)),"x2",round(boot((X[k]["park",2.]-X[k]["always",2.]).dropna())["value"],2))
def pool_(r,cm,base=None):return pd.concat([(X[k][r,cm]-(T if base is None else X[k][base,cm])) for k in PL],axis=1).mean(axis=1).dropna()
print("PRIMARY TM-CARRY three places",r4(boot(pool_("original",1.))),"x2",r4(boot(pool_("original",2.))));y=pool_("original",1.);print({int(a):round(100*b_.sum(),2) for a,b_ in y.groupby(y.index.year)})
for a in("2022","2023"):print("since",a,r4(boot(y[a:])),"x2",round(boot(pool_("original",2.)[a:])["value"],2))
print("PRIMARY PARK three places",r4(boot(pool_("park",1.,"always"))),"x2",round(boot(pool_("park",2.,"always"))["value"],2));y=pool_("park",1.,"always");print({int(a):round(100*b_.sum(),2) for a,b_ in y.groupby(y.index.year)})
# Bitcoin alone, park at each place on funding that place pays, only 75% as in MINT
for k,v in PL.items():
    if "BTC" in v:
        f=v.BTC.dropna();r7=f.rolling(7).mean()*365;t=T.reindex(f.index);on=(.75*r7>t*365).astype(float).where(f.index.dayofweek==6).ffill().fillna(0).shift(1).fillna(0);d=(1-on)*(.75*t-(.75*f-.01/365))-on.diff().abs().fillna(0)*.75*.0015;print("BTC park-hold",k,"points of MINT (half)",r4(boot(.5*d)),"share",round(float(f.mean()/usdt("BTC").reindex(f.index).mean()),3))
# pairs
L=[];Y={}
for k,v in PL.items():
    for c in v:
        u=usdt(c)
        if u is None:continue
        z=pd.concat([u,v[c]],axis=1).dropna()
        if len(z)<100:continue
        spr=z.iloc[:,0]-z.iloc[:,1];q=spr.rolling(7).mean().values*365;S_=np.zeros(len(q));s=0.
        for i,x in enumerate(q):
            if np.isnan(x):continue
            if s==0 and abs(x)>.1:s=float(np.sign(x))
            elif s!=0 and(abs(x)<.02 or np.sign(x)!=s):s=0.
            S_[i]=s
        p=pd.Series(S_,spr.index).shift(1).fillna(0);y=p*spr-(p!=0)*T.reindex(p.index);cs=.002 if c=="BTC" else .003;Y[k+c]=y-cs*p.diff().abs().fillna(0);e=(p!=p.shift()).cumsum();g=y.groupby(e).agg(["sum","size"]);kk=p.groupby(e).first()!=0;t0=pd.Series(p.index,p.index).groupby(e).first();L.append(pd.DataFrame(dict(pl=k,c=c,g=100*g["sum"][kk],d=g["size"][kk],t=t0[kk],cost=200*cs)))
L=pd.concat(L);L["net"]=L.g-L.cost;q=lambda m,c="g":r4(tstat(L[c][m],L.t[m].dt.to_period("Q")));a=L.g<9e9;print("PRIMARY XFUND gross",q(a),"cost",L.cost.mean(),"net",q(a,"net"),"days",L.d.mean())
for k in PL:print(k,q(L.pl==k),"n coins",L.c[L.pl==k].nunique())
print("since 2022",q(L.t>="2022"),"majors",q(L.c.isin(["BTC","ETH"])),"book % a year",r4(boot(pd.DataFrame(Y).mean(axis=1))));L.to_parquet("out/t2x.parquet")
