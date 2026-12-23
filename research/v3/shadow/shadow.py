#!/usr/bin/env python3
"""Forward shadow tests SH-1 (reader veto) and SH-2 (U3-ML Bitcoin). Rules: research/v3/shadow/FORWARD_SHADOW_PREREG.md.

PAPER ONLY: computes and logs daily target exposures; no portfolio, no orders, no change to main or any live system.

  python3 research/v3/shadow/shadow.py freeze     # once at launch: fit frozen model -> frozen_model.json (+ parity check)
  python3 research/v3/shadow/shadow.py run        # daily: append new decision rows to log/decisions.csv
  python3 research/v3/shadow/shadow.py evaluate   # outcomes from prices -> out/evaluation.json (descriptive until 52 weeks)

Fresh data are fetched into a scratch PIT store (never the repo store) with the repo's own fetchers (pit.py), and the
panel is built by sim.Data on the same 00:00 UTC clock as the research. The holdout window is never scored and no model
row from 2025-07-01..2026-12-21 is ever used for fitting.
"""
import os, sys, csv, json, math, hashlib, subprocess, tempfile, datetime as dt, urllib.request
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in ("research/timemachine", "research/timemachine/data", "research/v2/p1", "research/v2/p2", "research/v3/unified"):
    sys.path.insert(0, os.path.join(ROOT, p))
import pit  # noqa: E402

UTC = dt.timezone.utc
START = dt.date(2026, 12, 22)                       # first forward decision day (00:00 UTC)
DEV_END = dt.date(2025, 6, 30)
GAP = (dt.date(2025, 7, 1), dt.date(2026, 12, 21))  # holdout + gap: never used for fitting or scoring
READER_FREEZE = "2026-12-21T07:58:00+00:00"
READER_REF = "origin/claude/project-thread-gk1a1j"
READER_PATH = "research/v2/reader/r2/shadow/reader_feed.csv"
LOG = os.path.join(HERE, "log", "decisions.csv")
if os.environ.get("SHADOW_TEST_START"):  # dry-run only: never used by the scheduled run
    START, LOG = dt.date.fromisoformat(os.environ["SHADOW_TEST_START"]), "/tmp/shadow_test_decisions.csv"
MODEL = os.path.join(HERE, "frozen_model.json")
OUT = os.path.join(HERE, "out")
FIELDS = ["date", "strategy", "asset", "target_w", "base_w", "prob", "veto_events", "backfilled", "run_at", "rules_hash"]


def rules_hash():
    h = hashlib.sha256()
    for f in ("shadow.py", "FORWARD_SHADOW_PREREG.md"):
        h.update(open(os.path.join(HERE, f), "rb").read())
    for f in ("research/v3/unified/u3.py", "research/timemachine/sim.py", "research/v2/p1/shock.py"):
        h.update(open(os.path.join(ROOT, f), "rb").read())
    return h.hexdigest()[:16]


# ---------------------------------------------------------------- data
def fresh_store():
    """Fetch every series the panel needs into a scratch store and point pit at it."""
    d = os.environ.get("SHADOW_STORE") or tempfile.mkdtemp(prefix="shadow_store_")
    pit.STORE = d
    if not os.path.exists(os.path.join(d, "y_btc.csv.gz")):
        for name, tk, desc in (("y_btc", "BTC-USD", "Bitcoin"), ("y_gold_fut", "GC=F", "gold futures"), ("y_spy", "SPY", "S&P 500 ETF"),
                               ("y_vix", "^VIX", "VIX"), ("y_dxy", "DX-Y.NYB", "dollar index"), ("y_tnx", "^TNX", "10y yield"),
                               ("y_spx", "^GSPC", "S&P 500 index")):
            pit.fetch_yahoo(name, tk, desc)
        pit.fetch_fred("f_dfii10", "DFII10")
        pit.fetch_fred("f_dgs2", "DGS2")
        pit.fetch_cot_gold()
    return d


