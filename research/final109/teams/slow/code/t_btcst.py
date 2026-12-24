"""Test S: crypto shares and Bitcoin at the New York close."""
from common import *
import zipfile, io
L = []
for f in sorted(glob.glob(f"{RAW}/spot/BTCUSDT-1h-*.zip")):
    z = zipfile.ZipFile(f); a = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None, usecols=[0, 4]); a = a[pd.to_numeric(a[0], errors="coerce").notna()].astype(float); L.append(a)
a = pd.concat(L); t = a[0].where(a[0] < 1e14, a[0] / 1000); h = pd.Series(a[4].values, pd.to_datetime(t.round(-3), unit="ms", utc=True)) ; h = h[~h.index.duplicated()].sort_index(); h.index = h.index + pd.Timedelta(hours=1); h = h[h.index < pd.Timestamp("2025-07-01", tz="UTC")]                 # price at the END of each hour
print("hours", h.index[0], h.index[-1], len(h))
def at(days, hour):  # Bitcoin at New York clock time
    k = pd.DatetimeIndex([pd.Timestamp(d.year, d.month, d.day, hour, tz="America/New_York") for d in days]).tz_convert("UTC"); return pd.Series(h.reindex(k, method="ffill", tolerance=pd.Timedelta(hours=6)).values, days)
OLD = {s: rd(f"{RAW}/b1/{s}.csv").adj for s in ("MARA", "RIOT", "MSTR", "COIN")}; NEW_ = dict(HUT="2018-03-08", HIVE="2018-01-02", CLSK="2020-12-15", BTBT="2020-06-01", CAN="2019-11-20", WULF="2021-12-15", CIFR="2021-08-30", IREN="2021-11-17", BTDR="2023-04-17", EBON="2020-06-26", ARBK="2021-09-23"); NW = {s: yy(s).adj[d:] for s, d in NEW_.items()}
OLD["MSTR"] = OLD["MSTR"]["2020-09-01":]; OLD = {k: v["2017-12-01":] for k, v in OLD.items()}
ses = OLD["RIOT"].index[OLD["RIOT"].index >= "2017-09-01"]; ses = ses[ses < END]; c16, c17 = at(ses, 16), at(ses, 17); rb = np.log(c16).diff()
def clue(S):
    E = {}
    for s, p in S.items(): r = np.log(p.where(p > 0)).reindex(ses).diff().clip(-1, 1); e = A.beta_resid(r, rb); E[s] = e / e.rolling(250, min_periods=60).std().shift(1)
    m = pd.DataFrame(E).clip(-4, 4).mean(axis=1).rolling(5, min_periods=4).mean(); return m / m.expanding(60).std(), pd.DataFrame(E).notna().sum(axis=1)
def book(z, start, ext=False, hold=5):
    """Decided at 16:00, filled at 17:00 New York time, held to 17:00 of the next session."""
    r = c17.pct_change(); v = (r ** 2).ewm(halflife=14, min_periods=20).mean() ** .5; zz = z.clip(-2.5, 2.5); zz = zz.where(zz.abs() > 1, 0.) if ext else zz; w = (zz * .10 / 252 ** .5 / v).clip(-1.5, 1.5).fillna(0).rolling(hold, min_periods=1).mean().shift(1).fillna(0); t = w.diff().abs().fillna(0); return [(w * r.fillna(0) - k * .001 * t)[start:] for k in (0, 1, 2)], float(t[start:].mean() * 252)
D_ = {}; Z = {"new shares": clue(NW), "old four, clocks repaired": clue(OLD), "all": clue({**NW, **OLD})}
print("shares a day", {k: round(float(v[1]["2019":].mean()), 1) for k, v in Z.items()}); s0 = str((Z["new shares"][1] >= 1).idxmax())[:10]; print("start", s0)
for k, (z, _) in Z.items():
    s0 = str(z.first_valid_index())[:10]
    for e in (False, True):
        q, tu = book(z, s0, e); n = k + (", only beyond 1" if e else ""); D_[n] = dict(gross=res.sr(q[0], 252), net=show(n, q[1], 252), x2=res.sr(q[2], 252), start=s0, turnover=tu, halves=[res.sr(q[1][:"2021"], 252)["sr"], res.sr(q[1]["2022":], 252)["sr"]]); y = ("gross", "x2"); cal = [s.reindex(pd.date_range(s.index[0], END - D)).fillna(0) for s in q]; j = res.judge(*cal); acc = j.pop("account"); D_[n]["money"] = j; print("     gross", round(D_[n]["gross"]["sr"], 2), "x2", round(D_[n]["x2"]["sr"], 2), "halves", np.round(D_[n]["halves"], 2), "| MINT", round(j["eq_pp"], 2), round(j["se"], 2), "x2", round(j["x2cost_pp"], 2), "link", round(j["link_with_mint"], 2)); acc.to_frame("r").to_parquet(f"{O}/BTC-STOCKS_{n.replace(' ', '_')}.parquet")
D_["same_clue_link"] = float(pd.concat([Z["new shares"][0], Z["old four, clocks repaired"][0]], axis=1).corr().iloc[0, 1]); print("link of the two clues", D_["same_clue_link"]); dump("S", D_)
