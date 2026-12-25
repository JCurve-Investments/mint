from unused import *
import fit
def load():
    y = {str(m).upper() for m in pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["m"]).m.unique()} | {f[:-5].upper() for f in os.listdir(f"{D}/y")}; tb = pd.to_numeric(pd.read_csv("/tmp/ext/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna(); tb = tb[tb.index < END] / 100; O = {}; dr = []
    for f in sorted(glob.glob(f"{D}/z/*.json")):
        n = os.path.basename(f)[:-5]; z = json.load(open(f))["chart"]["result"]
        if n.upper() in y or not z or not z[0].get("timestamp"): dr.append(n); continue
        z = z[0]; s = pd.Series((z["indicators"].get("adjclose") or [{}])[0].get("adjclose") or z["indicators"]["quote"][0]["close"], pd.to_datetime(np.array(z["timestamp"]) + z["meta"].get("gmtoffset", 0), unit="s").normalize(), dtype=float); s = s[~s.index.duplicated()].dropna(); s = s[(s > 0) & (s.index < END)]; r = s.pct_change().dropna(); r[r.abs() > .4] = 0.
        if len(r) < 750 or (r == 0).mean() > .3: dr.append(n); continue
        g = r.index.to_series().diff().dt.days.clip(upper=5).fillna(1); O[n] = (r - tb.reindex(r.index, method="ffill").fillna(.03) * g / 365, "other", "foreign share" if "." in n else "smaller US share")
    c = pd.read_parquet(f"{RAW}/income/coins.parquet", columns=["s", "date", "c"]); c = c[c.date < END]; old = {k[2:] for k in fit.coins()}
    for m, g in c.groupby("s"):
        b = m[:-4]
        if m in old or b in fit.BAD or b.endswith(("UP", "DOWN", "BULL", "BEAR")) and b not in ("JUP", "SYRUP") or len(g) < 500: continue
        r = g.set_index("date").c.pct_change().dropna(); r[r > 2] = 0.
        if (r == 0).mean() > .3: continue
        O["c:" + m] = (r.clip(lower=-.95), "coin", "low-turnover coin")
    assert all(x[0].index.max() < END for x in O.values()); print("dropped", dr); return O