def kalshi_events():
    """{NY date: set(types)} for CPI, payrolls (market close times) and FOMC (strike dates) from Kalshi."""
    from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York")
    out = {}
    for series, typ in (("KXCPI", "CPI"), ("KXPAYROLLS", "NFP"), ("KXFEDDECISION", "FOMC")):
        url = f"https://api.elections.kalshi.com/trade-api/v2/events?series_ticker={series}&limit=200&with_nested_markets=true"
        j = json.loads(pit.get(url))
        for e in j.get("events", []):
            t = e.get("strike_date") if typ == "FOMC" else ((e.get("markets") or [{}])[0].get("close_time"))
            if not t:
                continue
            ts = dt.datetime.fromisoformat(t.replace("Z", "+00:00"))
            if typ != "FOMC":
                ts += dt.timedelta(minutes=1)  # markets close at 08:29 ET, release 08:30 ET
            out.setdefault(ts.astimezone(ny).date(), set()).add(typ)
    return out


def all_events():
    """Store calendars up to DEV_END (as used in research) + Kalshi afterwards."""
    import common as C
    store = pit.STORE
    pit.STORE = os.path.join(ROOT, "research", "timemachine", "data", "store")
    try:
        ev = {d: set(v) for d, v in C.event_days().items() if d <= DEV_END}
    finally:
        pit.STORE = store
    for d, v in kalshi_events().items():
        if d > DEV_END:
            ev.setdefault(d, set()).update(v)
    return ev


def shock_rows(ev):
    """[{date, cls}] for event days: 2y-yield change (bp) x S&P 500 log change on the event date (shock.classify)."""
    import shock as S
    spx = {r["t"][:10]: r["close"] for r in pit.series("y_spx") if r.get("close")}
    y2 = {r["t"][:10]: r["value"] for r in pit.series("f_dgs2") if r.get("value") is not None}
    ks, ky = sorted(spx), sorted(y2)

    def chg(m, keys, d, log):
        k = d.isoformat()
        if k not in m:
            return None
        i = keys.index(k)
        if i == 0:
            return None
        a, b = m[keys[i - 1]], m[k]
        return math.log(b / a) if log else b - a
    rows = []
    for d in sorted(ev):
        if d < dt.date(2015, 1, 1):
            continue
        dy2, rs = chg(y2, ky, d, False), chg(spx, ks, d, True)
        rows.append(dict(date=d, cls=S.classify(None if dy2 is None else dy2 * 100, rs)))
    return rows


def range_har_panel(D):
    """Range-HAR vol on the panel: walk-forward up to DEV_END, then coefficients frozen at DEV_END."""
    import vol as V
    rows = [r for r in pit.series("y_btc") if r.get("close") and r.get("high") and r.get("low")]
    days = [dt.date.fromisoformat(r["t"][:10]) for r in rows]
    c = np.array([r["close"] for r in rows]); h = np.array([r["high"] for r in rows]); l = np.array([r["low"] for r in rows])
    r_ = np.r_[np.nan, np.diff(np.log(c))]
    with np.errstate(divide="ignore", invalid="ignore"):
        pk = np.sqrt(np.log(h / l) ** 2 / (4 * math.log(2)))
    pk[~np.isfinite(pk) | (pk <= 0)] = np.nan
    y = np.abs(r_)
    X = V.har_design(pk)
    ok = np.isfinite(X).all(1)
    ndev = sum(1 for d in days if d <= DEV_END)
    f = np.full(len(y), np.nan)
    f[:ndev] = V.walk_forward(X[:ndev], y[:ndev], ok[:ndev])
    Z = np.c_[np.ones(len(y)), X]
    tr = [s for s in range(ndev - 1) if ok[s] and ok[s + 1] and np.isfinite(y[s + 1])]
    b = np.linalg.lstsq(Z[tr], y[np.array(tr) + 1], rcond=None)[0]
    for t in range(ndev - 1, len(y) - 1):
        if ok[t]:
            f[t + 1] = Z[t] @ b
    nxt = {}
    for k in range(len(days) - 1):  # forecast for the session after close k, made at close k
        if np.isfinite(f[k + 1]):
            nxt[days[k].isoformat()] = math.sqrt(max(f[k + 1], 1e-4) ** 2 * math.pi / 2 * 365)
    if days and np.isfinite(Z[-1]).all():  # after the latest close: the next (not yet closed) session
        nxt[days[-1].isoformat()] = math.sqrt(max(float(Z[-1] @ b), 1e-4) ** 2 * math.pi / 2 * 365)
    out = np.array([nxt.get(cd, np.nan) if cd else np.nan for cd in D.close_date])
    return out, [round(float(v), 6) for v in b]


