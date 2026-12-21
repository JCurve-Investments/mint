#!/usr/bin/env python3
"""FWD-BRK forward tests (FWD_BRK_PREREG.md): FWD-RANGE, FWD-LEARN and the MON early-verdict monitor. Paper only.

  python3 research/breakthrough/forward/brk_fwd.py launch      # once, before the first decision (needs $BDATA for the null check)
  python3 research/breakthrough/forward/brk_fwd.py run         # daily: fetch closes, log forecasts, score, monitor
  python3 research/breakthrough/forward/brk_fwd.py evaluate    # test statistics (descriptive before each verdict date)
  python3 research/breakthrough/forward/brk_fwd.py selftest    # synthetic data only (never real dates)
"""
import csv, datetime as dt, hashlib, json, math, os, subprocess, sys, urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DATA, LOG = os.path.join(HERE, "data"), os.path.join(HERE, "log")
UTC = dt.timezone.utc

RULES = {
    "version": "FWD-BRK-1",
    "first_decision": "2026-12-22",
    "learn_verdict": "2027-12-21",
    "range_n": 120, "range_early_n": 60,
    "assets": {"btc": "BTC-USD", "gold": "GC=F"},
    "ewma": {"half_life": 20, "window": 250, "init": 20},
    "mint": {"lookback": 30, "lo": 0.6, "hi": 1.4},
    "z": {"abs50": [0.3186, 1.1503], "s90": 1.6449},
    "learn": {"grid": [5, 10, 20, 40, 80], "min_days": 30, "shrink": 60, "default": 20},
    "monitor": {"alpha": 0.05, "n_star": 365, "cost_side": 0.000875, "min_nonzero": 20},
    "boot": {"block": 10, "reps": 5000, "seed": 20271221},
    "sources": {
        "carry": ["claude/project-thread-ee9zkn", "research/hybrid/carry/forward/log/daily.csv"],
        "hyb": ["claude/project-thread-evowtm", "research/hybrid/forward/log/journal.csv"],
        "shadow": ["claude/project-thread-evowtm", "research/v3/shadow/log/decisions.csv"],
    },
}


def rules_hash():
    h = hashlib.sha256(json.dumps(RULES, sort_keys=True).encode())
    h.update(open(os.path.join(HERE, "FWD_BRK_PREREG.md"), "rb").read())
    return h.hexdigest()[:16]


# ------------------------------------------------------------------ prices (append-only)
def yahoo(sym):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?range=2y&interval=1d"
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    j = json.loads(urllib.request.urlopen(req, timeout=60).read())["chart"]["result"][0]
    return j["timestamp"], j["indicators"]["quote"][0]["close"]


def bar_date(asset, ts):
    t = dt.datetime.fromtimestamp(ts, UTC)
    if asset == "gold":  # GC=F session date in New York
        t = t - dt.timedelta(hours=5)
    return t.date()


def fetch(now):
    import urllib.parse  # noqa: F401
    os.makedirs(DATA, exist_ok=True)
    today_ny = (now - dt.timedelta(hours=5)).date()
    for a, sym in RULES["assets"].items():
        ts, cl = yahoo(sym)
        lim = now.date() if a == "btc" else today_ny
        rows = {bar_date(a, t).isoformat(): c for t, c in zip(ts, cl) if c is not None and bar_date(a, t) < lim}
        merge_prices(a, rows)


def merge_prices(a, rows):
    os.makedirs(DATA, exist_ok=True)
    p = os.path.join(DATA, f"px_{a}.csv")
    old = {r["date"]: r["close"] for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
    for d, c in rows.items():
        old.setdefault(d, repr(float(c)))  # never overwrite
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "close"])
        for d in sorted(old):
            w.writerow([d, old[d]])


def prices(a):
    p = os.path.join(DATA, f"px_{a}.csv")
    rows = list(csv.DictReader(open(p))) if os.path.exists(p) else []
    return [dt.date.fromisoformat(r["date"]) for r in rows], np.array([float(r["close"]) for r in rows])


