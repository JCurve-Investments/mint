"""GRAND-1 G1: a reserve that holds the coin outside any crypto exchange and sells the nearest CME month against it. Rule: PREREG.md, amendment 3."""
import sys, json; sys.path.insert(0, "/home/user/w/r/research/grand/frontier"); sys.path.insert(0, "/home/user/w/r/research/p226")
import numpy as np, pandas as pd, income as I, bench as b
END = pd.Timestamp("2025-07-01"); RAW = "/tmp/e8/raw/"
def fut(k):
    if k == "BTC": d = pd.read_csv(RAW + "b1/BTCF.csv", parse_dates=["date"]).set_index("date").close
    else:
        j = json.load(open(RAW + "grand_reg/ethf.json"))["chart"]["result"][0]; d = pd.Series(j["indicators"]["quote"][0]["close"], pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize())
    d = d[d.index < END].dropna(); assert d.index.max() < END; return d[~d.index.duplicated()]
def spot(k, usd=False):
    if usd: q = pd.read_csv(RAW + f"grand_reg/cb_{k}-USD.csv"); s = pd.Series(q.c.values.astype(float), pd.to_datetime(q.t, unit="s")); s = s[s.index < END]     # Coinbase, in real dollars
    elif k == "BTC": s = pd.read_parquet("/home/user/w/data/p226c2/news/btc1h.parquet").c; s = s[s.index < END]
    else: q = pd.read_parquet(RAW + "grand_news/spot1h.parquet"); q = q[q.s == "ETH"]; s = pd.Series(q.c.values, pd.to_datetime(q.h * 3600, unit="s")).sort_index(); s = s[s.index < END]
    s.index = s.index + pd.Timedelta(hours=1); return s                                     # label = the moment the hourly price is known
def expiry(d):                                                                              # last Friday of the month; from the next session on the series is the next contract
    e = []
    for x in d:
        def lf(y): m = y + pd.offsets.MonthEnd(0); return m - pd.Timedelta(days=(m.weekday() - 4) % 7)
        z = lf(x); e.append(z if x <= z else lf(x + pd.offsets.MonthBegin(1)))
    return pd.DatetimeIndex(e)
def build(k, usd=False):
    f, s = fut(k), spot(k, usd); f = f[f.index >= max(s.index[0].normalize() + pd.Timedelta(days=1), f.index[0])]; ny = {}
    for h in range(12, 20): t = (f.index + pd.Timedelta(hours=h)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); ny[h] = pd.Series(s.reindex(t).values, f.index)
    x = expiry(f.index); same = np.r_[False, x[1:] == x[:-1]]; dev = {h: float(((f / v - 1).diff().abs()[same]).median() * 1e4) for h, v in ny.items()}; h = min(dev, key=dev.get); return f, ny[h], x, h, dev
def run(k, T, enter=.10, always=False, cost=.0015, roll=.0005, coin=.70, fee=.0025, D=None):
    f, s, x, h, dev = D or build(k); ba = (f / s - 1); dte = (x - f.index).days.values; ann = pd.Series(np.where(dte >= 5, ba * 365 / np.maximum(dte, 1), np.nan), f.index); sigd = ann.dropna().rolling(5).median().reindex(f.index).ffill()
    tb = T.reindex(f.index).ffill(); n = len(f); on = 0; r = np.zeros(n); held = np.zeros(n); B = ba.values.copy(); same = np.r_[False, x[1:] == x[:-1]]; last = np.r_[x[1:] != x[:-1], False]; days = np.r_[1, np.diff(f.index.values) / np.timedelta64(1, "D")]; sv = sigd.values; tv = tb.values
    for i in range(1, n):
        g = 0.
        if on:
            if np.isnan(B[i]) or np.isnan(B[i - 1]): B[i] = B[i - 1] if np.isnan(B[i]) else B[i]
            g = B[i - 1] - roll if last[i] and same[i] else B[i - 1] - B[i] if same[i] else 0.  # inside a contract the pair earns the shrinking basis; on the expiry day the rest of it (amendment 4: that day's printed close is no price); the next month is sold at the following close
            g -= fee * days[i] / 365
        r[i] = coin * g + (1 - coin * on) * tv[i] * days[i]; held[i] = on
        a = sv[i - 1]; new = 1 if always else (0 if np.isnan(a) else int(a > tv[i] * 365) if on else int(a > max(enter, tv[i] * 365)))
        if new != on: r[i] -= coin * cost; on = new
    d = pd.date_range(f.index[0], f.index[-1]); r = pd.Series(r, f.index).reindex(d).fillna(0.); t = (tb * days).reindex(d).fillna(0.); return r, t, pd.Series(held, f.index), ann
def out(r, t, a=None):
    r, t = r[a:], t[a:]; e = (1 + r).cumprod(); y = len(r) / 365; x = r - t; g = b.raw_gain(np.zeros(len(x)), x.values); return dict(ret=100 * (e.iloc[-1] ** (1 / y) - 1), tbill=100 * ((1 + t).prod() ** (1 / y) - 1), extra=36500 * float(x.mean()), se=g["se"], p=float(b.st.norm.sf(g["gain"] / g["se"])) if g["se"] > 0 else 1., fall=100 * float((1 - e / e.cummax()).max()))
if __name__ == "__main__":
    T = I.load()[4]; t0 = pd.read_csv(RAW + "t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; T = pd.to_numeric(t0, errors="coerce").ffill() / 36500; T = T.reindex(pd.date_range(T.index[0], END)).ffill(); O = {}; rnd = lambda o: json.loads(json.dumps(o, default=float), parse_float=lambda v: round(float(v), 3))
    for k in ("BTC", "ETH"):
        D = build(k); O[k] = dict(clock=dict(hour_new_york=D[3], median_bp_change=D[4]), days=len(D[0]), missing=int(D[1].isna().sum()))
        _, _, _, ann = run(k, T, D=D); O[k]["basis_by_year"] = {int(y): round(100 * float(g.median()), 1) for y, g in ann.dropna().groupby(ann.dropna().index.year)}
        for n, a in dict(main={}, usd_spot=dict(D=build(k, True)), enter5=dict(enter=.05), enter15=dict(enter=.15), always=dict(always=True), cost2=dict(cost=.003, roll=.001), margin50=dict(coin=.5)).items():
            r, t, held, _ = run(k, T, **({"D": D} | a)); O[k][n] = {w: out(r, t, w if w != "all" else None) for w in ("all", "2020", "2022")} | dict(held=float(held.mean()), held_since2022=float(held["2022":].mean()), years={int(y): round(100 * float((1 + g).prod() - 1), 1) for y, g in r.groupby(r.index.year)})
            if n in ("main", "usd_spot"): pd.DataFrame(dict(r=r, t=t)).to_csv(f"/home/user/w/run/g1/{k}_{n}.csv")
        print(k, json.dumps(rnd(O[k])))
    json.dump(rnd(O), open("/home/user/w/r/research/grand/frontier/regulated.json", "w"), indent=1)