def build(asset, end):
    import sim
    return sim.Data(asset, start="2014-09-18" if asset == "btc" else "2014-01-01", end=end.isoformat(), holdout=True)


def reader_events():
    """Reader feed rows (forward only: detected after the R2 freeze)."""
    try:
        subprocess.run(["git", "-C", ROOT, "fetch", "-q", "origin", READER_REF.split("/", 1)[1]], check=False, timeout=120)
        txt = subprocess.run(["git", "-C", ROOT, "show", f"{READER_REF}:{READER_PATH}"], capture_output=True, text=True, timeout=60)
        if txt.returncode != 0:
            return [], "feed missing"
        rows = list(csv.DictReader(txt.stdout.splitlines()))
    except Exception as e:  # noqa: BLE001
        return [], f"feed error {e}"
    fz = dt.datetime.fromisoformat(READER_FREEZE)
    out = []
    for r in rows:
        try:
            det = dt.datetime.fromisoformat(r["detected"].replace("Z", "+00:00"))
        except Exception:  # noqa: BLE001
            continue
        if det > fz:
            out.append(dict(detected=det, asset="btc" if r["asset"].lower().startswith("bit") else "gold",
                            call=int(float(r.get("call") or 0)), id=r.get("id")))
    return out, f"{len(rows)} rows, {len(out)} forward"


# ---------------------------------------------------------------- model
def features_and_labels(D, hvol, ev, rows):
    import u3, common as C, shock as S, sim
    C.event_days, S.build_events = (lambda: ev), (lambda a: rows)
    ids, X = u3.ml_features(D, hvol)
    base = u3.base_signal(D)
    idx = np.flatnonzero(D.decide)
    c_rt = 2 * (D.cfg["fee"] + D.cfg["slip"])
    f21 = u3.fwd_returns(D, 21)
    y = np.where(np.isnan(f21), np.nan, (f21 - c_rt > 0).astype(float))
    known = np.full(len(D.days), 10 ** 9)
    for m in range(len(idx) - 21):
        known[idx[m]] = idx[m + 21]
    return ids, X, base, y, known


def fit(X, y, rows):
    import common as C
    mu, sd = X[rows].mean(0), X[rows].std(0)
    sd[sd == 0] = 1
    w = C.logistic_fit((X[rows] - mu) / sd, y[rows], C=1.0)
    return dict(w=[float(v) for v in w], mu=[float(v) for v in mu], sd=[float(v) for v in sd], n=int(len(rows)))


def predict(m, x):
    import common as C
    return float(C.logistic_predict(np.array(m["w"]), ((x - np.array(m["mu"])) / np.array(m["sd"]))[None, :])[0])


def eligible(D, X, base, y, known, by_idx):
    ok = np.isfinite(X).all(1) & D.decide & (base > 0) & np.isfinite(y) & (known <= by_idx)
    gap = np.array([GAP[0] <= d <= GAP[1] for d in D.days])
    i_dev = max(i for i, d in enumerate(D.days) if d <= DEV_END)
    late = np.array([d <= DEV_END for d in D.days]) & (known > i_dev)  # amendment 23 Dec 2026: outcome falls in the holdout
    return np.flatnonzero(ok & ~gap & ~late)


def prepare(end):
    fresh_store()
    D = build("btc", end)
    hvol, b = range_har_panel(D)
    ev = all_events()
    rows = shock_rows(ev)
    ids, X, base, y, known = features_and_labels(D, hvol, ev, rows)
    return D, hvol, b, ev, rows, ids, X, base, y, known


