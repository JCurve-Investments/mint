"""usage: test.py A | B | AB. Frozen rules of PLAN.md."""
import sys,json,pickle,re,numpy as np,pandas as pd,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/mint/research/resolve153");import res;from scipy import stats as st
from panel import *;from tone import norm
from sklearn.feature_extraction.text import HashingVectorizer,TfidfTransformer;from sklearn.linear_model import Ridge
W=sys.argv[1];x,m,half,order,O,C,F,R,ok,ex,V=make();day1=pd.Timedelta(days=1);END=x.day.max()
bt=prices()[0]["BTCUSDT"];Rb=(bt.shift(-1)/bt-1);Fb=pd.read_parquet(RAW+"funding.parquet",filters=[("s","==","BTCUSDT")]);Fb=Fb.assign(d=pd.to_datetime(Fb.t,unit="s").dt.floor("D")).groupby("d").f.sum().reindex(O.index).fillna(0)
x["m"]=x.s.map(m);x["h"]=x.s.map(half);x=x[x.day<END].sort_values(["t","s"]).reset_index(drop=True)
Yx=lambda h:sum(ex.shift(-j) for j in range(1,h+1))/(V.shift(0)*h**.5)      # ex at row d+1 = open d+1 to open d+2; V at d uses returns up to row d, whose end is the open of d+1
Vk=V.shift(1)            # row d: swing known at the open of day d
ys={h:(sum(ex.shift(-j) for j in range(1,h+1))/(Vk.shift(-1)*h**.5)).clip(-6,6).stack().rename("y") for h in(1,5,20)}
last=(ex/Vk).stack().rename("last")       # day d itself: open d to open d+1 (contains the last hour; known at the entry)
p5=(ex.rolling(5).sum()/(Vk*5**.5)).stack().rename("p5")
def score(q,blk=28):
    a=q.c.rank()/len(q)-.5;b=q.y.rank()/len(q)-.5;k=(q.day-pd.Timestamp("2019-10-01")).dt.days//blk;g=pd.DataFrame(dict(s=(a*b).values,k=k.values)).groupby("k").s.agg(["sum","size"]);mu=g["sum"].sum()/g["size"].sum();sc=1/(a.std()*b.std());se=((g["sum"]-mu*g["size"])**2).sum()**.5/g["size"].sum()*sc;v=mu*sc;return dict(link=float(v),se=float(se),p=float(st.norm.sf(v/se)),n=len(q),right=float((np.sign(q.c-0)==np.sign(q.y)).mean()))
def cell(q,c):       # headline level clue -> coin day
    g=pd.DataFrame(dict(day=q.day.values,m=q.m.values,c=np.asarray(c,float))).dropna();return g.groupby(["day","m"]).c.mean().reset_index()
def link(g,h): z=g.merge(ys[h].reset_index().set_axis(["day","m","y"],axis=1),on=["day","m"]).dropna();return score(z)|{"y20_24":[score(z[(z.day<"2023-07-01")])["link"],score(z[z.day>="2023-07-01"])["link"]]}
def book(g,h,cost):
    P=g.pivot(index="day",columns="m",values="c").reindex(index=O.index,columns=O.columns);w=P.sub(P.mean(axis=1),axis=0).where(P.count(axis=1)>=3) if g.c.nunique()>2 else P
    w=(w/w.abs().stack().std()).clip(-2,2);w=(w*.01/V.shift(1).shift(-1)).clip(-.5,.5).fillna(0.);w=sum(w.shift(j) for j in range(1,h+1))/h**.5;w=w.where(ok,0.).fillna(0.);w=w.div(w.abs().sum(axis=1).clip(lower=1),axis=0)
    hb=-w.sum(axis=1);gr=(w*(R.fillna(0)-F)).sum(axis=1)+hb*(Rb.fillna(0)-Fb);t=w.diff().abs().sum(axis=1)+hb.diff().abs();s=slice(g.day.min()+day1,END+h*day1);return gr[s],(gr-t*cost)[s],(gr-2*t*cost)[s],float(t[s].mean())
def money(g,h,cost=.0005):
    a,n,n2,t=book(g,h,cost);f=lambda s:res.sr(s);o=dict(gross=f(a)["sr"],net=f(n)["sr"],se=f(n)["se"],x2=f(n2)["sr"],turn=t);j=res.judge(a,n,n2);o|={k:j.get(k) for k in("eq_pp","se","lo","hi","x2cost_pp","gross_pp","link_with_mint")}|{"se_sr":o["se"]};o["account"]=j["account"];return o
