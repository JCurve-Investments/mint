"""Trades and held days with clues known at each close, and what followed. Prints counts only, no outcome."""
import sys, os; sys.path.insert(0, "/home/user/wt/e8/research/three"); import winners as w, numpy as np, pandas as pd
OUT = "/tmp/e8/raw/predict"; os.makedirs(OUT, exist_ok=True); RAW = "/tmp/e8/raw"; H, WAIT = 10, 3
FAM = {**{s: "money" for s in "ZBF ZNF 6AF 6BF 6EF 6JF".split()}, **{s: "goods" for s in "CLF HGF HOF KCF LEF NGF SBF SIF ZCF ZSF ZWF CTF".split()}}  # the rest: see fam()
def fam(m, k, etf):
    s = m.split(".")[0]
    if s in ("btc", "gold"): return s                                          # never in a training set of the shared models
    if k == "coin": return "coin"
    if s in FAM: return FAM[s]
    if s in ("GLD", "SLV", "USO", "DBC", "DBA", "UNG", "CPER", "PPLT", "GDX", "DBB"): return "goods"
    if s in ("TLT", "IEF", "SHY", "LQD", "HYG", "AGG", "TIP", "EMB", "BND", "UUP", "FXE", "FXY", "FXB", "FXA", "FXC"): return "money"
    return "shares"
def cost(m, f, etf): return .0015 if f == "coin" else .001 if f == "btc" else .0005 if f == "gold" else .0005 if m in etf else .0004
if __name__ == "__main__":
    M = w.markets(); T = pd.read_parquet(f"{RAW}/t3/pool.parquet"); G = pd.read_parquet(f"{RAW}/t3/group.parquet"); etf = set(pd.read_csv(f"{RAW}/etf22.csv", index_col=0, nrows=1).columns); bill = pd.read_csv(f"{RAW}/t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; bill = (pd.to_numeric(bill, errors="coerce").ffill() / 36500).reindex(pd.date_range("1980-01-01", "2025-06-30")).ffill().bfill().cumsum()
    b = w.px6(); q0 = b[b.index.hour == 0]; q0.index = q0.index - w.D; v0 = w.kl("spot"); qv = v0.v * v0.c; qv = qv.groupby((qv.index - pd.Timedelta(hours=1)).normalize()).sum(); g0 = w.cal(w.yh("GLD").adj); own = w.own()
    M += [("btc", "coin", q0, qv.reindex(q0.index), q0, None), ("gold", "other", g0, None, w.cal(w.yh("GSPC").close), None)]; T = pd.concat([T] + [own[k] for k in own], ignore_index=True)
    gt = {m: g for m, g in T.groupby("m")}; TR, HD, PX = [], [], {}
    for m, kind, c, v, b, _ in M:
        if m not in gt: continue
        f = fam(m, kind, etf); k_ = cost(m, f, etf); X, s = w.feats(c, v, b); X["group"] = G[kind].reindex(c.index); l = np.log(c.values); s = s.values; ix = c.index; n = len(l); PX[m] = c; Xv = X[w.CL[:9] + ["bench90", "group"]].values; B = bill.reindex(ix).values
        for r in gt[m].itertuples(index=False):
            i, j = ix.get_loc(r.t0), ix.get_loc(r.t1); u = s[i] * 30 ** .5; a = i + 1; path = l[a:j + 1] - l[a]; ww = a + WAIT; e = min(a + H, n - 1)
            TR.append({**r._asdict(), "fam": f, "cost": k_, "u": u, "net": (r.res - 2 * k_) / u, "cash": (r.res - 2 * k_ - (B[j] - B[a])) / u, "dir10": (l[e] - l[a]) / (s[i] * H ** .5) if a + H < n else np.nan, "mfe": path.max() / u, "mae": path.min() / u, "wait": (((l[j] - l[a] - 2 * k_) - (l[j] - l[ww] - 2 * k_)) if ww < j else (l[j] - l[a] - 2 * k_)) / u})
            q = np.arange(a, j - 1)                                            # decide at close q (trend still on), act at q+1
            if kind == "other": q = q[ix.dayofweek[q] < 5]
            if len(q):
                z = np.minimum(q + 1 + H, j); pk = np.maximum.accumulate(l[a:j + 1])
                HD.append(pd.DataFrame(dict(m=m, kind=kind, fam=f, t=ix[q], tr=len(TR) - 1, age=np.log1p(q - i), openp=np.clip((l[q] - l[i]) / u, -5, 9), giveback=(pk[q - a] - l[q]) / u, last_result=r.last_result, y=np.clip((l[z] - l[q + 1] - (B[z] - B[q + 1])) / (s[q] * H ** .5), -8, 8), size=np.log(np.abs(l[np.minimum(q + 1 + H, n - 1)] - l[q + 1]) / (s[q] * H ** .5) + .1), **{n_: Xv[q, p] for p, n_ in enumerate(w.CL[:9] + ["bench90", "group"])})))
    TR = pd.DataFrame(TR); HD = pd.concat(HD, ignore_index=True); TR.to_parquet(f"{OUT}/trades.parquet"); HD.to_parquet(f"{OUT}/held.parquet"); pd.DataFrame(PX).to_parquet(f"{OUT}/px.parquet")
    print(TR.groupby("fam").m.agg(["nunique", "size"])); print(HD.groupby("fam").size()); print({f: sorted(g.m.unique()) for f, g in TR[TR.kind == "other"].groupby("fam")}); print([m for m in PX if "BTC" in m]); print(TR.isna().sum()[lambda x: x > 0], HD.isna().sum()[lambda x: x > 0]); print("held days", len(HD), "median trade days", (TR.t1 - TR.t0).dt.days.median())
