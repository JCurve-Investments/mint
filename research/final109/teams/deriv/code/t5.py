from cm import *;from yt import y;import slow
from concurrent.futures import ThreadPoolExecutor
S_="GC SI HG PL PA CL BZ NG HO RB ZC ZW ZS ZM ZL KC CT SB CC LE HE GF ES NQ YM RTY ZN ZB ZF ZT 6E 6J 6B 6A 6C 6S 6M".split()
p=f"{NEW}/fut.parquet"
if not os.path.exists(p):
    with ThreadPoolExecutor(6) as ex:R=list(ex.map(lambda s:(s,y(s+"%3DF",a=946684800)),S_))
    pd.concat([d.assign(s=s,t=(d.index.tz_localize("UTC").tz_convert("America/New_York")+pd.Timedelta(hours=2)).tz_localize(None).normalize()) for s,d in R if d is not None]).to_parquet(p)
d=pd.read_parquet(p);T=slow.releases();L=[]
for s,a in d.groupby("s"):
    a=a.dropna(subset=["c"]).drop_duplicates("t").set_index("t").sort_index();c=a.c.where(a.c>0);v=a.v.where(a.v>0);l=np.log(c);r=l.diff().clip(-.3,.3);sd=r.rolling(60,min_periods=40).std().shift(1);lv=np.log(v/v.rolling(60,min_periods=40).median().shift(1));dv=np.log(v/v.shift(1)).abs()
    big=((r/sd).abs()>=1.5)&~pd.Series(a.index.isin(T),a.index)&(dv<np.log(4));f=l.shift(-6)-l.shift(-1)
    L.append(pd.DataFrame(dict(t=a.index,s=s,g=-100*np.sign(r)*f.clip(-.5,.5),u=-(np.sign(r)*f/(sd*5**.5)).clip(-6,6),heavy=lv>=np.log(1.65),up=r>0))[big.values])
E=pd.concat(L).dropna();q=lambda k,c="g",x=0:r4(tstat(E[c][k]-x,E.t[k].dt.to_period("Q")));h=E.heavy
print("markets",E.s.nunique(),E.t.min(),E.t.max());print("PRIMARY net",q(h,x=.06));print("x2",q(h,x=.12)["value"]);print("gross",q(h));print("units",q(h,"u"));print("ordinary",q(~h));print("units ordinary",q(~h,"u"));print("falls",q(h&~E.up),"rises",q(h&E.up))
G=dict(metal="GC SI HG PL PA",energy="CL BZ NG HO RB",farm="ZC ZW ZS ZM ZL KC CT SB CC LE HE GF",shares="ES NQ YM RTY",bonds="ZN ZB ZF ZT",fx="6E 6J 6B 6A 6C 6S 6M")
for g,x in G.items():print(g,q(h&E.s.isin(x.split()),x=.06))
print("gold",q(h&(E.s=="GC"),x=.06));
for a,z in((2000,2010),(2010,2018),(2018,2026)):print(a,q(h&(E.t.dt.year>=a)&(E.t.dt.year<z),x=.06))
E.to_parquet("out/t5.parquet")
