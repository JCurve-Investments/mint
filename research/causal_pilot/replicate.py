"""Independent re-implementation of the 'MINT Causal Intelligence' FOMC pilot protocol.
import warnings; warnings.filterwarnings("ignore")
Written from the protocol text only; no MINT engine code is used. Holdout (>= 2025-07-01) is never read."""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "data")
COST = 0.0018; CFG = {"C": 0.1}; NBOOT = 5000; RNG = np.random.default_rng(20261221)
HOLDOUT = pd.Timestamp("2025-07-01", tz="UTC")

# ---------- events ----------
def events(start="2015-01-01", end="2025-06-30"):
    jk = pd.read_csv(os.path.join(D, "fomc_surprises_jk.csv"))
    jk["t"] = pd.to_datetime(jk.start).dt.tz_localize("America/New_York")   # JK times are Eastern
    # JK label 2020-03-03 (10:00, emergency 50bp cut) "Scheduled"; it was unscheduled, so drop it.
    sched = jk.Event.eq("FOMC Rate Decision (Scheduled)") & ~jk.start.str.startswith("2020-03-03")
    e = jk[sched & (jk.t >= pd.Timestamp(start, tz="America/New_York")) & (jk.t <= pd.Timestamp(end + " 23:59", tz="America/New_York"))].copy()
    assert (e.t.dt.tz_convert("UTC") < HOLDOUT).all()
    e["rate"] = e[["ED1", "ED2", "ED3", "ED4"]].mean(axis=1)          # fixed equal weights, no PCA
    e["sp"] = e.SP500
    pol = np.sign(e.rate) * np.sign(e.sp) < 0                         # opposite signs -> policy shock
    e["mp"] = np.where(pol, e.rate, 0.0); e["cbi"] = np.where(pol, 0.0, e.rate)
    e["date"] = e.t.dt.date
    return e.reset_index(drop=True)

FEATS = {
    "market": ["mom5", "mom20", "vol20"],
    "surprise": ["rate", "sp"],
    "raw": ["mom5", "mom20", "vol20", "rate", "sp"],
    "split": ["mom5", "mom20", "vol20", "mp", "cbi", "sp"],
}

def daily_rows(e, px, h, before=False):
    px = px.sort_values("date").reset_index(drop=True); dates = list(px.date); c = px.close.values
    dn = pd.to_datetime(px.date).values.astype("datetime64[D]")
    lr = np.diff(np.log(c), prepend=np.nan)
    out = []
    for _, r in e.iterrows():
        k = int(np.searchsorted(dn, np.datetime64(r.date, "D"), side="right"))  # first dated session strictly after
        f = k - 1                                                     # last session dated on/before announcement day
        if before and f >= 0 and dn[f] == np.datetime64(r.date, "D"): f -= 1   # variant: strictly before
        if f < 21 or k + h >= len(c): continue
        ret = c[k + h] / c[k] - 1
        out.append(dict(date=r.date, rate=r.rate, sp=r.sp, mp=r.mp, cbi=r.cbi,
                        mom5=c[f] / c[f - 5] - 1, mom20=c[f] / c[f - 20] - 1, vol20=np.nanstd(lr[f - 19:f + 1]),
                        ret=ret, y=int(ret > 0), entry=dates[k]))
    return pd.DataFrame(out)

def hourly_rows(e, k, h):
    k = k.sort_values("open_ts").reset_index(drop=True); ts = k.open_ts.values
    out = []
    for _, r in e.iterrows():
        ann = r.t.tz_convert("UTC")
        ent = (ann + pd.Timedelta(minutes=40)).ceil("h")              # first whole hour opening >= 40 min after
        i = np.searchsorted(ts, ent.to_datetime64()); 
        if i >= len(ts) or ts[i] != ent.to_datetime64(): continue
        j = np.searchsorted(ts, (ent + pd.Timedelta(hours=h)).to_datetime64())
        if j >= len(ts) or ts[j] != (ent + pd.Timedelta(hours=h)).to_datetime64(): continue
        # prior features: candles completed before announcement
        p = k[k.open_ts + pd.Timedelta(hours=1) <= ann]
        if len(p) < 481: continue
        cl = p.close.values; lr = np.diff(np.log(cl))
        ret = k.open.values[j] / k.open.values[i] - 1
        out.append(dict(date=r.date, rate=r.rate, sp=r.sp, mp=r.mp, cbi=r.cbi,
                        mom5=cl[-1] / cl[-121] - 1, mom20=cl[-1] / cl[-481] - 1, vol20=lr[-480:].std(),
                        ret=ret, y=int(ret > 0), entry=ent))
    return pd.DataFrame(out)

def fit_predict(tr, te, cols):
    if cols is None: return np.full(len(te), tr.y.mean())
    sc = StandardScaler().fit(tr[cols]); m = LogisticRegression(C=CFG["C"]).fit(sc.transform(tr[cols]), tr.y)
    return m.predict_proba(sc.transform(te[cols]))[:, 1]

