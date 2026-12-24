"""One table: every design with saved daily returns, against best MINT on the same days, at equal risk."""
import glob, json, os, sys
import pandas as pd
sys.path.insert(0, "/home/user/mint/research/p226"); import bench as b
O = {}
for f in sorted(glob.glob(f"{b.RAW}/fund1_*/*.parquet")):
    d = pd.read_parquet(f)
    if "r" not in d or not isinstance(d.index, pd.DatetimeIndex): continue
    s = d.r.dropna(); assert s.index.max() < b.END, f; s = s[~s.index.duplicated()]
    M = b.mint()["best"]; ix = M.index.intersection(s.index)
    if len(ix) < 500: continue
    n = f.split("fund1_")[1][:-8]; kind = "account" if s[ix].corr(M[ix]) > .5 else "stream"
    x = b.evaluate(s if kind == "account" else b.add_stream(s)[0])
    O[n] = dict(kind=kind, **{k: x[k] for k in ("window", "eq_pp", "se", "lo", "hi", "p", "sharpe_mint", "sharpe_new", "worst_fall_mint", "worst_fall_new", "kept_best_months", "by_market")}, corr=float(s[ix].corr(M[ix])))
json.dump(b.clean(O), open(os.path.join(os.path.dirname(__file__), "compare.json"), "w"), indent=1)
for k, v in sorted(O.items(), key=lambda t: -t[1]["eq_pp"]): print(f"{k:34s}{v['kind']:8s}{v['window'][0]} {v['eq_pp']:6.2f} ({v['se']:.2f}) SR {v['sharpe_mint']:.2f}>{v['sharpe_new']:.2f} fall {v['worst_fall_mint']:.1f}>{v['worst_fall_new']:.1f}")
