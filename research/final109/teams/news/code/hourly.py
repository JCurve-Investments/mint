"""usage: hourly.py A|B|AB. Fast version with true times."""
import sys,pickle,numpy as np,pandas as pd,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/mint/research/resolve153");import res;from scipy import stats as st;from panel import *
W=sys.argv[1];h=pd.read_parquet(D+"h1.parquet").drop_duplicates(["s","t"]);h["t"]=pd.to_datetime(h.t,unit="s");O=h.pivot(index="t",columns="s",values="o").asfreq("h");Cc=h.pivot(index="t",columns="s",values="c").asfreq("h");Rb=(O["BTCUSDT"].shift(-1)/O["BTCUSDT"]-1).fillna(0)
A0=O.drop(columns="BTCUSDT");nx=A0.shift(-1);nx=nx.where(nx.notna(),Cc[A0.columns]);R=(nx/A0-1).clip(-.6,1);ok=A0.notna()&(A0.notna().rolling(720).sum()>=700);r=R.where(ok);ex=r.sub(r.mean(axis=1),axis=0);V=((ex.clip(-.2,.2)**2).ewm(halflife=240,min_periods=240).mean()**.5).shift(1).clip(lower=.001)   # row t: open t to open t+1; V known at t
Fu=pd.read_parquet(RAW+"funding.parquet");Fu["t"]=pd.to_datetime(Fu.t,unit="s").dt.round("h");Fu=Fu.groupby(["t","s"]).f.sum().unstack("s").reindex(index=A0.index,columns=A0.columns).fillna(0)
x,m,half,order=make()[:4];x["m"]=x.s.map(m);x["hf"]=x.s.map(half);x=x[x.m.isin(A0.columns)&((x.hf==W)|(W=="AB"))].sort_values(["t","s"]).reset_index(drop=True);x["e"]=(x.t+pd.Timedelta(minutes=10)).dt.ceil("h")
def fwd(H): c=ex.fillna(0).cumsum().shift(1).fillna(0);return ((c.shift(-H)-c)/(V*H**.5)).where(ok).clip(-6,6)   # sum of rows t..t+H-1
def back(H): c=ex.fillna(0).cumsum().shift(1).fillna(0);return ((c-c.shift(H))/(V*H**.5)).where(ok)
Fw={H:fwd(H) for H in(1,4,12,24)};P24=back(24)
def cell(q,c): g=pd.DataFrame(dict(t=q.e.values,m=q.m.values,c=np.asarray(c,float))).dropna().groupby(["t","m"]).c.mean().reset_index();return g
def at(M,g): i=M.index.get_indexer(g.t);j=M.columns.get_indexer(g.m);return np.where((i>=0)&(j>=0),M.values[i,j],np.nan)
def score(c,y,t,blk=28):
    k=np.isfinite(c)&np.isfinite(y);c,y,t=pd.Series(c[k]),pd.Series(y[k]),pd.Series(t[k]);a,b=c.rank()/len(c)-.5,y.rank()/len(y)-.5;b_=((t-pd.Timestamp("2019-10-01")).dt.days//blk).values;g=pd.DataFrame(dict(s=(a*b).values,k=b_)).groupby("k").s.agg(["sum","size"]);mu=g["sum"].sum()/g["size"].sum();sc=1/(a.std()*b.std());v=mu*sc;se=((g["sum"]-mu*g["size"])**2).sum()**.5/g["size"].sum()*sc;return dict(link=float(v),se=float(se),p=float(st.norm.sf(v/se)),n=len(c))
def book(g,cost,late=0):
    P=g.pivot(index="t",columns="m",values="c").reindex(index=A0.index,columns=A0.columns);S=P.fillna(0).rolling(24,min_periods=1).sum();N=P.notna().rolling(24,min_periods=1).sum();w=(S/N**.5).where(N>0,0.);w=(w/g.c.std()).clip(-2,2)*(.004/V/4).clip(upper=1).fillna(0);w=w.where(ok,0.).fillna(0);w=w.div(w.abs().sum(axis=1).clip(lower=1),axis=0).shift(late).fillna(0);hb=-w.sum(axis=1);gr=(w*(R.fillna(0)-Fu)).sum(axis=1)+hb*Rb;tn=w.diff().abs().sum(axis=1)+hb.diff().abs();d=gr.index.floor("D");f=lambda k:(gr-k*cost*tn).groupby(d).sum()[g.t.min().floor("D"):"2025-01-31"];return f(0),f(1),f(2),float(tn.groupby(d).sum().mean())
OUT={}
def run(nm,g,mon=True):
    o={H:score(g.c.values,at(Fw[H],g),g.t.values) for H in Fw};s=f"{nm:32s}"+" ".join(f"{H}h {v['link']:+.4f} ({v['se']:.4f})" for H,v in o.items())+f" n {o[24]['n']} p24 {o[24]['p']:.3f}"
    if mon:
        a,n,n2,tn=book(g,.0005);f=lambda z:res.sr(z);j=res.judge(a,n,n2,late=book(g,.0005,24)[1]);b=dict(gross=f(a)["sr"],net=f(n)["sr"],se_sr=f(n)["se"],x2=f(n2)["sr"],turn=tn)|{k:j.get(k) for k in("eq_pp","se","lo","hi","x2cost_pp","gross_pp","late_pp","link_with_mint")};b["account"]=j["account"];o["book"]=b;s+=f" | SR gross {b['gross']:+.2f} net {b['net']:+.2f} ({b['se_sr']:.2f}) x2 {b['x2']:+.2f} pts gross {b['gross_pp']:+.2f} net {b['eq_pp']:+.2f} ({b['se']:.2f}) x2 {b['x2cost_pp']:+.2f}"
    OUT[nm]=o;print(s,flush=True)
dm=lambda g:g.assign(c=g.c-g.c.expanding(300).mean().shift(1)).dropna()
q=x;print(W,len(q),q.m.nunique())
gn=cell(q,q.news);run("READER-R2",dm(gn));run("tone",dm(cell(q,q.tone)));w=q.w!=0;run("NEWS-RULES",cell(q[w],q.w[w]))
gw=cell(q,q.w);z=gn.merge(gw,on=["t","m"],suffixes=("a","b"));y=at(Fw[24],z);k=np.isfinite(y);rk=lambda v:pd.Series(v).rank()/len(v)-.5;u=lambda v:rk(v)/rk(v).std();dd=(u(z.ca.values[k])-u(z.cb.values[k]))*u(y[k]);b_=((z.t[k]-pd.Timestamp("2019-10-01")).dt.days//28).values;g_=pd.DataFrame(dict(s=dd.values,k=b_)).groupby("k").s.agg(["sum","size"]);mu=dd.mean();se=((g_["sum"]-mu*g_["size"])**2).sum()**.5/k.sum();OUT["NEWS-AI"]=dict(gain=float(mu),se=float(se),p=float(st.norm.sf(mu/se)));print("NEWS-AI",OUT["NEWS-AI"])
g=dm(gn);l=at(P24,g);sg=np.sign(g.c);a=g[(sg*np.sign(l)<0)&np.isfinite(l)];run("FOLLOW-R4",a.assign(c=np.sign(a.c)));a=g[(sg*np.sign(l)>0)];run("  with the last day",a.assign(c=np.sign(a.c)),False)
from sklearn.feature_extraction.text import HashingVectorizer;from tone import norm
hv=HashingVectorizer(n_features=2**18,alternate_sign=False,stop_words="english",norm="l2",binary=True);HH=hv.transform(q.title.map(norm));fresh=np.ones(len(q),bool);tt=q.t.values.astype("datetime64[s]").astype("int64")/86400
for s,i in q.groupby("s").indices.items():
    for a0 in range(0,len(i),1000):
        j=i[a0:a0+1000];lo=np.searchsorted(tt[i],tt[j[0]]-3.01);kk=i[lo:a0+1000];S=(HH[j]@HH[kk].T).toarray()>.4;gp=tt[j][:,None]-tt[kk][None,:];fresh[j]=~(S&(gp>0)&(gp<=3)).any(1)
g=dm(cell(q[fresh],q.news[fresh]));d=g.c.abs();th=d.expanding(300).quantile(2/3).shift(1);g=g[d>=th];run("GATES",g.assign(c=np.sign(g.c)))
j=q.title.str.contains(r"(?i)\b(?:surges?|soars?|jumps?|rall(?:y|ies)|skyrockets?|gains?|rises?|explodes?|pumps?)\b").astype(int)-q.title.str.contains(r"(?i)\b(?:plunges?|crash(?:es)?|drops?|sinks?|tumbles?|plummets?|falls?|slides?|slips?)\b").astype(int);run("  price words (after looking)",cell(q[j!=0],j[j!=0]))
pickle.dump(OUT,open(D+f"hr_{W}.pkl","wb"))
