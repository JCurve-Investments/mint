"""Longer check from trades alone, every 16th day 2020-01-01 to 2025-06-30. usage: long.py days | show    then fetch with: python3 -I fetch_agg.py <dir> out/long_days.json"""
from sim import *
from analyse import line, table, clus, pair, save
LD = "/tmp/e8/raw/e1/inv4/agg"
def days(): json.dump([str(d.date()) for d in pd.date_range("2020-01-01", "2025-06-30", freq="16D")], open("out/long_days.json", "w"))
def book(t):
    """best prices guessed from the last trade on each side; queue unknown, so a resting order needs a trade THROUGH its price"""
    s = t.sell.values; p = t.p.values.astype("f8"); b = pd.Series(np.where(s, p, np.nan)).ffill().bfill().values; a = pd.Series(np.where(~s, p, np.nan)).ffill().bfill().values; last = pd.Series(s); b = np.where(s, b, np.minimum(b, p - 1)); a = np.where(~s, a, np.maximum(a, p + 1)); k = np.r_[(t.t.values[1:] // 100) != (t.t.values[:-1] // 100), True]; return pd.DataFrame(dict(t=t.t.values[k], b=b[k], a=a[k], bq=1e9, aq=1e9))
def show():
    C = json.load(open("out/choice.json")); F = C["finalist"]; S = {n: SET[n] for n in dict.fromkeys(["1 immediate", "2 patient 5m", "2 patient 30m", C["3"], F]) if not ("share" in n or "queue" in n)}; O = []
    for D in json.load(open("out/long_days.json")):
        f = f"{LD}/{D}.t.parquet"
        if not os.path.exists(f): continue
        t = pd.read_parquet(f); q = book(t); X = {g: Side(q, t, g) for g in (1, -1)}; m = pd.Timestamp(D).value / 1e6
        for x in (1, 361, 721, 1081):
            t0 = m + x * 6e4; v = move24(t0)
            if not np.isfinite(v) or v == 0: continue
            for smp, g in (("H", int(np.sign(v))), ("against", -int(np.sign(v)))):
                s = X[g]; i0 = s.i(t0); mid = s.mid[i0]; u = abs(mid) * 1e-4
                if s.tb[i0] < t0 - 3e4 or s.tb[-1] < t0 + 40 * 6e4: continue
                for nm, how in S.items(): p, f_, tf, te = s.run(how, t0, .1); O.append(dict(day=D, smp=smp, t0=t0, g=g, name=nm, size=.1, px=(p - mid) / u, f=f_, wait=(te - t0) / 6e4, after=(s.mid[s.i(tf + 3e5)] - s.mid[s.i(tf)]) / u if tf > 0 else np.nan))
    x = table(pd.DataFrame(O), .1, "deribit"); R_ = {k: {n: line(x[(x.smp == k) & (x.name == n)]) for n in S} for k in ("H", "against")}; 
    for nm in ("2 patient 30m", C["3"]): h = x[(x.smp == "H") & (x.name == nm)]; R_[f"{nm}, by year, H"] = {y: dict(saving=clus(g, "save")[:2], filled=g.f.mean()) for y, g in h.groupby(h.day.str[:4])}
    R_["after the event: follow against simple patient"] = {k: pair(x[x.smp == k], C["3"], "2 patient 30m") for k in ("H", "against")}
    if F in S: R_["finalist against simple patient, shown only"] = pair(x[x.smp == "H"], F, "2 patient 30m")
    save("long", R_); print(json.dumps(R_, default=lambda v: round(float(v), 3)))
if __name__ == "__main__": globals()[sys.argv[1]]()
