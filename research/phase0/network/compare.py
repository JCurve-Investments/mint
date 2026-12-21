import gzip, csv, datetime as dt, json
import sys
A = sys.argv[1] if len(sys.argv) > 1 else "research/timemachine/data/store"; B = sys.argv[2] if len(sys.argv) > 2 else "/tmp/scratch/p0check"
def rd(p):
    with gzip.open(p,"rt") as f: return {r["t"][:10]: r for r in csv.DictReader(f)}
out={}
for n in ("y_gold_fut","y_dxy","y_gold_fut_lh","y_dxy_lh"):
    s, f = rd(f"{A}/{n}.csv.gz"), rd(f"{B}/{n}.csv.gz")
    wk = lambda d: [k for k in d if dt.date.fromisoformat(k).weekday()>=5]
    end = min(max(s), max(f)); start = max(min(s), min(f))
    ss = {k for k in s if start<=k<=end}; ff = {k for k in f if start<=k<=end}
    common = ss & ff
    diffs = [(k, float(s[k]["close"]), float(f[k]["close"])) for k in sorted(common) if abs(float(s[k]["close"])-float(f[k]["close"]))>1e-6*max(1,abs(float(f[k]["close"])))]
    av = sum(1 for k in common if s[k]["available_at"]!=f[k]["available_at"])
    out[n] = dict(store_rows=len(s), fresh_rows=len(f), store_range=[min(s),max(s)], fresh_range=[min(f),max(f)],
        weekend_store=len(wk(s)), weekend_fresh=len(wk(f)), overlap=[start,end], only_store=sorted(ss-ff)[:10], n_only_store=len(ss-ff),
        only_fresh=sorted(ff-ss)[:10], n_only_fresh=len(ff-ss), common=len(common), close_diffs=len(diffs), diff_examples=diffs[:8],
        max_rel_diff=max([abs(a-b)/b for _,a,b in diffs], default=0), avail_diffs=av)
print(json.dumps(out, indent=1))