def cmd_freeze():
    end = dt.datetime.now(UTC).date()
    D, hvol, b, ev, rows, ids, X, base, y, known = prepare(end)
    i_dev = max(i for i, d in enumerate(D.days) if d <= DEV_END)
    tr = eligible(D, X, base, y, known, i_dev)
    m = fit(X, y, tr)
    # parity: research-store features on the dev period vs freshly fetched features
    import sim, u3, phase2
    pit.STORE = os.path.join(ROOT, "research", "timemachine", "data", "store")
    D0 = sim.Data("btc")
    import importlib, common as C, shock as S
    importlib.reload(C); importlib.reload(S)
    hmap, sess = phase2.v2_session_variance("btc", ["V2"])
    ids0, X0 = u3.ml_features(D0, phase2.panel_vol(D0, "btc", hmap, sess))
    j = {d: i for i, d in enumerate(D.days)}
    dev = [(i, j[d]) for i, d in enumerate(D0.days) if d >= dt.date(2020, 1, 1) and d in j]
    par = {}
    for k, f in enumerate(ids0):
        a = np.array([X0[i, k] for i, _ in dev]); bb = np.array([X[q, k] for _, q in dev])
        okp = np.isfinite(a) & np.isfinite(bb)
        par[f] = dict(n=int(okp.sum()), corr=round(float(np.corrcoef(a[okp], bb[okp])[0, 1]), 4) if okp.sum() > 10 and a[okp].std() > 0 and bb[okp].std() > 0 else None,
                      mean_abs_diff=round(float(np.abs(a[okp] - bb[okp]).mean()), 5) if okp.sum() else None)
    out = dict(created=dt.datetime.now(UTC).isoformat(timespec="seconds"), features=ids, har_coef_frozen=b, model=m,
               train_rows_known_by=str(DEV_END), parity_dev_2020_2025=par, rules_hash=rules_hash())
    json.dump(out, open(MODEL, "w"), indent=1)
    print(json.dumps(dict(n=m["n"], coef=dict(zip(["intercept"] + ids, [round(v, 3) for v in m["w"]])), parity=par), indent=1))


def cmd_run():
    now = dt.datetime.now(UTC)
    today = now.date()
    model = json.load(open(MODEL))
    rh = rules_hash()
    if rh != model["rules_hash"]:
        print(f"RULES CHANGED: hash {rh} != frozen {model['rules_hash']}. Shadow halted (prereg section 4).")
        sys.exit(2)
    done = set()
    if os.path.exists(LOG):
        done = {(r["date"], r["strategy"]) for r in csv.DictReader(open(LOG))}
    D, hvol, b, ev, rows, ids, X, base, y, known = prepare(today)
    assert ids == model["features"], "feature list changed"
    import sim
    size_b = np.nan_to_num(sim.vol_scale(D, 0.40))
    Dg = build("gold", today)
    import u3
    base_g = u3.base_signal(Dg) * np.nan_to_num(sim.vol_scale(Dg, 0.12))
    jg = {d: i for i, d in enumerate(Dg.days)}
    rev, feed_note = reader_events()
    # learning twin: monthly refits on eligible rows known by each refit day (dev + forward only)
    mll, cur_key = None, None
    new = []
    for i, d in enumerate(D.days):
        if d < START or d > today or not D.decide[i]:
            continue
        key = (d.year, d.month)
        if key != cur_key:
            cur_key = key
            tr = eligible(D, X, base, y, known, i)
            mll = fit(X, y, tr) if len(tr) >= 400 else None
        t = dt.datetime.combine(d, dt.time(0, 0), UTC)
        cb = float(base[i] * size_b[i])
        okx = bool(np.isfinite(X[i]).all())
        p = predict(model["model"], X[i]) if base[i] > 0 and okx else None
        pl = predict(mll, X[i]) if (mll and base[i] > 0 and okx) else None
        veto_b = [e["id"] for e in rev if e["asset"] == "btc" and e["call"] == -1 and t - dt.timedelta(hours=24) < e["detected"] <= t]
        veto_g = [e["id"] for e in rev if e["asset"] == "gold" and e["call"] == -1 and t - dt.timedelta(hours=24) < e["detected"] <= t]
        cg = float(base_g[jg[d]]) if d in jg else 0.0
        bf = int(d < today)
        recs = [("C_btc", "btc", cb, cb, None, []),
                ("R_btc", "btc", 0.0 if veto_b else cb, cb, None, veto_b),
                ("ML_btc", "btc", cb if (p is None and base[i] > 0 and not okx) else (cb if p is not None and p >= 0.5 else 0.0), cb, p, []),
                ("MLL_btc", "btc", cb if (pl is not None and pl >= 0.5) or (pl is None and base[i] > 0) else 0.0, cb, pl, []),
                ("C_gold", "gold", cg, cg, None, []),
                ("R_gold", "gold", 0.0 if veto_g else cg, cg, None, veto_g)]
        for s, a, w, bw, pr, vv in recs:
            if (d.isoformat(), s) in done:
                continue
            new.append(dict(date=d.isoformat(), strategy=s, asset=a, target_w=round(w, 6), base_w=round(bw, 6),
                            prob="" if pr is None else round(pr, 4), veto_events=";".join(vv), backfilled=bf,
                            run_at=now.isoformat(timespec="seconds"), rules_hash=rh))
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    first = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        if first:
            w.writeheader()
        w.writerows(new)
    print(f"reader feed: {feed_note}; appended {len(new)} rows")
    for r in new:
        print(f"  {r['date']} {r['strategy']:8s} w={r['target_w']:.3f} base={r['base_w']:.3f} p={r['prob']} veto={r['veto_events'] or '-'}{' (backfilled)' if r['backfilled'] else ''}")


