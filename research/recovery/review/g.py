from my import *
from sklearn.linear_model import LogisticRegression
s=hourly(RAW+"/spot"); l=np.log(s.reindex(pd.date_range(s.index[0],LOCK,freq="h"))); sd=l.diff().rolling(720).std()*24**.5; E=[]; naive=[]
for d in (5,10,20):
    hi=(l>l.shift(1).rolling(24*d).max()).values; last=-10**9; end=-1; h=12*d
    for i in np.flatnonzero(hi):
        if i-last>=h and i>=end and i+h<len(l) and l.index[i]>=pd.Timestamp("2019-06-01"): E.append((l.index[i],d,np.clip((l.iloc[i+h]-l.iloc[i])/(sd.iloc[i]*(d/2)**.5),-5,5))); end=i+h
        last=i
e=pd.DataFrame(E,columns=["t","d","y"]).dropna().sort_values("t").reset_index(drop=True); iv=[(a,a+pd.Timedelta(hours=12*int(b))) for a,b in zip(e.t,e.d)]
print("R1 events rebuilt",len(e),e.d.value_counts().to_dict(),"same hour as another window's event",int(e.t.duplicated(keep=False).sum())); n=0;last=pd.Timestamp(0)
for a,b in sorted(iv,key=lambda x:x[1]):
    if a>=last: n+=1; last=b
print("largest non-overlapping set",n)
yr=e.t.dt.year.values; mo=e.t.dt.strftime("%Y%m").values
def loyo(X,y):
    P=np.zeros(len(y))
    for k in np.unique(yr):
        te=yr==k; tr=((e.t<e.t[te].min()-20*D)|(e.t>e.t[te].max()+20*D)).values; m,sg=X[tr].mean(0),X[tr].std(0); M=LogisticRegression(C=.1,max_iter=500).fit((X[tr]-m)/sg,y[tr]>0); P[te]=M.decision_function((X[te]-m)/sg)-M.decision_function((X[tr]-m)/sg).mean()
    return st.spearmanr(P,y)[0]
g=np.random.default_rng(1); y=e.y.values; z=st.norm.ppf((st.rankdata(y)-.5)/len(y))
for c in (0,.1,.2,.3):
    r=[loyo(np.c_[c*z+(1-c*c)**.5*g.standard_normal(len(z)),g.standard_normal((len(z),13))],y) for _ in range(120)]; print(f"planted clue rho {c}: LOYO prediction rho avg {np.mean(r):.3f}, share above 1.645*.068: {np.mean(np.array(r)>1.645*.068):.2f}")
# false discovery level of 'found while alive' in d8 = 4.25% when nothing planted (U3)
# switch luck: SE of the two-regime gold means in d7
for nm,mu,v,sh,yrs in (("2015-20",-1.06,9.60,.2478,4.75),("2020-25",9.17,10.10,.3089,5.0)): print(nm,"gold while BTC off",mu,"+-",round(v/np.sqrt(sh*yrs),1))
