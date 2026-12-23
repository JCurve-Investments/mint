#!/usr/bin/env python3
"""FWD-VOL: does the 1-day option price improve MINT's next-24h Bitcoin volatility forecast? Rules: FWD_VOL_PREREG.md.
  fwdvol.py fit TRADES_DIR   fit once on data before 2025-07-01 -> params.json (refuses to overwrite)
  fwdvol.py run              log forecasts from new 00:xx UTC snapshots, settle finished days, check the rules hash
Paper research only. Snapshots are read from the ANT-1 collector's branch; this program collects none and trades nothing."""
import csv, datetime as dt, glob, gzip, hashlib, json, math, os, re, subprocess, sys, time, urllib.request
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); UTC = dt.timezone.utc
PARAMS, LAUNCH, LOG = HERE + "/params.json", HERE + "/launch.json", HERE + "/log/forecasts.csv"
SNAP_REF, SNAP_DIR = "origin/claude/project-thread-egg5ej", "research/hybrid/anticipation/forward"
HOLD, FIRST, N_VERDICT = dt.date(2025, 7, 1), dt.date(2026, 12, 24), 120
MODELS = ("mint", "mint_option", "mint_weekend", "option_only")
COLS = ["date", "snapshot", "logged_at", "iv1d", "n_iv", "var_range_har", *MODELS, "rv", "settled_at"]
MIN5 = 300_000


def ms(d, h=0):
    return int(dt.datetime(d.year, d.month, d.day, h, tzinfo=UTC).timestamp() * 1000)


def candles(a, b, res=5):
    """Deribit BTC perpetual candles with open time in [a, b) ms -> array [t, high, low, close]."""
    out, step = [], 4000 * res * 60_000
    while a < b:
        e = min(a + step, b) - 1
        u = f"https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name=BTC-PERPETUAL&start_timestamp={a}&end_timestamp={e}&resolution={res}"
        for k in range(5):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))["result"]; break
            except Exception:
                if k == 4: raise
                time.sleep(3 * (k + 1))
        out += [q for q in zip(r["ticks"], r["high"], r["low"], r["close"]) if a <= q[0] <= e]; a = e + 1
    return np.array(out, float).reshape(-1, 4)


def realised(c, d):
    """Sum of squared 5-min log returns, 01:00 UTC on day d to 01:00 UTC on d+1. None if over 2% of candles are missing."""
    a, b = ms(d, 1), ms(d + dt.timedelta(1), 1); x = c[(c[:, 0] >= a - MIN5) & (c[:, 0] < b)]
    return float((np.diff(np.log(x[:, 3])) ** 2).sum()) if len(x) >= 283 and x[0, 0] == a - MIN5 and x[-1, 0] == b - MIN5 else None


def pk_days(c, days):
    """Square root of the Parkinson variance for each UTC day."""
    out = []
    for d in days:
        x = c[(c[:, 0] >= ms(d)) & (c[:, 0] < ms(d + dt.timedelta(1)))]
        out.append(math.sqrt(math.log(x[:, 1].max() / x[:, 2].min()) ** 2 / (4 * math.log(2))) if len(x) >= 283 else np.nan)
    return np.array(out)


def range_har(b, s):
    """MINT's nominated BTC model (V2 range-HAR): s = the last 22 daily range vols, newest last. Daily variance."""
    if not np.isfinite(s).all() or len(s) != 22: return None
    return max(b[0] + b[1] * s[-1] + b[2] * s[-5:].mean() + b[3] * s.mean(), 1e-4) ** 2 * math.pi / 2


def design(name, iv, m, d):
    """iv annualised, m daily variance. The 01:00-01:00 window of day d is a weekend window when d is Saturday or Sunday."""
    li, lm, we = 2 * np.log(iv) - math.log(365), np.log(m), float(d.weekday() >= 5)
    return dict(mint=[1, lm], mint_option=[1, lm, li], mint_weekend=[1, lm, we], option_only=[1, li])[name]


def fit_one(X, y):
    b = np.linalg.lstsq(X, np.log(y), rcond=None)[0]; return [*map(float, b)], float(np.mean(y / np.exp(X @ b)))


def predict(p, x):
    return float(p["k"] * math.exp(np.dot(p["b"], x)))


