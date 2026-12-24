"""All fall purchases never used to find the rule, as one book: every open trade gets an equal part, at most a tenth of the money each."""
from cm import *
a=pd.read_parquet("/tmp/work/micro/out/fall15_trades.parquet")[["s","i","g"]];a["src"]="r153"
d=pd.read_parquet(f"{RAW}/r153_devilb/k15x.parquet");print(d.columns.tolist(),d.s.nunique());L=[]
for s,q in d.groupby("s"):
    q=q.sort_values("t").drop_duplicates("t");c=pd.Series(q.c.values.astype(float),(q.t.values//15).astype(int));i=np.arange(c.index[0],c.index[-1]+1);v=c.reindex(i).values;r=np.r_[np.nan,np.log(v[1:]/v[:-1])];sd=np.sqrt(pd.Series(r*r).rolling(672,min_periods=538).mean().shift(1)).values;JJ=np.flatnonzero(np.nan_to_num(r/sd)<-5);fr=0
    for j in JJ:
        if j<fr or j+97>=len(v) or not np.isfinite(v[j+97]*v[j+1]):continue
        fr=j+96;L.append((s,i[j],v[j+97]/v[j+1]-1,"devil"))
b_=pd.DataFrame(L,columns=["s","i","g","src"]);c=pd.read_parquet("out/t3f.parquet");c=pd.DataFrame(dict(s=c.s,i=(c.t//900).astype(int),g=c.g/100,src="coinbase"));A=pd.concat([a,b_,c],ignore_index=True).drop_duplicates(["s","i"]);A["w"]=A.i//672;A=A[A.i<END.value//10**9//900-97]
f=lambda k,x:r4(tstat(100*A.g[k]-x,A.w[k]));al=A.g<9
for n,k in dict(all=al,r153=A.src=="r153",devil=A.src=="devil",coinbase=A.src=="coinbase",perps=(A.src!="coinbase")&(A.i>=1577836800//900)).items():print(n,"net .30",f(k,.3),"x2",round(f(k,.6)["value"],3))
y=pd.to_datetime(A.i*900,unit="s").dt.year;print((100*A.g-.3).groupby(y).agg(["mean","size"]).round(2))
A=A.sort_values("i").reset_index(drop=True);n=np.searchsorted(A.i,A.i,"right")-np.searchsorted(A.i,A.i-96,"right");w=np.minimum(.1,1/np.maximum(n,1));day=pd.to_datetime((A.i+97)*900,unit="s").dt.normalize()
fb=lambda k,c_=.003,m=al:pd.Series(((A.g-k*c_)*w).values,day).groupby(level=0).sum().reindex(pd.date_range("2016-01-01",END-D)).fillna(0)
o=J(fb(0),fb(1),fb(2),"MI1-LEAD-FALLS");print({q:o[q] for q in("eq_pp","se","hi","x2cost_pp","gross_pp","own","window","by_year","capital_share")})
o2=J(fb(0,.0016),fb(1,.0016),fb(2,.0016),"x_falls_cheap");print("at .08% a side",{q:o2[q] for q in("eq_pp","se","x2cost_pp")});A.assign(d=pd.to_datetime(A.i*900,unit="s")).to_parquet("out/t4.parquet")
