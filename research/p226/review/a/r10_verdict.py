import warnings; warnings.filterwarnings("ignore")
from own import *
V=json.load(open(f"{P226}/out/verdicts.json")); R=V["rows"]; M=mint().best; E={}
for f in glob.glob(f"{P226}/teams/*/entries/*.json"): e=json.load(open(f)); E[e["code"]]=e
A=[]
for r in R:
    f=f"{RAW}/p226/{r['code']}.parquet"; w=r["real"].get("window")
    if not os.path.exists(f) or not w: A.append(dict(code=r["code"],zone=r["zone"][0],nofile=True)); continue
    s=pd.read_parquet(f).r; s=s[w[0]:w[1]].dropna(); b=M.reindex(s.index).fillna(0); d=s-b; mult=r["real"].get("over_twin") is not None and "stream_alone" not in r["real"]; q=E[r["code"]]["real"]
    lag=float(d[d!=0].groupby(d[d!=0].index.dayofweek).size().reindex([0,6]).fillna(0).sum()/max(1,(d!=0).sum()))
    A.append(dict(code=r["code"],zone=r["zone"][0],team=r["team"],stored=q["eq_pp"],mine=eq(b,s) if s.std()>0 else 0,risk=d.std()/b.std(),has_twin="over_twin" in q,shown=r["gain"],cap=q.get("capital_share"),series_net_corr=np.corrcoef(d,b)[0,1] if d.std()>0 else 0))
T=pd.DataFrame(A); T["diff"]=T.mine-T.stored; print("stored number reproduced from the saved series within .02:",int((T["diff"].abs()<.02).sum()),"of",int(T.mine.notna().sum())); print(T[T["diff"].abs()>=.02][["code","zone","stored","mine"]].to_string()); print("no file:",T[T.get("nofile")==True].code.tolist())
S=T[(~T.has_twin.astype(bool))&T.risk.notna()]; print("streams/replacements: count",len(S)); print("risk added, streams cut or not:"); print(S[S.risk>.2][["code","zone","risk","stored","shown"]].sort_values("risk").to_string())
tw=T[(T.has_twin==True)&(T.cap.fillna(0)>0)]; print("streams that carry a twin and so escaped the size cut:"); print(tw[tw.risk>.25][["code","zone","team","risk","stored","shown","cap"]].to_string())
T.to_csv("/tmp/work/reva/check.csv")
