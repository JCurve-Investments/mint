"""FAULT-25 shared parts: coin panel, old markets, block errors, small-book judge. Nothing dated 2025-07-01 or later is kept."""
import hashlib, json, os, sys, warnings; warnings.filterwarnings("ignore")
os.environ.setdefault("E8_RAW", "/tmp/e8/raw"); os.environ.setdefault("ENGINE_ROOT", "/home/user/wt/ll06yn")
sys.path.insert(0, "/home/user/mint/research/resolve153")
import res
from res import np, pd, b
from scipy import stats as st
RAW = b.RAW; F = f"{RAW}/f25"; END = b.END; D = b.D; OUT = "/home/user/mint/research/fault25/out"
STABLE = {"BTC", "USDC", "BUSD", "TUSD", "PAX", "USDP", "USDS", "USDSB", "FDUSD", "DAI", "UST", "USTC", "SUSD", "AEUR", "EURI", "EUR", "GBP", "AUD", "PAXG", "WBTC", "BTCST", "XUSD", "USD1", "BETH", "WBETH", "BNSOL", "STBT"}
PANEL = os.environ.get("F25_PANEL", "")          # "_full": the repaired panel (panel_full.py, amendment 10)
def half(c): return "A" if int(hashlib.md5(c.encode()).hexdigest(), 16) % 2 == 0 else "B"
def base(s): s = s.str[:-4]; return s.str.replace(r"^10+", "", regex=True).where(s.str.match(r"^1000+"), s)      # 1000SHIB is SHIB
def coins():
    """Wide daily tables: close, dollar volume, funding per day (nan where no perpetual). Columns are coin names."""
    f = f"{F}/coins{PANEL}.pkl"
    if os.path.exists(f):
        W = pd.read_pickle(f)
        if PANEL: W["r"] = W["r"].where(W["c"].notna() & W["c"].shift(1).notna())          # amendment 12: no return on days a coin did not trade
        return W
    c = pd.read_parquet(f"{RAW}/income/coins.parquet"); c = c[c.date < END]; keep = []
    for s, g in c.groupby("s"):
        k = s[:-4]
        if k in STABLE or (k.endswith(("UP", "DOWN", "BULL", "BEAR")) and k not in ("JUP", "SYRUP")) or len(g) < 400 or g.qv.iloc[:90].median() < 1e6: continue
        keep.append(s)
    c = c[c.s.isin(keep)]; W = {k: c.pivot(index="date", columns="s", values=k).rename(columns=lambda s: s[:-4]) for k in ("c", "h", "l", "qv")}
    ix = pd.date_range(W["c"].index[0], END - D); W = {k: v.reindex(ix) for k, v in W.items()}; W["c"] = W["c"].ffill(limit=3)
    u = pd.read_parquet(f"{RAW}/income/funding.parquet"); u = u[u.t < END.timestamp()]; u["d"] = pd.to_datetime(u.t, unit="s").dt.floor("D"); u["k"] = u.s.str[:-4]; W["f"] = u[u.k.isin(W["c"].columns)].groupby(["d", "k"]).f.sum().unstack().reindex(ix).reindex(columns=W["c"].columns)
    r = W["c"].pct_change(fill_method=None); W["r"] = r.where(r < 2, 0.).clip(lower=-.95); pd.to_pickle(W, f); return W
