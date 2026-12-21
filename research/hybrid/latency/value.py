"""LAT-1 Part 2 + Part 3: how much of a scheduled release's excess variance is still ahead after a detection delay d.

Inputs: Binance Vision 1-minute klines (zips) in MINDIR; release times from the point-in-time store.
Outputs (OUT): er_curve_<asset>.csv, tests.csv, curve_<asset>.csv (walk-forward by year + frozen),
forecasts_<asset>.csv (daily panel, INTERFACE.md clock), events_<asset>.csv.
Development data only: nothing after 2025-06-30 23:59 UTC is loaded (holdout locked)."""
import glob, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

MINDIR = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/user/work/min")
ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "out"
STORE = ROOT / "research/timemachine/data/store"
END = pd.Timestamp("2025-06-30 23:59", tz="UTC")           # last minute allowed (holdout locked)
import os
H = int(os.environ.get("LAT_H_MIN", 24 * 60))       # primary 24 h; secondary run LAT_H_MIN=240
SUF = "" if H == 24 * 60 else f"_h{H}"
GRID = [d for d in [0, 1, 2, 5, 9, 10, 15, 30, 60, 137, 240] if d < H]
CUR = {"btc": 9, "gold": 137}
SYM = {"btc": "BTCUSDT", "gold": "PAXGUSDT"}
DEV0 = pd.Timestamp("2020-01-01", tz="UTC")
FROZEN_END = {"btc": pd.Timestamp("2019-12-31 23:59", tz="UTC"), "gold": pd.Timestamp("2022-08-31 23:59", tz="UTC")}
rng = np.random.default_rng(7)


