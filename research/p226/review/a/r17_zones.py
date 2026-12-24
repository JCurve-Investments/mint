"""What each fault does to zones: size cut to 20% everywhere, financing charge on Bitcoin, own bootstrap, half-day of cap."""
import warnings; warnings.filterwarnings("ignore")
from own import *
V=json.load(open(f"{P226}/out/verdicts.json"))["rows"]; M=mint().best; T=tb()
def zone(v,lo,hi,rob,x2,cap,fp,c0):
    if lo>0 and all(z>0 for z in rob): return 2
    if 0<v<=3 and (x2 is None or x2>0): return 3
    if cap: return 4
    if hi<=0 and not (fp is not None and fp<.5): return 7
    return 5
ch=[];ed=[];se=[]
for r in V:
    f=f"{RAW}/p226/{r['code']}.parquet"; w=r["real"].get("window")
    if not os.path.exists(f) or not w or r["inside"] or not r["traded"]: continue
    s=pd.read_parquet(f).r; s=s[w[0]:w[1]].dropna(); b=M.reindex(s.index).fillna(0); d=s-b; ratio=d.std()/b.std(); mult=r["real"].get("over_twin") is not None; z0=int(r["zone"][0])
    k=.2/r["real"]["added_risk"] if "added_risk" in r["real"] else 1.; a=boot(b,b+d*k,B=1000,seed=7); se.append((r["code"],a[1]/max(r["se"],1e-6),z0,r["gain"],a[0],a[2],a[3])); rob=[x for x in r["rob"]]; z=zone(a[0],a[2],a[3],rob,r["x2"],r["capability"],r["forecast_p"],z0)
    if z!=z0 and z0!=6: ed.append((r["code"],z0,z,round(a[0],2),round(a[2],2),round(a[3],2)))
    if not mult and ratio>.2 and "added_risk" not in r["real"]:
        q=.2/ratio; a=boot(b,b+d*q,B=1000,seed=7); dl=a[0]-r["gain"]; rob2=[a[0]+(x-r["gain"])*q for x in rob]; x2=None if r["x2"] is None else a[0]+(r["x2"]-r["gain"])*q; z=zone(a[0],a[2],a[3],rob2,x2,r["capability"],r["forecast_p"],z0); ch.append((r["code"],round(ratio,3),z0,z,round(r["gain"],2),round(a[0],2)))
S=pd.DataFrame(se,columns="code ratio z0 g mine lo hi".split()); print("own bootstrap error / theirs: median %.3f, 5%%-95%% %.2f-%.2f"%(S.ratio.median(),*S.ratio.quantile([.05,.95]))); print("zone moves with my circular bootstrap:",len(ed),"of",len(S)); print(ed)
print("cutting every stream above 20%, not only above 25%:",len(ch),"streams, biggest change",max(abs(c[5]-c[4]) for c in ch),"zone moves:",[c for c in ch if c[2]!=c[3]])
# weight spikes after idle spells: share of days at the money cap 2 can be read only from the difference: kurtosis and biggest day