def evaluate(rows, split_date):
    tr = rows[rows.date < split_date]; te = rows[rows.date >= split_date]
    res = dict(n_train=len(tr), n_test=len(te)); P = {}
    for name, cols in [("base", None)] + list(FEATS.items()):
        p = fit_predict(tr, te, cols); P[name] = p
        pos = np.where(p > 0.5, 1, -1); net = pos * te.ret.values - COST
        res[name] = dict(brier=float(np.mean((p - te.y.values) ** 2)), hit=float(np.mean((p > 0.5) == (te.y.values == 1))),
                         net=float(net.mean()), longs=int((p > 0.5).sum()))
    y = te.y.values; ret = te.ret.values; n = len(te)
    idx = RNG.integers(0, n, (NBOOT, n))
    def bs(f): v = np.array([f(ix) for ix in idx]); return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5)), float(np.mean(v >= 0))]
    se = {k: (P[k] - y) ** 2 for k in P}
    nets = {k: np.where(P[k] > 0.5, 1, -1) * ret - COST for k in P}
    res["ci_brier_split_minus_raw"] = bs(lambda ix: se["split"][ix].mean() - se["raw"][ix].mean())
    res["ci_brier_split_minus_market"] = bs(lambda ix: se["split"][ix].mean() - se["market"][ix].mean())
    res["ci_net_split"] = bs(lambda ix: nets["split"][ix].mean())
    res["ci_net_split_minus_raw"] = bs(lambda ix: nets["split"][ix].mean() - nets["raw"][ix].mean())
    # one-sided bootstrap p that split beats BOTH raw and market on Brier (pilot's gate)
    res["p_split_better_raw"] = res["ci_brier_split_minus_raw"][2]
    res["p_split_better_market"] = res["ci_brier_split_minus_market"][2]
    res["test_base_rate_up"] = float(y.mean())
    return res, te.assign(**{f"p_{k}": v for k, v in P.items()})

def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o): run = max(run, (m - r) * ps[i]); adj[i] = min(1, run)
    return adj.tolist()

def load_yahoo(name, dating="correct"):
    px = pd.read_csv(os.path.join(D, name), parse_dates=["utc_ts"])
    if dating == "pit_bug":   # reproduce pit.py: fixed EST offset (-5h) applied all year
        px["date"] = (px.utc_ts - pd.Timedelta(hours=5)).dt.date
    else:
        px["date"] = pd.to_datetime(px.date).dt.date
    return px

def main():
    e = events(); out = {"n_events": len(e), "results": {}}
    btc = load_yahoo("yahoo_BTC-USD.csv"); gold = load_yahoo("yahoo_GCF.csv")
    split_d = pd.Timestamp("2021-01-01").date()
    for a, px in [("BTC", btc), ("Gold", gold)]:
        for h in (1, 5):
            r, te = evaluate(daily_rows(e, px, h), split_d); out["results"][f"{a} {h}s"] = r
            te.to_csv(os.path.join(HERE, "out", f"test_{a}_{h}s.csv"), index=False)
    kx = pd.read_csv(os.path.join(D, "kraken_PF_XBTUSD.csv"), parse_dates=["open_ts"])
    for h in (24, 5):
        r, te = evaluate(hourly_rows(e, kx, h), pd.Timestamp("2024-01-01").date()); out["results"][f"BTC {h}h"] = r
    kg = pd.read_csv(os.path.join(D, "kraken_PF_PAXGUSD.csv"), parse_dates=["open_ts"])
    out["gold_hourly_train_events"] = int((hourly_rows(e, kg, 5).date < pd.Timestamp("2024-01-01").date()).sum())
    # pit.py dating-bug sensitivity for gold
    gb = load_yahoo("yahoo_GCF.csv", "pit_bug"); out["gold_pit_bug"] = {}
    for h in (1, 5):
        r, _ = evaluate(daily_rows(e, gb, h), split_d); out["gold_pit_bug"][f"Gold {h}s"] = {k: r[k] for k in ("n_test", "market", "raw", "split", "ci_brier_split_minus_raw")}
    keys = list(out["results"]); ps = [max(out["results"][k]["p_split_better_raw"], out["results"][k]["p_split_better_market"]) for k in keys]
    out["holm"] = dict(zip(keys, holm(ps)))
    json.dump(out, open(os.path.join(HERE, "out", "replicate.json"), "w"), indent=1, default=str)
    print(f"events {len(e)}")
    print(f"{'test':10}{'ntr':>4}{'nte':>4}{'mkt':>8}{'raw':>8}{'split':>8}{'hit':>6}{'net%':>8}  CI(split-raw)  CI(split-mkt)  holm")
    for k, r in out["results"].items():
        print(f"{k:10}{r['n_train']:4}{r['n_test']:4}{r['market']['brier']:8.5f}{r['raw']['brier']:8.5f}{r['split']['brier']:8.5f}{r['split']['hit']*100:6.1f}{r['split']['net']*100:8.3f}  "
              f"[{r['ci_brier_split_minus_raw'][0]:+.4f},{r['ci_brier_split_minus_raw'][1]:+.4f}] [{r['ci_brier_split_minus_market'][0]:+.4f},{r['ci_brier_split_minus_market'][1]:+.4f}] {out['holm'][k]:.2f}")
    print("gold hourly train events", out["gold_hourly_train_events"])
    for k, r in out["gold_pit_bug"].items(): print("PIT-BUG", k, r["n_test"], round(r["market"]["brier"], 5), round(r["raw"]["brier"], 5), round(r["split"]["brier"], 5), round(r["split"]["net"] * 100, 3))

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True); main()