def yh(sym):
    """Yahoo closes and bars from the fetched files, exchange dates."""
    r = json.load(open(f"{F}/yh/{sym.replace('^', 'i_').replace('=', '_')}.json"))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; adj = (r["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]
    d = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(); x = pd.DataFrame(dict(o=q["open"], h=q["high"], l=q["low"], c=q["close"], v=q["volume"], adj=adj), d).astype(float); x = x[(x.c > 0) & (x.adj > 0)]; return x[~x.index.duplicated()][:END - D]
def fred(s): x = pd.read_csv(f"{F}/fred_{s}.csv", index_col=0, parse_dates=True).iloc[:, 0]; x = pd.to_numeric(x, errors="coerce").dropna(); return x[x.index < END]
def ewv(r, hl=20, mp=20): return (r ** 2).ewm(halflife=hl, min_periods=mp).mean() ** .5
def money(w, r, cost, fund=None, k=1.):
    """w: holdings decided at the end of each day; earned the next day. Weekly or daily is up to the caller. Returns net daily return per market."""
    h = w.fillna(0).shift(1).fillna(0); rr = r.fillna(0); o = h * rr - h.diff().abs().fillna(0) * cost * k
    if fund is not None: o = o - h * fund.fillna(0)
    return o
def pool(x, live, target=.10, ppy=365):
    """Average over the markets alive each day, then sized to `target` yearly swing with past days only."""
    n = live.sum(1); p = (x.where(live, 0).sum(1) / n.where(n >= 3)).dropna(); v = np.maximum(ewv(p, 60, 60), p.expanding(60).std()).shift(1); q = (target / ppy ** .5 / v).clip(upper=20); return (p * q).dropna()
def sr(x, ppy=365, L=91): return {k: round(float(v), 4) for k, v in res.sr(x, ppy, L).items()}
def eqgain(a, c, vol=10., ppy=365, L=91, B=4000, seed=5):
    """Points a year of c over a when both run at `vol` percent yearly swing; block error; one-sided p."""
    z = pd.concat([a, c], axis=1).dropna().values.T; f = lambda s: vol * ppy ** .5 * (s[2] / np.sqrt(np.maximum(s[3] - s[2] ** 2, 1e-18)) - s[0] / np.sqrt(np.maximum(s[1] - s[0] ** 2, 1e-18)))
    X = np.array([z[0], z[0] ** 2, z[1], z[1] ** 2]); v = float(f(X.mean(1))); s = f(b._sums(X, L, B, seed)); e = float(s.std()) or 1e-9; return dict(gain=round(v, 3), se=round(e, 3), p=round(float(st.norm.sf(v / e)), 4), lo=round(v - 1.645 * e, 3), hi=round(v + 1.645 * e, 3), days=z.shape[1])
def panel_link(x, y, L=28, B=1500, seed=3, min_n=5):
    """Rank link, clue against outcome, both ranked over the whole panel after removing nothing; error from redrawn blocks of days across all markets."""
    X, Y = x.stack(), y.stack(); z = pd.concat([X, Y], axis=1).dropna(); z = z[np.isfinite(z).all(axis=1)]; a = z.rank(); a = (a - a.mean()) / a.std(); g = pd.DataFrame(dict(xy=a.iloc[:, 0] * a.iloc[:, 1], n=1.)).groupby(level=0).sum().reindex(x.index, fill_value=0).values.T; s = b._sums(g, L, B, seed); v = float(g[0].sum() / g[1].sum()); e = float((s[0] / np.maximum(s[1], 1e-9)).std()); return dict(link=round(v, 4), se=round(e, 4), p=round(float(st.norm.sf(v / e)), 4), n=int(len(z)), markets=int(z.index.get_level_values(1).nunique()))
def mint(gross, net, net2, share=.2):
    """The small separate book beside MINT."""
    j = res.judge(gross, net, net2, share=share); return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in dict(points=j["eq_pp"], se=j["se"], lo=j["lo"], hi=j["hi"], p=j["p"], doubled=j["x2cost_pp"], before_costs=j["gross_pp"], own_sr=j["own"]["sr"], own_se=j["own"]["se"], link_with_mint=j["link_with_mint"], money_used=j["capital_share"], window=j["window"], fall_mint=j["worst_fall_mint"], fall_new=j["worst_fall_new"], by_year=j["by_year"]).items()}
def save(name, o): os.makedirs(OUT, exist_ok=True); json.dump(b.clean(o), open(f"{OUT}/{name}{PANEL}.json", "w"), indent=1); print(json.dumps(b.clean(o), indent=None)[:3500])
def series(code, s): os.makedirs(f"{F}/acc", exist_ok=True); s.to_frame("r").to_parquet(f"{F}/acc/{code}{PANEL}.parquet")