# ------------------------------------------------------------------ models
def ewma_sigma(r, hl):
    E = RULES["ewma"]
    x = r[-E["window"]:]
    if len(x) < E["window"]:
        return float("nan")
    lam = 0.5 ** (1 / hl)
    v = float(np.mean(x[:E["init"]] ** 2))
    for q in x:
        v = lam * v + (1 - lam) * q * q
    return math.sqrt(v)


def loss(sig, r):
    return math.log(sig * sig) + r * r / (sig * sig)


def candidates(r_upto):
    return {h: ewma_sigma(r_upto, h) for h in RULES["learn"]["grid"]}


def learner(days, r, i, first):
    """Learner sigma for decision index i (return r[i] is the move into day i; forecast is for r[i+1])."""
    L = RULES["learn"]
    scored = [j for j in range(len(days) - 1) if days[j] >= first and j + 1 <= i]  # decision j, outcome r[j+1] known by i
    h, c = L["default"], 1.0
    if len(scored) >= L["min_days"]:
        tot = {hh: 0.0 for hh in L["grid"]}
        for j in scored:
            cs = candidates(r[:j + 1])
            for hh, s in cs.items():
                tot[hh] += loss(s, r[j + 1])
        h = min(tot, key=lambda k: (tot[k], abs(k - L["default"])))
    if scored:
        z2 = [r[j + 1] ** 2 / ewma_sigma(r[:j + 1], h) ** 2 for j in scored]
        n = len(z2); c = (n * float(np.mean(z2)) + L["shrink"]) / (n + L["shrink"])
    return math.sqrt(c) * ewma_sigma(r[:i + 1], h), h, c


def forecast_row(asset, days, r, i, first):
    Z = RULES["z"]
    out = []
    s = ewma_sigma(r[:i + 1], RULES["ewma"]["half_life"])
    out.append(dict(model="EWMA", sigma=s, lo50=Z["abs50"][0] * s, hi50=Z["abs50"][1] * s, lo90=-Z["s90"] * s, hi90=Z["s90"] * s, h=20, c=1))
    M = RULES["mint"]
    sd = float(np.std(r[i + 1 - M["lookback"]:i + 1]))
    out.append(dict(model="MINT", sigma=sd, lo50=M["lo"] * sd, hi50=M["hi"] * sd, lo90="", hi90="", h="", c=""))
    sl, h, c = learner(days, r, i, first)
    out.append(dict(model="LEARN", sigma=sl, lo50=Z["abs50"][0] * sl, hi50=Z["abs50"][1] * sl, lo90=-Z["s90"] * sl, hi90=Z["s90"] * sl, h=h, c=round(c, 6)))
    return out


FC_FIELDS = ["asset", "date", "model", "sigma", "lo50", "hi50", "lo90", "hi90", "h", "c", "run_at", "rules_hash"]


def log_forecasts(now, rh):
    first = dt.date.fromisoformat(RULES["first_decision"])
    p = os.path.join(LOG, "forecasts.csv")
    done = {(r["asset"], r["date"], r["model"]) for r in csv.DictReader(open(p))} if os.path.exists(p) else set()
    new = []
    for a in RULES["assets"]:
        days, c = prices(a)
        if len(c) < 260:
            continue
        r = np.r_[np.nan, np.diff(np.log(c))]
        for i in range(len(days)):
            if days[i] < first or (a, days[i].isoformat(), "EWMA") in done:
                continue
            for f in forecast_row(a, days, r, i, first):
                f = {k: (round(v, 8) if isinstance(v, float) else v) for k, v in f.items()}
                new.append(dict(asset=a, date=days[i].isoformat(), run_at=now.isoformat(timespec="seconds"), rules_hash=rh, **f))
    os.makedirs(LOG, exist_ok=True)
    hdr = not os.path.exists(p)
    with open(p, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FC_FIELDS)
        if hdr:
            w.writeheader()
        w.writerows(new)
    return new


