"""FG-1 gold track (PREREG_FG1.md section 4): WGC China/India premiums vs GC=F. Historical only.
Usage: python -I study_gold.py WGC_XLSX OUTDIR [LAG_DAYS]
The WGC file is not committed (WGC licence forbids redistribution); a private copy is in project files flowgold_raw/.
"""
import sys, os, json, urllib.request, datetime as dt
import numpy as np, pandas as pd, openpyxl
from zoneinfo import ZoneInfo

XLSX, OUT = sys.argv[1], sys.argv[2]
LAG = int(sys.argv[3]) if len(sys.argv) > 3 else 7
os.makedirs(OUT, exist_ok=True)
END = pd.Timestamp("2025-06-30")
SPLITS = {"china": (pd.Timestamp("2003-07-01"), pd.Timestamp("2015-01-01")),
          "india": (pd.Timestamp("2012-01-01"), pd.Timestamp("2019-01-01"))}
NB, SEED = 5000, 7


def read_wgc():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    out = {}
    for key, sheet in [("china", "Chinese premiums-discounts"), ("india", "Indian premiums-discounts")]:
        rows = []
        for r in wb[sheet].iter_rows(values_only=True):
            d, v = r[0], r[1]
            if v is None or d is None: continue
            try: d = pd.Timestamp(d)
            except Exception: continue
            if isinstance(v, (int, float)): rows.append((d, float(v)))
        s = pd.Series(dict(rows)).sort_index()
        out[key] = s[s.index <= END]          # holdout guard
    return out


def gc_close():
    p2 = int(dt.datetime(2025, 7, 1, tzinfo=dt.timezone.utc).timestamp())
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/GC%3DF?period1=946684800&period2={p2}&interval=1d"
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    j = json.loads(urllib.request.urlopen(req, timeout=60).read())["chart"]["result"][0]
    ny = ZoneInfo("America/New_York")
    d = [dt.datetime.fromtimestamp(t, ny).date() for t in j["timestamp"]]  # exchange-local session date (no DST shift)
    s = pd.Series(j["indicators"]["quote"][0]["close"], index=pd.to_datetime(d)).dropna()
    s = s[~s.index.duplicated()]
    return s[s.index <= END]


def block_idx(n, rng, block):
    k = int(np.ceil(n / block)); st = rng.integers(0, max(1, n - block + 1), size=k)
    return np.concatenate([np.arange(a, a + block) for a in st])[:n]


def resid(y, X):
    X1 = np.column_stack([np.ones(len(y)), X]); return y - X1 @ np.linalg.lstsq(X1, y, rcond=None)[0]


def pcorr(x, y, B):
    return float(np.corrcoef(resid(x, B), resid(y, B))[0, 1])


def boot(fn, n, block, seed=SEED):
    rng = np.random.default_rng(seed); return np.array([fn(block_idx(n, rng, block)) for _ in range(NB)])


def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.zeros(m); run = 0
    for i, j in enumerate(o):
        run = max(run, min(1, (m - i) * ps[j])); adj[j] = run
    return adj.tolist()


