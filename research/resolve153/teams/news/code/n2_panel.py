"""N2: panel of company headlines with prices. Entry = first regular opening at least 15 minutes after the stamp (set B carries a date only: the opening after that date)."""
import json, glob, re, numpy as np, pandas as pd; D = "/tmp/e8/raw/r153_news"
def rows(k):
    O = []
    for f in sorted(glob.glob(f"{D}/hf/{k}_*.json")):
        pg = int(f.split("_")[-1][:-5])
        for r in json.load(open(f)): O.append((str(r.get("ticker") or r.get("stock")).upper().strip(), r.get("article_date") or r.get("date"), r.get("article_headline") or r.get("headline"), r.get("label"), r.get("publisher"), pg))
    d = pd.DataFrame(O, columns=["m", "t", "x", "lab", "pub", "pg"]).dropna(subset=["t", "x"]); d["t"] = pd.to_datetime(d.t, utc=True); return d.drop_duplicates(["m", "t", "x"])
def main():
    P = pd.read_parquet(f"{D}/px.parquet"); P = P[P.date < "2021-03-01"].drop_duplicates(["m", "date"]); P["ao"] = P.o * P.adj / P.c; C, O_ = P.pivot(index="date", columns="m", values="adj"), P.pivot(index="date", columns="m", values="ao"); raw = P.pivot(index="date", columns="m", values="c"); C = C[C.SPY.notna()]; O_ = O_.reindex(C.index); raw = raw.reindex(C.index); O_ = O_.where(O_ > 0); C = C.where(C > 0)
    r = C.pct_change(fill_method=None); ok = (raw.shift(1) >= 1); w = lambda x: x.where(ok).clip(-.5, .5); mk = lambda x: w(x).mean(axis=1); ex = lambda x: w(x).sub(mk(x), axis=0); v = (ex(r) ** 2).ewm(halflife=20, min_periods=20).mean() ** .5
    Y = dict(y1=ex(O_.shift(-1) / O_ - 1), y5=ex(O_.shift(-5) / O_ - 1), gap=ex(O_ / C.shift(1) - 1), last=ex(r).shift(1), p5=ex(C.shift(1) / C.shift(6) - 1), p20=ex(C.shift(1) / C.shift(21) - 1), v=v.shift(1), pre2=ex(O_ / C.shift(2) - 1)); ix = C.index; op = pd.DatetimeIndex([pd.Timestamp(d.year, d.month, d.day, 9, 30, tz="America/New_York") for d in ix]).tz_convert("UTC"); cl = pd.DatetimeIndex([pd.Timestamp(d.year, d.month, d.day, 16, 0, tz="America/New_York") for d in ix]).tz_convert("UTC"); U = lambda q: q.as_unit("s").asi8
    for k in "AB":
        d = rows(k); d = d[d.m.isin(C.columns) & (d.m != "SPY")]; t = pd.DatetimeIndex(d.t).as_unit("s").asi8; t = t + (86400 if k == "B" else 0); e = np.searchsorted(U(op), t + 900); d = d[e < len(ix) - 6].copy(); t = t[e < len(ix) - 6]; e = e[e < len(ix) - 6]; lc = np.searchsorted(U(cl), t, "right") - 1; d["e"], d["E"], d["during"] = e, ix[e], (lc < e - 1) if k == "A" else True; cj = C.columns.get_indexer(d.m)
        for n, q in Y.items(): d[n] = q.values[e, cj]
        d["pre"] = np.where(d.during, d.pre2, d.gap); d = d.dropna(subset=["y1", "v", "pre"]); d = d[d.v > .003]
        if k == "A": d["lb"] = d.lab.map({"strongly bearish": -2, "mildly bearish": -1, "neutral": 0, "mildly bullish": 1, "strongly bullish": 2}); d = d.dropna(subset=["lb"])
        d.to_parquet(f"{D}/panel_{k}.parquet"); print(k, len(d), d.m.nunique(), d.E.min(), d.E.max(), d.E.nunique(), d.lab.value_counts().to_dict() if k == "A" else d.pub.nunique())
main()