def scores():
    p = os.path.join(LOG, "forecasts.csv")
    if not os.path.exists(p):
        return []
    px = {a: dict(zip(*prices(a))) for a in RULES["assets"]}
    nxt = {}
    for a in RULES["assets"]:
        days = sorted(px[a]); nxt[a] = {days[k]: days[k + 1] for k in range(len(days) - 1)}
    out = []
    for f in csv.DictReader(open(p)):
        d = dt.date.fromisoformat(f["date"]); a = f["asset"]
        if d not in nxt[a]:
            continue
        r = math.log(px[a][nxt[a][d]] / px[a][d]); s = float(f["sigma"])
        out.append(dict(asset=a, date=f["date"], model=f["model"], r=round(r, 8),
                        hit50=int(float(f["lo50"]) <= abs(r) <= float(f["hi50"])),
                        hit90="" if f["lo90"] == "" else int(float(f["lo90"]) <= r <= float(f["hi90"])),
                        loss=round(loss(s, r), 8) if s > 0 else ""))
    with open(os.path.join(LOG, "scores.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["asset", "date", "model", "r", "hit50", "hit90", "loss"])
        w.writeheader(); w.writerows(out)
    return out


# ------------------------------------------------------------------ monitor
def cs(d, alpha=None, n_star=None):
    M = RULES["monitor"]; alpha = alpha or M["alpha"]; n_star = n_star or M["n_star"]
    d = np.asarray(d, float); n = len(d)
    if n < 2:
        return float("nan"), float("nan"), float("nan")
    m, s = float(d.mean()), float(d.std(ddof=1))
    rho2 = (-2 * math.log(alpha) + math.log(-2 * math.log(alpha) + 1)) / n_star
    half = s * math.sqrt(2 * (n * rho2 + 1) / (n * n * rho2) * math.log(math.sqrt(n * rho2 + 1) / alpha))
    return m, m - half, m + half


def status(lo, hi):
    return "EARLY PASS" if lo > 0 else ("EARLY FAIL" if hi < 0 else "OPEN")


def git_csv(branch, path):
    try:
        subprocess.run(["git", "-C", ROOT, "fetch", "-q", "origin", branch], check=True, timeout=900)
        txt = subprocess.run(["git", "-C", ROOT, "show", f"FETCH_HEAD:{path}"], check=True, capture_output=True, text=True).stdout
        return list(csv.DictReader(txt.splitlines()))
    except Exception as e:  # noqa: BLE001
        print("source unavailable:", branch, path, e)
        return []


def weight_pair_diffs(rows, asset, w_a, w_b):
    """rows: list of (date, wa, wb) sorted; valued on stored closes, cost per side on |dw|."""
    px = dict(zip(*prices(asset)))
    days = sorted(px); cost = RULES["monitor"]["cost_side"]
    out, pa, pb = [], 0.0, 0.0
    for d, wa, wb in rows:
        k = [x for x in days if x <= d]
        if not k:
            continue
        i = days.index(k[-1])
        if i + 1 >= len(days):
            break
        r = px[days[i + 1]] / px[days[i]] - 1
        out.append((wa - wb) * r - cost * (abs(wa - pa) - abs(wb - pb)))
        pa, pb = wa, wb
    return out


def monitor():
    os.makedirs(LOG, exist_ok=True)
    res = {}
    first = RULES["first_decision"]
    S = RULES["sources"]
    car = [r for r in git_csv(*S["carry"]) if r.get("day", r.get("date", "")) >= first]
    for a, b in (("ONEBOOK", "HYBK"), ("C2B", "B0K")):
        d = [float(r[f"{a}_ret"]) - float(r[f"{b}_ret"]) for r in car if r.get(f"{a}_ret") not in (None, "")]
        res[f"FWD-CARRY {a} vs {b}"] = d
    hyb = [r for r in git_csv(*S["hyb"]) if r["date"] >= first]
    for m in sorted({r["model"] for r in hyb}):
        for asset in ("btc", "gold"):
            R = sorted((dt.date.fromisoformat(r["date"]), float(r["position"]), float(r["base"])) for r in hyb if r["model"] == m and r["asset"] == asset)
            if R:
                res[f"FWD-HYB {m} {asset} vs long-flat base"] = weight_pair_diffs(R, asset, 1, 2)
    gh = {(r["date"], r["model"]): float(r["position"]) for r in hyb if r["asset"] == "gold"}
    R = sorted((dt.date.fromisoformat(d), w, gh[(d, "HYBF")]) for (d, m), w in gh.items() if m == "HYB" and (d, "HYBF") in gh)
    if R:
        res["FWD-HYB gold HYB vs HYBF"] = weight_pair_diffs(R, "gold", 1, 2)
    sh = [r for r in git_csv(*S["shadow"]) if r["date"] >= first]
    for s in sorted({r["strategy"] for r in sh}):
        R = sorted((dt.date.fromisoformat(r["date"]), float(r["target_w"]), float(r["base_w"])) for r in sh if r["strategy"] == s)
        asset = R and [r["asset"] for r in sh if r["strategy"] == s][0]
        if R:
            res[f"SH {s} vs base"] = weight_pair_diffs(R, asset, 1, 2)
    sc = scores()
    for a in RULES["assets"]:
        by = {}
        for r in sc:
            if r["asset"] == a:
                by.setdefault(r["date"], {})[r["model"]] = r
        days = sorted(d for d in by if {"EWMA", "MINT", "LEARN"} <= set(by[d]))
        res[f"FWD-RANGE {a} hit EWMA - MINT"] = [by[d]["EWMA"]["hit50"] - by[d]["MINT"]["hit50"] for d in days]
        res[f"FWD-LEARN {a} loss frozen - learner"] = [by[d]["EWMA"]["loss"] - by[d]["LEARN"]["loss"] for d in days if by[d]["EWMA"]["loss"] != ""]
    out = []
    for k, d in res.items():
        al = 0.025 if k.startswith(("FWD-RANGE", "FWD-LEARN")) else RULES["monitor"]["alpha"]
        m, lo, hi = cs(d, alpha=al)
        nz = int(np.sum(np.abs(np.asarray(d, float)) > 1e-12)) if len(d) else 0
        out.append(dict(pair=k, n=len(d), nonzero=nz, mean=m, lo=lo, hi=hi, status=status(lo, hi) if nz >= RULES["monitor"]["min_nonzero"] else "OPEN (too few differences)"))
    with open(os.path.join(LOG, "monitor.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["pair", "n", "nonzero", "mean", "lo", "hi", "status"]); w.writeheader()
        for o in out:
            w.writerow({k: (round(v, 8) if isinstance(v, float) and v == v else v) for k, v in o.items()})
    return out


# ------------------------------------------------------------------ evaluation
def mcnemar_one_sided(a, b):
    from scipy.stats import binom
    up = sum(1 for x, y in zip(a, b) if x == 1 and y == 0); dn = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    n = up + dn
    return (float(binom.sf(up - 1, n, 0.5)) if n else 1.0), up, dn


def kupiec(hits, p=0.90):
    from scipy.stats import chi2
    n = len(hits); x = n - sum(hits)  # misses
    if n == 0:
        return 1.0
    q = 1 - p; ph = x / n
    ll0 = (n - x) * math.log(1 - q) + x * math.log(q)
    ll1 = ((n - x) * math.log(1 - ph) if ph < 1 else 0) + (x * math.log(ph) if ph > 0 else 0)
    return float(chi2.sf(-2 * (ll0 - ll1), 1))


def holm(ps):
    order = np.argsort(ps); k = len(ps); adj = [0.0] * k; run = 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (k - i) * ps[j])); adj[j] = run
    return adj


def evaluate(today=None):
    sc = scores(); B = RULES["boot"]; rng = np.random.default_rng(B["seed"])
    out = {"as_of": (today or dt.date.today()).isoformat(), "descriptive_until_verdict": True, "range": {}, "learn": {}}
    pr, pl = [], []
    for a in RULES["assets"]:
        by = {}
        for r in sc:
            if r["asset"] == a:
                by.setdefault(r["date"], {})[r["model"]] = r
        days = sorted(d for d in by if {"EWMA", "MINT", "LEARN"} <= set(by[d]))[:RULES["range_n"]]
        e = [by[d]["EWMA"]["hit50"] for d in days]; m = [by[d]["MINT"]["hit50"] for d in days]
        h90 = [by[d]["EWMA"]["hit90"] for d in days]
        p, up, dn = mcnemar_one_sided(e, m)
        out["range"][a] = dict(n=len(days), due=len(days) >= RULES["range_n"], cov50_ewma=float(np.mean(e)) if e else None,
                               cov50_mint=float(np.mean(m)) if m else None, cov90_ewma=float(np.mean(h90)) if h90 else None,
                               kupiec90=kupiec(h90), discordant_ewma=up, discordant_mint=dn, p=p)
        pr.append(p)
        alld = sorted(d for d in by if {"EWMA", "LEARN"} <= set(by[d]))
        d = np.array([by[x]["EWMA"]["loss"] - by[x]["LEARN"]["loss"] for x in alld], float)
        if len(d) > B["block"]:
            n = len(d); nb = int(math.ceil(n / B["block"]))
            st = rng.integers(0, n, size=(B["reps"], nb))
            idx = (st[:, :, None] + np.arange(B["block"])[None, None, :]).reshape(B["reps"], -1)[:, :n] % n
            bm = d[idx].mean(1) - d.mean(); p2 = float(max((bm >= d.mean()).mean(), 1 / B["reps"]))
        else:
            p2 = 1.0
        out["learn"][a] = dict(n=len(d), mean_gain=float(d.mean()) if len(d) else None, p=p2,
                               cov50_learn=float(np.mean([by[x]["LEARN"]["hit50"] for x in alld])) if alld else None)
        pl.append(p2)
    for (k, ps) in (("range", pr), ("learn", pl)):
        for a, h in zip(RULES["assets"], holm(ps)):
            out[k][a]["holm"] = h
    for a in RULES["assets"]:
        R = out["range"][a]
        R["pass"] = bool(R["due"] and R["holm"] < 0.05 and R["cov50_ewma"] is not None and 0.40 <= R["cov50_ewma"] <= 0.60 and R["kupiec90"] > 0.05)
    out["learn_due"] = (today or dt.date.today()) >= dt.date.fromisoformat(RULES["learn_verdict"])
    os.makedirs(LOG, exist_ok=True)
    json.dump(out, open(os.path.join(LOG, "evaluate.json"), "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))
    return out


# ------------------------------------------------------------------ launch / run / selftest
def null_check():
    """False-alarm rate of the daily-checked CS on de-meaned BTC differences (BRK-1 S5, dev data only)."""
    sys.path.insert(0, os.path.join(ROOT, "research", "breakthrough"))
    import study_brk1 as s
    c, r = s.hourly("BTCUSDT")
    conf = r.index >= "2022-01-01"
    a = s.tsmom_pnl(c, r, 17)[conf]; b = s.tsmom_pnl(c, r, 0)[conf]
    d = ((a - b).groupby(a.index.floor("D")).sum()).values
    rng = np.random.default_rng(7); alarms = 0; N = 2000; mz = RULES["monitor"]["min_nonzero"]
    for _ in range(N):
        st = rng.integers(0, len(d) - 10, size=37)
        x = np.concatenate([d[k:k + 10] * rng.choice([-1.0, 1.0]) for k in st])[:365]
        for n in range(2, 366):
            if np.sum(np.abs(x[:n]) > 1e-12) < mz:
                continue
            _, lo, hi = cs(x[:n])
            if lo > 0 or hi < 0:
                alarms += 1; break
    return alarms / N


def launch():
    p = os.path.join(HERE, "launch.json")
    hist = []
    if os.path.exists(p):
        old = json.load(open(p))
        if old.get("rules_hash") == rules_hash():
            print("already launched:", old); return
        if dt.date.today() >= dt.date.fromisoformat(RULES["first_decision"]):
            print("refusing to relaunch after the first decision date"); return
        hist = old.pop("history", []) + [old]
    fa = null_check()
    info = dict(launched=dt.datetime.now(UTC).isoformat(timespec="seconds"), rules_hash=rules_hash(),
                first_decision=RULES["first_decision"], null_false_alarm_rate=fa, monitor_valid=fa <= 0.05, history=hist)
    json.dump(info, open(p, "w"), indent=1)
    print(json.dumps(info, indent=1))


def run():
    now = dt.datetime.now(UTC)
    L = json.load(open(os.path.join(HERE, "launch.json")))
    rh = rules_hash()
    if rh != L["rules_hash"]:
        print("RULES CHANGED: launch", L["rules_hash"], "now", rh, "- nothing logged"); return
    fetch(now)
    new = log_forecasts(now, rh)
    sc = scores()
    print(f"logged {len(new)} forecasts; {len(sc)} scored rows")
    for f in new:
        if f["model"] != "MINT":
            print(f"  {f['asset']} {f['date']} {f['model']}: sigma {float(f['sigma']):.4f} 50% |move| [{float(f['lo50']):.4f}, {float(f['hi50']):.4f}] h={f['h']} c={f['c']}")
    mon = monitor()
    for m in mon:
        if L.get("monitor_valid"):
            print(f"  MON {m['pair']}: n={m['n']} {m['status']}")
    if now.weekday() == 0:
        evaluate(now.date())


def selftest():
    import tempfile, shutil
    global DATA, LOG
    keep = DATA, LOG
    tmp = tempfile.mkdtemp(); DATA, LOG = os.path.join(tmp, "data"), os.path.join(tmp, "log")
    try:
        rng = np.random.default_rng(1)
        RULES["first_decision"] = "2001-01-01"
        for a in RULES["assets"]:
            days = [dt.date(2000, 1, 1) + dt.timedelta(days=k) for k in range(500)]
            px = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, 500)))
            merge_prices(a, {d.isoformat(): v for d, v in zip(days, px)})
        new = log_forecasts(dt.datetime(2001, 6, 1, tzinfo=UTC), "test")
        sc = scores()
        assert new and sc, "no output"
        assert all(dt.date.fromisoformat(f["date"]) >= dt.date(2001, 1, 1) for f in new)
        e = [r["hit50"] for r in sc if r["model"] == "EWMA"]
        assert 0.35 < np.mean(e) < 0.65, np.mean(e)
        again = log_forecasts(dt.datetime(2001, 6, 2, tzinfo=UTC), "test")
        assert not again, "forecasts must not be logged twice"
        lr = [f for f in new if f["model"] == "LEARN"]
        assert lr and all(f["sigma"] > 0 for f in lr)
        ev = evaluate(dt.date(2001, 6, 1)); assert ev["range"]["btc"]["n"] == RULES["range_n"]
        m, lo, hi = cs(rng.normal(0, 1, 300)); assert lo < 0 < hi
        m, lo, hi = cs(rng.normal(1, 1, 300)); assert lo > 0
        print("selftest ok:", len(new), "forecasts,", len(sc), "scores, EWMA 50% coverage", round(float(np.mean(e)), 3))
    finally:
        DATA, LOG = keep; shutil.rmtree(tmp)


if __name__ == "__main__":
    import urllib.parse  # noqa: F401
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    {"launch": launch, "run": run, "evaluate": evaluate, "selftest": selftest, "monitor": monitor}[cmd]()