def ql(h, y):
    return np.log(h) + y / h


def boot_p(x, b=5, n=10000):
    x = np.asarray(x, float); g = np.random.default_rng(20261223); m = x.mean(); N = len(x)
    s = x[(g.integers(0, N, (n, N // b + 1))[:, :, None] + np.arange(b)).reshape(n, -1)[:, :N] % N].mean(1)
    return dict(n=N, gain=float(m), p=float((1 + (s - m >= m).sum()) / (n + 1)), ci90=[float(q) for q in np.percentile(s, [5, 95])], without_best3=float(np.sort(x)[:-3].sum() / N))


# ---------------------------------------------------------------- fit (once, old data only)
def fit(trades):
    if os.path.exists(PARAMS): sys.exit("params.json exists: rules are fixed")
    import pandas as pd
    y = pd.read_csv(HERE + "/../../timemachine/data/store/y_btc.csv.gz"); y.index = pd.to_datetime(y.t.str[:10]); y = y[y.index < pd.Timestamp(HOLD)]
    s = np.sqrt(np.log(y.high / y.low) ** 2 / (4 * math.log(2))); s[s <= 0] = np.nan; r = np.log(y.close).diff().abs()
    Z = pd.DataFrame(dict(c=1.0, d=s, w=s.rolling(5).mean(), m=s.rolling(22).mean())); ok = Z.notna().all(axis=1) & r.shift(-1).notna()
    har = np.linalg.lstsq(Z[ok].to_numpy(), r.shift(-1)[ok].to_numpy(), rcond=None)[0]
    d0, d1 = dt.date(2024, 11, 21), dt.date(2025, 6, 29); days = [d0 + dt.timedelta(i) for i in range((d1 - d0).days + 1)]
    c = candles(ms(d0 - dt.timedelta(23)), ms(dt.date(2025, 6, 30), 1)); alld = [d0 + dt.timedelta(i) for i in range(-23, len(days))]; pk = pk_days(c, alld)
    rows = []
    for i, d in enumerate(days):
        x = pd.read_parquet(f"{trades}/{d}.parquet"); x = x[x.timestamp < ms(d, 1)]; q = x.instrument_name.str.extract(r"^BTC-(\d+[A-Z]+\d+)-(\d+)-")
        e = pd.to_datetime(q[0], format="%d%b%y"); x = x[(e == pd.Timestamp(d + dt.timedelta(1))) & ((q[1].astype(float) / x.index_price - 1).abs() < .01)]
        m, rv = range_har(har, pk[i + 1:i + 23]), realised(c, d)
        if len(x) and m and rv: rows.append((d, float(x.iv.median()) / 100, m, rv))
    Y = np.array([q[3] for q in rows]); P, out = {}, {}
    X = {n: np.array([design(n, q[1], q[2], q[0]) for q in rows], float) for n in MODELS}
    for n in MODELS: P[n] = dict(zip(("b", "k"), fit_one(X[n], Y)))
    H = {n: np.full(len(Y), np.nan) for n in MODELS}  # expanding window, refit daily after 60 days: a fair look at the likely effect size
    for t in range(60, len(Y)):
        for n in MODELS:
            b, k = fit_one(X[n][:t], Y[:t]); H[n][t] = k * math.exp(X[n][t] @ b)
    for a, b in (("mint", "mint_option"), ("mint", "mint_weekend"), ("mint_weekend", "mint_option"), ("option_only", "mint_option")):
        g = (ql(H[a], Y) - ql(H[b], Y))[60:]; out[f"{b}_over_{a}"] = boot_p(g) | dict(sd=float(g.std()))
    json.dump(dict(fitted_on=[str(rows[0][0]), str(rows[-1][0])], n=len(rows), range_har=[*map(float, har)], models=P, dev_expanding=out), open(PARAMS, "w"), indent=1)
    print(open(PARAMS).read())


# ---------------------------------------------------------------- forward
def rules_hash():
    return hashlib.sha256(b"".join(open(f"{HERE}/{f}", "rb").read() for f in ("fwdvol.py", "FWD_VOL_PREREG.md", "params.json"))).hexdigest()[:16]


def git(*a):
    return subprocess.run(["git", "-C", HERE, *a], capture_output=True, check=True).stdout


def read_iv(raw, d):
    """Median mark volatility of options expiring at 08:00 UTC on d+1 with strikes within 1% of the index."""
    s = json.loads(gzip.decompress(raw)); at = dt.datetime.fromisoformat(s["collected_at"]); S = s["data"]["index"]["index_price"]
    tag = f"BTC-{(d + dt.timedelta(1)).day}{(d + dt.timedelta(1)).strftime('%b%y').upper()}-"
    v = [o["mark_iv"] for o in s["data"]["options"] if o["instrument_name"].startswith(tag) and abs(float(o["instrument_name"].split("-")[2]) / S - 1) < .01 and o.get("mark_iv")]
    return at, (float(np.median(v)) / 100 if v else None), len(v)


def make(p, d, iv, c):
    m = range_har(p["range_har"], pk_days(c, [d - dt.timedelta(i) for i in range(22, 0, -1)]))
    return None if m is None else (m, {n: predict(p["models"][n], design(n, iv, m, d)) for n in MODELS})


def run(now=None):
    h = rules_hash(); now = now or dt.datetime.now(UTC)
    if not os.path.exists(LAUNCH): sys.exit("not launched")
    if json.load(open(LAUNCH))["rules_hash"] != h: sys.exit(f"HALT: rules hash changed ({h}); nothing logged")
    p = json.load(open(PARAMS)); rows = list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []; have = {r["date"] for r in rows}; notes = []
    names = git("ls-tree", "-r", "--name-only", "--full-tree", SNAP_REF, SNAP_DIR).decode().split(); d = FIRST
    while d <= now.date():
        f = sorted(n for n in names if re.search(rf"/{d}/deribit_00\d\dZ", n))
        if str(d) not in have and f:
            at, iv, n = read_iv(git("show", f"{SNAP_REF}:{f[0]}"), d)
            if at.date() != d or at.hour != 0 or not iv: notes.append(f"{d} void: snapshot {at:%H:%M}, {n} options")
            else:
                q = make(p, d, iv, candles(ms(d - dt.timedelta(22)), ms(d)))
                if q is None: notes.append(f"{d} void: missing price history")
                else: rows.append(dict(date=d, snapshot=at.strftime("%FT%H:%MZ"), logged_at=now.strftime("%FT%H:%MZ"), iv1d=f"{iv:.4f}", n_iv=n, var_range_har=f"{q[0]:.6e}", **{k: f"{v:.6e}" for k, v in q[1].items()}, rv="", settled_at=""))
        elif str(d) not in have: notes.append(f"{d} no 00:xx snapshot")
        d += dt.timedelta(1)
    for r in rows:
        e = dt.date.fromisoformat(str(r["date"]))
        if not r["rv"] and now >= dt.datetime(e.year, e.month, e.day, 1, 10, tzinfo=UTC) + dt.timedelta(1):
            v = realised(candles(ms(e, 0), ms(e + dt.timedelta(1), 1)), e)
            if v: r["rv"], r["settled_at"] = f"{v:.6e}", now.strftime("%FT%H:%MZ")
            else: notes.append(f"{e} not settled: candles missing")
    rows.sort(key=lambda r: str(r["date"])); os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "w", newline="") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows)
    s = [r for r in rows if r["rv"]]; print(f"rules {h} | forecasts {len(rows)} | scored {len(s)}/{N_VERDICT}"); print("\n".join(notes))
    if len(s) >= N_VERDICT:
        s = s[:N_VERDICT]; Y = np.array([float(r["rv"]) for r in s]); Q = {n: ql(np.array([float(r[n]) for r in s]), Y) for n in MODELS}
        v = {f"{b}_over_{a}": boot_p(Q[a] - Q[b]) for a, b in (("mint", "mint_option"), ("mint", "mint_weekend"), ("mint_weekend", "mint_option"))}
        k = v["mint_option_over_mint"]; v["PASS"] = bool(k["p"] < .05 and k["without_best3"] > 0)
        json.dump(v, open(HERE + "/log/verdict.json", "w"), indent=1); print("VERDICT", json.dumps(v))


if __name__ == "__main__":
    {"fit": lambda: fit(sys.argv[2]), "run": run}[sys.argv[1]]()
