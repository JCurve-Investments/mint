"""A reader that knows no outcomes: a word model taught only by readings (mine of 778 coin and 2,665 Bitcoin headlines; machine labels of 28,599 company headlines). No price is used."""
import sys,re,numpy as np,pandas as pd,warnings;warnings.filterwarnings("ignore")
from sklearn.feature_extraction.text import TfidfVectorizer;from sklearn.linear_model import Ridge;from sklearn.model_selection import KFold;import scipy.sparse as sp
from build import N;from labels import labels
D="/tmp/e8/raw/f109_news/";ALL=re.compile("|".join(f"(?:{p})" for p in N.values())+r"|(?i:bitcoin)|\bBTC\b")
def norm(t): t=ALL.sub(" zcoinz ",t);t=re.sub(r"20[12]\d"," ",t);t=re.sub(r"\$?\d[\d.,]*\s?%"," zpctz ",t);t=re.sub(r"\$\d[\d.,]*\s?\w?"," zusdz ",t);return re.sub(r"\d+"," ",t).lower()
q=labels();c=q.title.map(norm).values
B=pd.read_parquet("/tmp/e8/raw/r153_news/ev_titles.parquet");A=pd.read_parquet("/tmp/e8/raw/r153_news/ev_ai.parquet");i=A.ai.notna()&(A.ai!=0);bt=B.title[i].map(norm).values;by=np.sign(A.ai[i].astype(float).values);bb=A.big[i].astype(float).values
S=pd.read_parquet("/tmp/e8/raw/r153_news/panel_A.parquet").drop_duplicates("x");st=S.x.map(norm).values;sy=S.lb.values/2
tone=q.y.map(dict(U=1,u=1,p=1,D=-1,d=-1,q=-1,n=0)).values.astype(float);news=q.y.map(dict(U=1.5,u=1,D=-1.5,d=-1)).fillna(0).values;isn=q.y.isin(list("UuDd")).values.astype(float);big=q.y.isin(["U","D"]).values.astype(float)
V=TfidfVectorizer(ngram_range=(1,2),min_df=2,sublinear_tf=True,token_pattern=r"[a-z]{2,}").fit(np.r_[c,bt,st]);C,BT,ST=(V.transform(x) for x in(c,bt,st))
X=pd.read_parquet(D+"coinheads.parquet")
def fit(ix):
    X1=sp.vstack([C[ix],BT,ST]);w=np.r_[np.full(len(ix),6.),np.full(len(by),1.),np.full(len(sy),.3)]
    t=Ridge(alpha=2.).fit(X1,np.r_[tone[ix],by*.7,sy],sample_weight=w);n=Ridge(alpha=1.).fit(C[ix],isn[ix]);b=Ridge(alpha=1.5).fit(sp.vstack([C[ix],BT]),np.r_[big[ix],bb],sample_weight=np.r_[np.full(len(ix),3.),np.full(len(by),1.)]);return t,n,b
def pred(m,Z): t,n,b=m;a=t.predict(Z);k=np.clip(n.predict(Z),0,1);return a,a*k,b.predict(Z),k
sys.path.insert(0,"/home/user/mint/research/p226/teams/news")
LSF="/home/user/wt/e8/research/confidence/base4.py"
def lists():
    s=open(LSF).read();g=dict(re=re);[exec(m,g) for m in re.findall(r"^(?:GOOD|BAD|TALK|BT) = .*$",s,re.M)];return g
G=lists()
wt=lambda s:s.str.contains(G["GOOD"]).astype(int)-s.str.contains(G["BAD"]).astype(int)
if __name__=="__main__":
    P=np.zeros((len(q),4))
    for a,e in KFold(5,shuffle=True,random_state=1).split(c): P[e]=np.c_[pred(fit(a),C[e])]
    r=lambda a,b:round(float(pd.Series(a).corr(pd.Series(b),method="spearman")),3);w=wt(q.title).values
    print("held-out agreement with my reading: tone",r(P[:,0],tone),"word lists",r(w,tone),"| news tone",r(P[:,1],news),"words",r(w,news),"| news or price talk",r(P[:,3],isn),"| weighty",r(P[:,2],big));k=tone!=0;print("side right when my reading has a side",((P[:,0]>0)==(tone>0))[k].mean(),"base",(tone[k]>0).mean())
    Z=V.transform(X.title.map(norm).values);a=pred(fit(np.arange(len(q))),Z);X["tone"],X["news"],X["big"],X["isn"]=a;X["w"]=wt(X.title).values;X.to_parquet(D+"scored.parquet");print(X[["tone","news","big","isn","w"]].describe().round(3))