OUT={}
def run(nm,g,h,mon=True,slow=False):
    L=link(g,h);o=dict(link=L,days=h)
    if mon:
        o["book"]=money(g,h);b=o["book"]
        if slow: o["slow"]=money(g,20)
    OUT[nm]=o;b=o.get("book");print(f"{nm:44s} link {L['link']:+.4f} ({L['se']:.4f}) p {L['p']:.3f} n {L['n']} right {100*L['right']:.1f} halves {np.round(L['y20_24'],3).tolist()}"+("" if not b else f" | SR gross {b['gross']:+.2f} net {b['net']:+.2f} ({b['se_sr']:.2f}) x2 {b['x2']:+.2f} pts {b['eq_pp']:+.2f} ({b['se']:.2f}) x2 {b['x2cost_pp']:+.2f}")+(f" | slow net {o['slow']['net']:+.2f} pts {o['slow']['eq_pp']:+.2f}" if slow else ""),flush=True);return g
q=x if W=="AB" else x[x.h==W];q=q.reset_index(drop=True);A_=x[x.h=="A"].reset_index(drop=True)
base=dict(zip(["day","m"],[q.day,q.m]))
run("same day, news tone (not tradable)",cell(q,q.news).assign(day=lambda z:z.day-day1),1,False)
run("READER-R2",cell(q,q.news),1);run("NEWS-RULES",cell(q[q.w!=0],q.w[q.w!=0]),1);run("words, all headlines",cell(q,q.w),1,False)
def diff(ga,gb,h):
    z=ga.merge(gb,on=["day","m"],suffixes=("a","b")).merge(ys[h].reset_index().set_axis(["day","m","y"],axis=1),on=["day","m"]).dropna();r=lambda v:v.rank()/len(z)-.5;v=(r(z.ca)/r(z.ca).std()-r(z.cb)/r(z.cb).std())*r(z.y)/r(z.y).std();k=(z.day-pd.Timestamp("2019-10-01")).dt.days//28;g=pd.DataFrame(dict(s=v.values,k=k.values)).groupby("k").s.agg(["sum","size"]);mu=v.mean();se=((g["sum"]-mu*g["size"])**2).sum()**.5/len(z);return dict(gain=float(mu),se=float(se),p=float(st.norm.sf(mu/se)),n=len(z))
OUT["NEWS-AI"]=dict(diff=diff(cell(q,q.news),cell(q,q.w),1));print("NEWS-AI reader minus words",OUT["NEWS-AI"])
run("HEADLINE-BALANCE",cell(q,q.tone),5,slow=True)
cd=cell(q,q.tone).sort_values(["day","m"]);mu=cd.c.expanding(300).mean().shift(1);sg=cd.c.expanding(300).std().shift(1);z=(cd.c-mu)/sg;e=cd[z.abs()>=1].assign(c=np.sign(z[z.abs()>=1]));run("S6-H7",e,5,slow=True)
# repeats and fresh stories
hv=HashingVectorizer(n_features=2**18,alternate_sign=False,stop_words="english",norm="l2",binary=True)
def repeats(q):
    H=hv.transform(q.title.map(norm));rep=np.zeros(len(q),bool);fresh=np.ones(len(q),bool);t=q.t.values.astype("datetime64[s]").astype("int64")/86400
    for s,i in q.groupby("s").indices.items():
        for a in range(0,len(i),1000):
            j=i[a:a+1000];lo=np.searchsorted(t[i],t[j[0]]-7.01);k=i[lo:a+1000];S=(H[j]@H[k].T).toarray()>.4;gp=t[j][:,None]-t[k][None,:];rep[j]=(S&(gp>=1)&(gp<=7)).any(1);fresh[j]=~(S&(gp>0)&(gp<=3)).any(1)
    return rep,fresh
rep,fresh=repeats(q);print("repeats",rep.mean(),"fresh",fresh.mean());P5=p5.reset_index().set_axis(["day","m","p5"],axis=1);LS=last.reset_index().set_axis(["day","m","last"],axis=1)
rv=lambda g:g.merge(P5,on=["day","m"]).dropna().assign(c=lambda z:-z.p5)[["day","m","c"]]
gr=cell(q[rep],np.ones(rep.sum()));run("STALE-NEWS",rv(gr),5,slow=True);no=cell(q,rep.astype(float));no=no[no.c==0];run("  new stories only, same bet",rv(no),5,False);nd=ok.stack();nd=pd.DataFrame(dict(day=nd[nd].index.get_level_values(0),m=nd[nd].index.get_level_values(1)));hs={v:half[c] for c,v in m.items()};nd=nd[nd.m.map(hs).isin(list(W))&(nd.day>="2020-02-01")&(nd.day<END)];nd=nd.merge(cell(q,q.w)[["day","m"]].assign(k=1),how="left",on=["day","m"]);nd=nd[nd.k.isna()].drop(columns="k").assign(c=1.);run("  coin days without headlines, same bet",rv(nd),5,False)
# words learned on first-half coins, earlier years
tf=TfidfTransformer(sublinear_tf=True);h2=HashingVectorizer(n_features=2**16,alternate_sign=False,ngram_range=(1,2),stop_words="english",norm=None);XA=tf.fit_transform(h2.transform(A_.title.map(norm)));XQ=tf.transform(h2.transform(q.title.map(norm)));Y5=ys[5].reset_index().set_axis(["day","m","y"],axis=1);ya=A_.merge(Y5,how="left",on=["day","m"]).y.values;wm=np.full(len(q),np.nan)
for Y in range(2021,2026):
    tr=np.flatnonzero((A_.day<pd.Timestamp(Y,1,1)-7*day1).values&np.isfinite(ya));te=(q.day.dt.year==Y).values
    if te.any() and len(tr)>500: wt_=1/A_.iloc[tr].groupby(["day","m"]).s.transform("size").values;wm[te]=Ridge(alpha=10.).fit(XA[tr],ya[tr],sample_weight=wt_).predict(XQ[te])