def main():
    W = read_wgc(); gc = gc_close()
    daily = pd.DataFrame({"gc": gc})
    lg = np.log(daily["gc"])
    daily["ma_reg"] = (daily["gc"].rolling(50).mean() > daily["gc"].rolling(200).mean()).astype(float)
    daily["ewma_vol"] = lg.diff().ewm(span=20).std()
    fri = daily.index[daily.index.weekday == 4]
    wk = daily.loc[fri].copy()
    lw = np.log(wk["gc"])
    wk["r4"], wk["r13"], wk["r52"] = lw.diff(4), lw.diff(13), lw.diff(52)
    wk["y4"], wk["y1"] = lw.shift(-4) - lw, lw.shift(-1) - lw
    # realised vol over the next 20 trading days
    rv = lg.diff().rolling(20).std().shift(-20)
    wk["rv4"] = rv.reindex(fri)
    for k, s in W.items():
        bp = (s / gc.reindex(s.index).ffill()) * 1e4           # premium in bp of the gold price, same date
        avail = bp.copy(); avail.index = avail.index + pd.Timedelta(days=LAG)  # usable only LAG days later
        a = avail.reindex(avail.index.union(fri)).ffill().reindex(fri)
        a[a.index < avail.index.min()] = np.nan
        wk[f"{k}_bp"] = a
        wk[f"{k}_lvl"] = (a - a.rolling(52, min_periods=26).mean()) / a.rolling(52, min_periods=26).std()
        wk[f"{k}_chg"] = a - a.shift(4)
    wk = wk[wk.index <= END]
    BASE = ["ma_reg", "r4", "r13", "r52"]
    res = {"lag_days": LAG, "coverage": {k: [str(v.index.min().date()), str(v.index.max().date()), len(v)] for k, v in W.items()},
           "india_note": "WGC revised the whole Indian history with a new method in Jan 2025: revised series, not as-published"}
    tests, signs, feats = {}, {}, {}
    for gid, (asset, f) in {"G1": ("china", "lvl"), "G2": ("china", "chg"), "G3": ("india", "lvl"), "G4": ("india", "chg")}.items():
        col = f"{asset}_{f}"; d0, e0 = SPLITS[asset]
        D = wk[BASE + [col, "y4", "y1"]].dropna()
        dis, ev = D[(D.index >= d0) & (D.index < e0)], D[D.index >= e0]
        s = float(np.sign(pcorr(dis[col].values, dis["y4"].values, dis[BASE].values)))
        x, y, B = ev[col].values, ev["y4"].values, ev[BASE].values
        obs = s * pcorr(x, y, B)
        bd = boot(lambda i: s * pcorr(x[i], y[i], B[i]), len(y), 8)
        tests[gid] = dict(feature=col, sign_from_discovery=s, discovery_pcorr=float(pcorr(dis[col].values, dis["y4"].values, dis[BASE].values)),
                          n_disc=len(dis), n_eval=len(ev), eval_signed_pcorr=obs, p=float(np.mean(bd <= 0)),
                          ci90=[float(np.percentile(bd, 5)), float(np.percentile(bd, 95))],
                          y1_signed_pcorr_report=s * pcorr(x, ev["y1"].values, B))
        signs[gid] = s; feats[gid] = col
    # G5 risk: |lvl| -> next 4w realised vol beyond EWMA vol
    wk["absprem"] = wk[["china_lvl", "india_lvl"]].abs().sum(axis=1, min_count=1)
    D = wk[["absprem", "ewma_vol", "rv4"]].dropna()
    d0, e0 = SPLITS["china"]
    dis, ev = D[(D.index >= d0) & (D.index < e0)], D[D.index >= e0]
    s5 = float(np.sign(pcorr(dis["absprem"].values, dis["rv4"].values, dis[["ewma_vol"]].values)))
    x, y, B = ev["absprem"].values, ev["rv4"].values, ev[["ewma_vol"]].values
    bd = boot(lambda i: s5 * pcorr(x[i], y[i], B[i]), len(y), 8)
    tests["G5"] = dict(feature="|china_lvl|+|india_lvl|", sign_from_discovery=s5, n_eval=len(ev),
                       eval_signed_pcorr=s5 * pcorr(x, y, B), p=float(np.mean(bd <= 0)),
                       ci90=[float(np.percentile(bd, 5)), float(np.percentile(bd, 95))])
    # G6 trading overlay
    sd = {}
    for g, col in feats.items():
        a = "china" if "china" in col else "india"
        d0, e0 = SPLITS[a]
        sd[g] = float(wk.loc[(wk.index >= d0) & (wk.index < e0), col].std())
    comp = sum((signs[g] * wk[feats[g]] / sd[g]).fillna(0) for g in feats)
    sig = np.sign(comp).replace(0, 0.0)
    sig_d = sig.reindex(daily.index).ffill().fillna(0)             # decided at Friday close, applied from next session
    ret_next = daily["gc"].shift(-1) / daily["gc"] - 1
    e_base = daily["ma_reg"]
    e_ov = (e_base * (1 + 0.5 * sig_d)).clip(0, 1.5)
    ev_idx = daily.index[(daily.index >= SPLITS["china"][1]) & (daily.index < END)]

    def net(e):
        e = e.reindex(ev_idx)
        return (e * ret_next.reindex(ev_idx) - 0.00025 * e.diff().abs().fillna(0)).fillna(0)

    def perf(n):
        w = (1 + n).cumprod()
        return dict(ann=float(n.mean() * 252 * 100), sharpe=float(n.mean() / n.std() * np.sqrt(252)),
                    mdd=float((w / w.cummax() - 1).min() * 100))
    nb, no = net(e_base), net(e_ov)
    d = (no - nb).values
    bd = boot(lambda i: d[i].mean(), len(d), 40)
    pb, po = perf(nb), perf(no)
    tests["G6"] = dict(base=pb, overlay=po, buyhold=perf(net(pd.Series(1.0, index=daily.index))),
                       diff_ann=float(d.mean() * 252 * 100), p=float(np.mean(bd <= 0)),
                       ci90=[float(np.percentile(bd, 5) * 25200), float(np.percentile(bd, 95) * 25200)],
                       mdd_ok=bool(po["mdd"] - pb["mdd"] > -5), share_long_tilt=float((sig_d.reindex(ev_idx) > 0).mean()))
    ids = ["G1", "G2", "G3", "G4", "G5", "G6"]
    for g, h in zip(ids, holm([tests[g]["p"] for g in ids])):
        tests[g]["holm"] = h
        tests[g]["PASS"] = bool(h < 0.05 and (tests[g].get("mdd_ok", True)) and (g != "G6" or tests[g]["diff_ann"] > 0))
    res["tests"] = tests
    # descriptive (report only): premium levels by period
    res["describe_bp"] = {k: {str(y): float(v) for y, v in wk[f"{k}_bp"].groupby(wk.index.year).mean().dropna().items()} for k in W}
    json.dump(res, open(os.path.join(OUT, f"fg1_gold_results_lag{LAG}.json"), "w"), indent=1)
    wk.to_csv(os.path.join(OUT, f"gold_weekly_lag{LAG}.csv"))
    print(json.dumps(tests, indent=1))


if __name__ == "__main__":
    main()