def load_minutes(sym):
    parts = []
    for f in sorted(glob.glob(str(MINDIR / f"{sym}-1m-*.zip"))):
        ym = f.rsplit("-1m-", 1)[1][:7]
        if ym > "2025-06":
            continue
        with zipfile.ZipFile(f) as z:
            df = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 4])
        t = df[0].astype("int64")
        t = np.where(t > 1e14, t // 1000, t)                  # 2025+ files use microseconds
        parts.append(pd.Series(df[4].values, index=pd.to_datetime(t, unit="ms", utc=True)))
    s = pd.concat(parts).sort_index()
    s = s[~s.index.duplicated()]
    s = s[s.index <= END]
    idx = pd.date_range(s.index[0], s.index[-1], freq="1min")
    have = pd.Series(1, index=s.index).reindex(idx).fillna(0).values
    c = s.reindex(idx).ffill()
    r2 = np.r_[0.0, np.diff(np.log(c.values)) ** 2]
    return idx, np.cumsum(r2), np.log(c.values), have


def releases():
    ev = []
    for name in ("cpi", "nfp", "fomc"):
        d = pd.read_csv(STORE / f"e_{name}_release.csv.gz")
        for t in pd.to_datetime(d["t"], utc=True):
            ev.append((name, t))
    return pd.DataFrame(ev, columns=["kind", "t0"]).sort_values("t0").reset_index(drop=True)


def rv_row(idx0, cs, t0, delays):
    """RV(t0+d, t0+H) for every d in delays (minutes); None if out of range."""
    i = int((t0 - idx0) / pd.Timedelta("1min"))
    if i < 1 or i + H >= len(cs):
        return None
    return cs[i + H] - cs[i + np.asarray(delays)]


def build(asset):
    idx, cs, lp, have = load_minutes(SYM[asset])
    idx0 = idx[0]
    rel = releases()
    rel = rel[(rel.t0 >= idx0 + pd.Timedelta(days=29)) & (rel.t0 + pd.Timedelta(minutes=H) <= END)]
    all_t = releases().t0
    D = np.arange(0, H)                                     # every delay 0..1439 min
    def busy(t):        # any release within [t-60min, t+H]
        return ((all_t >= t - pd.Timedelta(minutes=60)) & (all_t <= t + pd.Timedelta(minutes=H))).any()
    rows, ev_rv, ev_ctl, pl_rv, pl_ctl = [], [], [], [], []
    for _, e in rel.iterrows():
        t0 = e.t0
        i = int((t0 - idx0) / pd.Timedelta("1min"))
        if have[i - 5:i + 60].mean() < 0.9:                 # need real trades around the release
            continue
        rv = rv_row(idx0, cs, t0, D)
        ctl = [rv_row(idx0, cs, t0 - pd.Timedelta(weeks=k), D) for k in range(1, 5) if not busy(t0 - pd.Timedelta(weeks=k))]
        ctl = [c for c in ctl if c is not None]
        if rv is None or len(ctl) < 2:
            continue
        # placebo: same clock 7 days earlier, with its own controls 8-11 weeks... (weeks 2-5 before the placebo)
        tp = t0 - pd.Timedelta(weeks=1)
        prv = rv_row(idx0, cs, tp, D) if not busy(tp) else None
        pctl = [rv_row(idx0, cs, tp - pd.Timedelta(weeks=k), D) for k in range(1, 5) if not busy(tp - pd.Timedelta(weeks=k))]
        pctl = [c for c in pctl if c is not None]
        ok_p = prv is not None and len(pctl) >= 2
        a = lp[i + H] - lp[i - 1]
        rows.append(dict(kind=e.kind, t0=t0, n_ctl=len(ctl), placebo=ok_p,
                         absmove_full=abs(a), **{f"absmove_after_{d}": abs(lp[i + H] - lp[i + d]) for d in GRID}))
        ev_rv.append(rv); ev_ctl.append(np.median(ctl, axis=0))
        pl_rv.append(prv if ok_p else np.full(H, np.nan)); pl_ctl.append(np.median(pctl, axis=0) if ok_p else np.full(H, np.nan))
    E = pd.DataFrame(rows)
    X = np.array(ev_rv) - np.array(ev_ctl)                  # excess RV from t0+d to t0+H, events x delays
    P = np.array(pl_rv) - np.array(pl_ctl)
    return E, X, P


def er(X, sel=None):
    X = X if sel is None else X[sel]
    return X.sum(0) / X[:, 0].sum()


def main():
    OUT.mkdir(exist_ok=True)
    tests = []
    for asset in ("btc", "gold"):
        E, X, P = build(asset)
        dev = (E.t0 >= DEV0).values
        E.to_csv(OUT / f"events_{asset}{SUF}.csv", index=False)
        Xd, Pd = X[dev], P[dev & E.placebo.values]
        n = len(Xd)
        boots = np.array([er(Xd, rng.integers(0, n, n))[GRID] for _ in range(2000)])
        pb = np.array([er(Pd, rng.integers(0, len(Pd), len(Pd)))[GRID] for _ in range(2000)])
        point, ppoint = er(Xd)[GRID], er(Pd)[GRID]
        cur = {k: (pd.Series(np.median(np.c_[E[f"absmove_after_{k}"] / E.absmove_full], axis=1)[dev])) for k in GRID}
        curve = pd.DataFrame(dict(delay_min=GRID, ER=point, lo90=np.quantile(boots, .05, 0), hi90=np.quantile(boots, .95, 0),
                                  placebo_ER=ppoint, placebo_lo90=np.quantile(pb, .05, 0), placebo_hi90=np.quantile(pb, .95, 0),
                                  median_absmove_left=[float(np.median((E[f"absmove_after_{d}"] / E.absmove_full)[dev])) for d in GRID]))
        for kind in ("cpi", "nfp", "fomc"):
            m = (E.kind == kind).values[dev]
            curve[f"ER_{kind}"] = er(Xd[m])[GRID] if m.sum() else np.nan
        curve.insert(0, "n_events", n)
        curve.to_csv(OUT / f"er_curve_{asset}{SUF}.csv", index=False)
        print(asset, "events", n, "placebo", len(Pd)); print(curve.round(3).to_string(index=False))
        g1, gc = GRID.index(1), GRID.index(CUR[asset])
        diff = boots[:, g1] - boots[:, gc]
        tests.append(dict(id=f"L1-{asset}", stat=point[g1] - point[gc], lo90=np.quantile(diff, .05), p=float((diff <= 0).mean())))
        tests.append(dict(id=f"L2-{asset}", stat=point[gc], lo90=np.quantile(boots[:, gc], .05), p=float((boots[:, gc] <= 0).mean())))
        walk_forward(asset, E, X)
    T = pd.DataFrame(tests).sort_values("p").reset_index(drop=True)
    m = len(T); T["holm_p"] = np.minimum(1, np.maximum.accumulate([(m - i) * p for i, p in enumerate(T.p)]))
    T["pass"] = (T.lo90 > 0) & (T.holm_p < 0.05)
    T.to_csv(OUT / f"tests{SUF}.csv", index=False); print(T.to_string(index=False))


def walk_forward(asset, E, X):
    """Part 3. Curves fitted on events whose 24 h window ended before the decision moment; frozen = fixed early window."""
    t_end = E.t0 + pd.Timedelta(minutes=H)
    fz = (t_end <= FROZEN_END[asset]).values
    frozen = er(X[fz]) if fz.sum() >= 12 else None
    cur_rows = []
    years = range(2020, 2026)
    for y in years:
        cut = pd.Timestamp(f"{y}-01-01", tz="UTC")
        tr, te = (t_end < cut).values, ((E.t0 >= cut) & (E.t0 < pd.Timestamp(f"{y + 1}-01-01", tz="UTC"))).values
        fit = er(X[tr])[GRID] if tr.sum() >= 12 else [np.nan] * len(GRID)
        real = er(X[te])[GRID] if te.sum() >= 3 else [np.nan] * len(GRID)
        for d, f, r, fr in zip(GRID, fit, real, (frozen[GRID] if frozen is not None else [np.nan] * len(GRID))):
            cur_rows.append(dict(year=y, delay_min=d, n_train=int(tr.sum()), n_test=int(te.sum()), er_walkfwd=f, er_frozen=fr, er_realised=r))
    C = pd.DataFrame(cur_rows); C.to_csv(OUT / f"curve_{asset}{SUF}.csv", index=False)
    ok = C.dropna(subset=["er_walkfwd", "er_realised"])
    mae = (ok.er_walkfwd - ok.er_realised).abs().mean(); base = ok.er_realised.abs().mean()
    okf = C.dropna(subset=["er_frozen", "er_realised"])
    maef = (okf.er_frozen - okf.er_realised).abs().mean() if len(okf) else np.nan
    pd.DataFrame([dict(asset=asset, mae_walkfwd=mae, mae_frozen=maef, mae_nothing_left=base, years=ok.year.nunique(),
                       L3_pass=bool(mae < 0.10 and mae < base))]).to_csv(OUT / f"L3_{asset}{SUF}.csv", index=False)
    print(asset, "L3 MAE walk-forward", round(mae, 3), "frozen", round(maef, 3), "nothing-left", round(base, 3))
    # daily panel file
    days = pd.date_range("2020-01-01", "2025-06-30", freq="D", tz="UTC")
    rows = []
    for t in days:
        prev = E[(E.t0 < t) & (E.t0 >= t - pd.Timedelta(hours=24))]
        known = (t_end <= t).values
        for model, curve, ins in (("lat_er", er(X[known]) if known.sum() >= 12 else None, 0),
                                  ("lat_er_frozen", frozen, int(t <= FROZEN_END[asset]))):
            r = dict(date=t.strftime("%Y-%m-%d"), model=model, event_id="", hours_since_release=np.nan, done_frac=np.nan, insample=ins)
            if len(prev):
                e = prev.iloc[-1]
                mins = int((t - e.t0) / pd.Timedelta("1min"))
                r.update(event_id=f"{e.kind}_{e.t0:%Y%m%d%H%M}", hours_since_release=round(mins / 60, 2),
                         done_frac=round(1 - curve[min(mins, H - 1)], 4) if curve is not None else np.nan)
            rows.append(r)
    pd.DataFrame(rows).to_csv(OUT / f"forecasts_{asset}{SUF}.csv", index=False)


if __name__ == "__main__":
    main()
