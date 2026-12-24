import sys;sys.path[:0]=["/tmp/work/news","/home/user/mint/research/resolve153","/tmp/work/f109_news"];from trades import *;import tone as T
r=pd.read_parquet(f"{RAW}/f109_news/ev_true.parquet").sort_values("i").reset_index(drop=True);r=r[np.isfinite(r.d1)].reset_index(drop=True);a=T.pred(T.fit(np.arange(len(T.q))),T.V.transform(r.title.map(T.norm).values));r["tn"],r["nw"]=a[0],a[1];y=(r.d1/r.sigma).clip(-6,6)
R=r.ai.notna();print("agreement of the word reader with my reading on read events (it was taught on them)",round(r.nw[R].corr(r.ai[R],method="spearman"),3))
for c in("nw","tn"):
    s=r[c]-r[c].expanding(200).median().shift(1);k=s.notna()&~R
    for nm,m in(("unread, all",k),("unread, against last day",k&(np.sign(s)!=np.sign(r.trend))),("unread, with last day",k&(np.sign(s)==np.sign(r.trend))),("unread, clear third",k&(s.abs()>s[k].abs().quantile(.667)))):
        v=np.sign(s[m]) if "last" in nm else s[m];L=b.link(v.values,y[m].values,L=20);g=np.sign(s[m])*r.d1[m];print(c,nm,L["n"],round(L["link"],3),round(L["se"],3),"gross %",round(g.mean(),3))
m=~R;L=b.link(-np.sign(r.trend[m]).values,y[m].values,L=20);print("plain reversal, unread",round(L["link"],3),round(L["se"],3))