def cmd_evaluate():
    """Descriptive until the 52-week verdict; uses only logged target weights and fresh prices."""
    import sim, common as C
    if not os.path.exists(LOG):
        print("no decisions yet"); return
    log = list(csv.DictReader(open(LOG)))
    today = dt.datetime.now(UTC).date()
    fresh_store()
    res = {}
    for asset in ("btc", "gold"):
        D = build(asset, today)
        j = {d.isoformat(): i for i, d in enumerate(D.days)}
        nets = {}
        for s in sorted({r["strategy"] for r in log if r["asset"] == asset}):
            w = np.zeros(len(D.days))
            for r in log:
                if r["strategy"] == s and r["date"] in j:
                    w[j[r["date"]]] = float(r["target_w"])
            # hold the logged weight on panel days without a decision row (weekends for gold)
            last = 0.0
            for i, d in enumerate(D.days):
                if d < START:
                    continue
                if D.days[i].isoformat() in {r["date"] for r in log if r["strategy"] == s}:
                    last = w[i]
                w[i] = last
            r_ = sim.run(D, w, s, band=0.1)
            i0 = j.get(START.isoformat())
            if i0 is None:
                continue
            ok = r_["valid"][i0:]
            nets[s] = r_["net"][i0:][ok]
        out = {}
        for s, x in nets.items():
            eq = np.cumprod(1 + x) if len(x) else np.array([1.0])
            out[s] = dict(days=int(len(x)), total_pct=round((eq[-1] - 1) * 100, 2),
                          maxdd_pct=round(float((eq / np.maximum.accumulate(eq) - 1).min()) * 100, 2) if len(x) else 0.0)
        for a_, b_ in (("R", "C"), ("ML", "C"), ("MLL", "ML")):
            ka, kb = f"{a_}_{asset}", f"{b_}_{asset}"
            if ka in nets and kb in nets and len(nets[ka]) >= 20:
                n = min(len(nets[ka]), len(nets[kb]))
                p, m, ci = C.block_boot_p(nets[ka][:n] - nets[kb][:n], 10, seed=20261224, nb=2000)
                out[f"{ka}-{kb}"] = dict(n=n, mean_ann_pct=round(m * 365 * 100, 2), ci90_ann_pct=[round(v * 365 * 100, 2) for v in ci], p_one_sided=round(p, 4))
        out["veto_days"] = len({r["date"] for r in log if r["strategy"] == f"R_{asset}" and r["veto_events"]})
        res[asset] = out
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(as_of=today.isoformat(), descriptive_until="2027-12-21", results=res), open(os.path.join(OUT, "evaluation.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"freeze": cmd_freeze, "run": cmd_run, "evaluate": cmd_evaluate}[sys.argv[1] if len(sys.argv) > 1 else "run"]()
