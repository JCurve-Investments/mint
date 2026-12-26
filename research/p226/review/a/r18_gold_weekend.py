"""Gold clues known on a Friday or Saturday: bench.py shifts by 3 calendar days, so they already change the profit of Monday's session (booked Tuesday), although the order can only fill at Monday's close."""
import warnings; warnings.filterwarnings("ignore")
import sys; sys.path.insert(0,"/home/user/mint/research/p226"); sys.dont_write_bytecode=True
import bench as b                       # only to show what the bench itself does
from own import *
M=mint(); P=px(); z=pd.Series(0.,M.index); fri=M.index[(M.index.dayofweek==4)]; g=P.gold.reindex(M.index)
# foresight of Monday only, known (by assumption) on Friday evening: must earn nothing if timing is right
nxt=pd.Series(np.nan,M.index); nx=g.where(g!=0).shift(-1).bfill(); mon=M.index.dayofweek==0
sig=pd.Series(1.,M.index); k=M.index[(M.index.dayofweek==0)&(g!=0)]; 
for d in k:
    f=d-3*D
    if f in sig.index: sig[f:f+2*D]=1.5 if g[d]>0 else 0.
for nm,s in (("knows Monday's session on Friday evening",sig),):
    n,_=b.multiply(mg=s.shift(3)); show("   bench: "+nm,M.best,n)
    m=s.shift(3); tue=M.index.dayofweek==1; m2=m.copy(); m2[tue]=s.shift(5)[tue]; n,_=b.multiply(mg=m2); show("   right lag: "+nm,M.best,n)
# saved gold-only overlays: recover the multiplier day by day and give Tuesday's profit the value of the Saturday before (one day too late rather than one session too early)
V={r["code"]:r for r in json.load(open(f"{P226}/out/verdicts.json"))["rows"]}; out=[]
for c,r in V.items():
    f=f"{RAW}/p226/{c}.parquet"
    if not os.path.exists(f) or r["inside"] or not r["traded"]: continue
    s=pd.read_parquet(f).r.dropna(); w=r["real"]["window"]; s=s[w[0]:w[1]]; Q=M.reindex(s.index); d=s-Q.best; act=d.abs()>1e-7
    gz=Q.gold.abs()>1e-4; 
    if act.sum()<30 or d[Q.gold.abs()<1e-9].abs().max()>4e-4 or r["real"].get("over_twin") is None: continue     # gold only: apart from trading cost nothing happens on days without gold profit
    q=(1+d/(.5*Q.gold)).where(gz).clip(0,3).ffill().fillna(1); q2=q.copy(); t=np.flatnonzero(Q.index.dayofweek==1); t=t[t>3]; q2.iloc[t]=q.iloc[t-3].values; x0=Q.best+.5*Q.gold*(q-1); x1=Q.best+.5*Q.gold*(q2-1); out.append((c,r["team"],r["zone"][0],round(r["gain"],2),round(eq(Q.best,x0),2),round(eq(Q.best,x1),2)))
T=pd.DataFrame(out,columns="code team zone shown rebuilt_no_cost monday_fixed".split()); T["change"]=T.monday_fixed-T.rebuilt_no_cost; print(T.to_string())
