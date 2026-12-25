from model import *
import glob
D = f"{RAW}/refine_decide"
def used():
    o = set()
    for root, _, F in os.walk(RAW):
        if "refine" in root: continue
        for f in F:
            b = f.rsplit(".", 1)[0]
            for q in (b, b[2:] if b[:2] in ("y_", "f_") else b): o.add(q.upper().replace("^", "").replace("=", "").replace("-", ""))
    y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["m"]).m.unique(); return o | {str(m).upper().replace("^", "").replace("=", "").replace("-", "") for m in y} | set(pd.read_csv(f"{RAW}/mind/etf22.csv", index_col=0, nrows=1).columns)
def load():
    """name -> (Series of returns above cash, group, sub)"""
    U = used(); tb = pd.read_csv("/tmp/ext/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; tb = pd.to_numeric(tb, errors="coerce").dropna(); tb = tb[tb.index < END] / 100; assert tb.max() > .01; O = {}; drop = []
    for f in sorted(glob.glob(f"{D}/y/*.json")):
        n = os.path.basename(f)[:-5]; key = n.replace("I_", "").replace("-", "").upper()
        if key in U | {"SGOL"}: drop.append(n); continue
        z = json.load(open(f))["chart"]["result"]
        if not z or not z[0].get("timestamp"): continue
        z = z[0]; off = z["meta"].get("gmtoffset", 0); ix = pd.to_datetime(np.array(z["timestamp"]) + off, unit="s").normalize(); q = z["indicators"]; s = pd.Series((q.get("adjclose") or [{}])[0].get("adjclose") or q["quote"][0]["close"], ix, dtype=float); s = s[~s.index.duplicated()].dropna(); s = s[(s > 0) & (s.index < END)]; coin = n.endswith("-USD"); fx = n.endswith("-X")
        if n.startswith("I_") or "." in n: s = s["1985":]
        s = s["2017-01-01":] if coin else s; r = s.pct_change().dropna(); r[(r > 2) if coin else (r.abs() > .4)] = 0.; r = r.clip(lower=-.95)
        if len(r) < (400 if coin else 750) or (r == 0).mean() > .3: drop.append(n + "(short or idle)"); continue
        if not coin and not fx: g = r.index.to_series().diff().dt.days.clip(upper=5).fillna(1); r = r - tb.reindex(r.index, method="ffill").fillna(.03) * g / 365
        O[n] = (r, "coin" if coin else "other", "coin" if coin else "currency" if fx else "index" if n.startswith("I_") or "." in n else "fund or share")
    b = pd.read_parquet(f"{RAW}/dd/btc6.parquet").px; b = b[b.index.hour == 0]; b.index = b.index - pd.Timedelta(days=1)      # 00:00 mark = close of the day before
    e = pd.read_parquet(f"{RAW}/income/coins.parquet", columns=["s", "date", "c"]); e = e[e.s.isin(["ETHUSDT", "BNBUSDT"])].pivot(index="date", columns="s", values="c")
    for f in sorted(glob.glob(f"{D}/b/*.csv")):
        n = os.path.basename(f)[:-4]; R = [l.split(",") for l in open(f).read().split("\n") if l]
        if len(R) < 400: drop.append(n + "(short)"); continue
        t = np.array([float(x[1]) for x in R]); t = np.where(t > 1e14, t / 1e6, t / 1e3); s = pd.Series([float(x[5]) for x in R], pd.to_datetime(t, unit="s").normalize()); s = s[~s.index.duplicated()]; s = s[(s > 0) & (s.index < END)]; q = R[0][0]; m = b if q.endswith("BTC") else e["ETHUSDT"] if q.endswith("ETH") else e["BNBUSDT"] if q.endswith("BNB") else pd.Series(1., s.index); s = (s * m.reindex(s.index)).dropna(); r = s.pct_change().dropna(); r[r > 2] = 0.; r = r.clip(lower=-.95)
        if len(r) < 400 or (r == 0).mean() > .3: drop.append(n + "(short or idle)"); continue
        O["B:" + n] = (r, "coin", "dead or BTC-quoted coin")
    assert all(x[0].index.max() < END for x in O.values()); return O, drop
def half(O, h):
    o = {}
    for g in ("coin", "other"): K = sorted(k for k in O if O[k][1] == g); o.update({k: O[k] for k in K[h::2]})
    return o
if __name__ == "__main__":
    O, d = load(); T = pd.DataFrame([(k, g, s, r.index[0].year, r.index[-1].year, len(r)) for k, (r, g, s) in O.items()], columns="name group sub first last days".split()); print(T.groupby(["group", "sub"]).agg(n=("name", "size"), days=("days", "median"), first=("first", "min"))); print("dropped", len(d), d); print(T.name.tolist()); T.to_csv(f"{OUT}/unused_markets.csv", index=False)
