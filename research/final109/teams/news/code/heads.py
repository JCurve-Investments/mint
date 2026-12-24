import glob,json,pandas as pd
def heads():
    a=pd.read_parquet("/mnt/project-files/news_test/news_cd.parquet")[["t","title","source","page"]];c=pd.read_parquet("/mnt/project-files/news_test/news_cd_part2.parquet")[["t","title","source","page"]];R=[]
    for f in glob.glob("/tmp/e8/raw/news/cd/*.json"): R+=[x+[int(f.split('/')[-1][:-5])] for x in json.load(open(f))]
    x=pd.DataFrame(R,columns=["t","title","source","page"]);h=pd.concat([d.assign(t=pd.to_datetime(d.t,utc=True,format="mixed").dt.tz_localize(None).astype("datetime64[s]")) for d in(a,c,x)])
    h=h[h.t<"2025-07-01"].dropna(subset=["title"]);h["title"]=h.title.astype(str).str.strip();return h[h.title!=""].drop_duplicates(["t","title","source"]).sort_values("t").reset_index(drop=True)
if __name__=="__main__":
    h=heads();print(len(h),h.t.min(),h.t.max(),h.page.nunique());print(h.groupby(h.t.dt.to_period("Q")).size().to_string());print(h.source.value_counts().head(30).to_string())
    print(h.groupby(h.t.dt.hour).size().to_dict()); print("sec=0",(h.t.dt.second==0).groupby(h.t.dt.year).mean())
    print(h.groupby("page").t.agg(["min","max"]).iloc[::150])
    print(sorted(set(range(3010))-set(h.page))[:20])