run("WORD-MODEL",cell(q,wm),5,slow=True)
# outlet trust
Y1=ys[1].reset_index().set_axis(["day","m","y"],axis=1);y1=A_.merge(Y1,how="left",on=["day","m"]).y.values;s1=(A_.news.values-A_.news.mean())/A_.news.std();tw=np.full(len(q),np.nan)
for Y in range(2021,2026):
    tr=(A_.day<pd.Timestamp(Y,1,1)-3*day1).values&np.isfinite(y1);te=(q.day.dt.year==Y).values;g_=pd.DataFrame(dict(p=A_.source.values[tr],g=(s1*y1)[tr])).groupby("p").g.agg(["mean","size"]);a=float((s1*y1)[tr].mean());w=(g_["mean"]*g_["size"]+a*300)/(g_["size"]+300);tw[te]=q.source[te].map(w).fillna(a).values
sq=(q.news-A_.news.mean())/A_.news.std();k=np.isfinite(tw);ga,gb=cell(q[k],(sq*tw)[k]),cell(q[k],sq[k]);run("C5-NEWS",ga,1);OUT["C5-NEWS"]["diff"]=diff(ga,gb,1);print("   learned minus equal trust",OUT["C5-NEWS"]["diff"])
cn=cell(q,q.news).merge(LS,on=["day","m"]).dropna();md=cn.c.expanding(300).median().shift(1);cn["sg"]=np.sign(cn.c-md);cn=cn[cn.sg.notna()];ag=cn[(cn.sg*np.sign(cn["last"])<0)];run("FOLLOW-R4",ag.assign(c=ag.sg)[["day","m","c"]],1);wi=cn[(cn.sg*np.sign(cn["last"])>0)];run("  calls with the last day's move",wi.assign(c=wi.sg)[["day","m","c"]],1,False);nl=nd.merge(LS,on=["day","m"]).dropna();run("  no headlines: against the last day's move",nl.assign(c=-np.sign(nl["last"]))[["day","m","c"]],1,False)
fr=q[fresh];g=cell(fr,fr.news);md=g.c.expanding(300).median().shift(1);dv=(g.c-md).abs();th=dv.expanding(300).quantile(2/3).shift(1);kk=(dv>=th);run("GATES",g[kk].assign(c=np.sign(g.c-md)[kk]),1)
# size of the next move
b=q.assign(one=1).groupby(["day","m"]).agg(c=("big","max"),n=("one","sum")).reset_index();raw=(ex.shift(-1)/Vk.shift(-1)).stack().rename("y").reset_index().set_axis(["day","m","y"],axis=1);VV=np.log(Vk.shift(-1)).stack().rename("v").reset_index().set_axis(["day","m","v"],axis=1);b=b.merge(raw,on=["day","m"]).merge(VV,on=["day","m"]).merge(LS,on=["day","m"]).dropna();b["imp"]=(b.c>=b.c.rolling(2000,min_periods=300).quantile(.9).shift(1)).astype(float);b=b.iloc[300:]
yy=np.log(b.y.abs().clip(.02,8));Xm=np.c_[np.ones(len(b)),b.v,np.log(b["last"].abs().clip(.02,8)),b["last"].abs().clip(0,8),np.log(b.n),b.imp];be=np.linalg.lstsq(Xm,yy,rcond=None)[0];u=yy.values-Xm@be;XI=np.linalg.inv(Xm.T@Xm);kb=(b.day-pd.Timestamp("2019-10-01")).dt.days//28;sc=pd.DataFrame(Xm*u[:,None]).groupby(kb.values).sum().values;se=np.sqrt(np.diag(XI@sc.T@sc@XI));OUT["MAG-NEWS"]=dict(effect=float(be[-1]),se=float(se[-1]),p=float(st.norm.sf(be[-1]/se[-1])),n=len(b),n_imp=int(b.imp.sum()),count_effect=[float(be[-2]),float(se[-2])],raw=[float(b.y.abs()[b.imp==1].mean()),float(b.y.abs()[b.imp==0].mean())]);print("MAG-NEWS",OUT["MAG-NEWS"])
b.to_parquet(D+f"mag_{W}.parquet")
pickle.dump(OUT,open(D+f"out_{W}.pkl","wb"))
