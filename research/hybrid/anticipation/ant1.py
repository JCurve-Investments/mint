"""ANT-1 anticipation engine: events, nowcasts, tests A1-A4 (PREREG_ANT1.md), reaction maps, feature files.
Paper research only. Dev events released <= 2025-06-30 only (holdout locked; sim.Data raises on later dates).
Usage: python3 ant1.py tests | features | all"""
import os, sys, re, json, gzip, math, datetime as dt
import numpy as np
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "timemachine")); sys.path.insert(0, os.path.join(HERE, "..", "..", "timemachine", "data"))
import sim, pit
UTC, NY = dt.timezone.utc, ZoneInfo("America/New_York")
DEV_END = dt.date(2025, 6, 30); FROZEN_END = dt.date(2023, 6, 30)
RNG = np.random.default_rng(20261221)
MON = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
SER = {"KXCPI": "CPI", "CPI": "CPI", "KXCPICORE": "CORE", "CPICORE": "CORE", "KXPAYROLLS": "NFP", "KXFEDDECISION": "FOMC"}


def ld(name):
    with gzip.open(os.path.join(HERE, "data", name + ".json.gz"), "rt") as f:
        return json.load(f)


def num(x):
    if x is None: return None
    try: return float(str(x).replace(",", "").replace("%", "").strip())
    except ValueError: return None


def px01(x):
    x = num(x)
    if x is None: return None
    return x / 100 if x > 1 else x


# ---------------------------------------------------------------- Kalshi ladders
def fed_delta(txt):
    t = (txt or "").lower()
    if "maintain" in t or "hold" in t or "no change" in t: return 0
    m = re.search(r"(\d+)", t); n = int(m.group(1)) if m else 25
    if ">" in t: n += 25
    return n if ("hike" in t or "raise" in t) else -n if "cut" in t else None


def ladder_at(markets, ts):
    """[(strike, P(X > strike))] from each market's last hourly candle ending <= ts (mid if spread <= 0.20, else last trade)."""
    out = []
    for m in markets:
        k = m["floor"] if m["floor"] is not None else num(re.sub(r"[^0-9.,\-]", "", (m["label"] or "").replace("Above", "")))
        if k is None or (m["type"] not in (None, "greater")): continue
        p = None
        for c in reversed(m["candles"]):
            if c[0] > ts: continue
            b, a, last = px01(c[1]), px01(c[2]), px01(c[3])
            if b is not None and a is not None and a > 0 and a - b <= 0.2: p = (a + b) / 2; break
            if last is not None: p = last; break
        if p is not None: out.append((float(k), p))
    return sorted(out)


def dist(lad, step):
    """Implied distribution from a 'greater than' ladder: median (Stage 5 interpolation), mean, sd, P(X > x)."""
    ks = np.array([k for k, _ in lad], float); P = np.minimum.accumulate(np.clip([p for _, p in lad], 0, 1))
    if P[0] < 0.5: med = ks[0]
    elif P[-1] > 0.5: med = ks[-1]
    else:
        j = int(np.argmax(P < 0.5)); k0, k1, p0, p1 = ks[j - 1], ks[j], P[j - 1], P[j]
        med = k0 + (p0 - 0.5) / (p0 - p1) * (k1 - k0) if p0 != p1 else (k0 + k1) / 2
    pts = [ks[0] - step / 2] + list((ks[:-1] + ks[1:]) / 2) + [ks[-1] + step / 2]
    w = np.array([1 - P[0]] + list(P[:-1] - P[1:]) + [P[-1]]); w = np.clip(w, 0, None)
    w = w / w.sum() if w.sum() > 0 else np.full(len(w), 1 / len(w))
    mu = float(np.dot(w, pts)); sd = float(math.sqrt(max(np.dot(w, (np.array(pts) - mu) ** 2), 1e-12)))
    gt = lambda x: float(np.interp(x, ks, P))  # P(X > x), flat beyond the ladder ends
    return {"med": float(med), "mu": mu, "sd": sd, "gt": gt, "n": len(ks)}


STEP = {"CPI": 0.1, "CORE": 0.1, "NFP": 25.0}


def events():
    K = ld("kalshi_candles"); S5 = json.load(open(os.path.join(HERE, "..", "..", "stage5", "kalshi.json")))
    ev = []
    for et, e in K.items():
        typ = SER[e["series"]]
        ms = e["markets"]
        close = min(dt.datetime.fromisoformat(m["close"].replace("Z", "+00:00")) for m in ms)
        d = close.astimezone(NY).date()
        if d > DEV_END: continue
        mo = re.search(r"-(\d\d)([A-Z]{3})", et)
        if typ == "FOMC":
            fin = [(fed_delta(m["label"]), m["p"]) for m in S5[et]["markets"] if m["p"] is not None and fed_delta(m["label"]) is not None]
            yes = [m for m in ms if m["result"] == "yes"]
            act = fed_delta(yes[0]["label"]) if yes else None
            if not fin or act is None: continue
            tot = sum(p for _, p in fin); K_fin = sum(x * p for x, p in fin) / tot
            rel = dt.datetime(d.year, d.month, d.day, 14, 0, tzinfo=NY)
            ev.append({"type": typ, "et": et, "rel": rel.astimezone(UTC), "rdate": d, "K_fin": K_fin, "A": float(act), "markets": ms})
            continue
        rel = dt.datetime(d.year, d.month, d.day, 8, 30, tzinfo=NY)
        if not (dt.timedelta(0) <= rel - close <= dt.timedelta(hours=6)): continue
        val = next((m["value"] for m in ms if m["value"]), None); A = num(val)
        if A is None: continue
        scale = 1 / 1000 if typ == "NFP" else 1.0   # payroll strikes are persons; work in thousands
        for m in ms:
            if m["floor"] is not None: m["floor"] = m["floor"] * scale
            elif typ == "NFP":
                k = num(re.sub(r"[^0-9.,\-]", "", (m["label"] or "")))
                m["floor"] = k * scale if k is not None else None
        A = A * scale if typ == "NFP" else A
        fin = [((m["floor"] if m["floor"] is not None else num(re.sub(r"[^0-9.\-]", "", m["label"] or ""))), m["p"]) for m in S5[et]["markets"]
               if m["p"] is not None and (m["type"] in (None, "greater"))]
        fin = sorted([(k * (scale if (typ == "NFP" and k is not None and k > 5000) else 1), p) for k, p in fin if k is not None])
        ref = dt.date(2000 + int(mo.group(1)), MON[mo.group(2)], 1)
        ev.append({"type": typ, "et": et, "rel": rel.astimezone(UTC), "rdate": d, "ref": ref, "A": A, "markets": ms,
                   "K_fin": dist(fin, STEP[typ])["med"] if len(fin) >= 2 else None})
    ev.sort(key=lambda x: (x["rel"], x["type"]))
    return ev


def kalshi_at(e, t):
    lad = ladder_at(e["markets"], int(t.timestamp()))
    return dist(lad, STEP[e["type"]]) if len(lad) >= 2 else None


def tau_pre(e):
    d = e["rdate"] - dt.timedelta(days=1)
    return dt.datetime(d.year, d.month, d.day, tzinfo=UTC)


# ---------------------------------------------------------------- nowcasts
class Nowcasts:
    def __init__(self):
        cf = ld("cleveland_nowcast")["rows"]
        self.cf = {}
        for r in cf:
            self.cf.setdefault(r["target"], []).append(r)
        for v in self.cf.values(): v.sort(key=lambda r: r["date"])
        al = ld("alfred"); self.al = al
        def mm(sid, diff=False):
            out = {}
            for m, r in al[sid].items():
                if r["prev_same_vintage"] is None: continue
                x = r["value"] - r["prev_same_vintage"] if diff else 100 * (r["value"] / r["prev_same_vintage"] - 1)
                out[dt.date.fromisoformat(m)] = (dt.date.fromisoformat(r["vintage"]), x)
            return out
        self.cpi, self.core = mm("CPIAUCSL"), mm("CPILFESL")
        self.nfp = mm("PAYEMS", diff=True)
        adp = mm("ADPMNUSNERSA", diff=True)
        sc = 1000.0 if max(abs(x) for _, x in adp.values()) > 5000 else 1.0
        self.adp = {k: (v, x / sc) for k, (v, x) in adp.items()}
        self.gas = sorted((dt.date.fromisoformat(k), v) for k, v in al["GASREGW"].items())
        self.icsa = sorted((dt.date.fromisoformat(k), v / 1000.0) for k, v in al["ICSA"].items())

    def cf_at(self, ref, t, field="cpi"):
        rows = self.cf.get(f"{ref.year:04d}-{ref.month:02d}", [])
        lim = (t.date() - dt.timedelta(days=1)).isoformat()
        v = [r[field] for r in rows if r["date"] <= lim and r[field] is not None]
        return v[-1] if v else None

    # MC: headline = a + b*core12 + c*gas
    def _mc_x(self, ref, t):
        known = sorted((m, x) for m, (v, x) in self.core.items() if v < t.date() and m < ref)
        if len(known) < 12: return None
        core12 = np.mean([x for _, x in known[-12:]])
        def gmean(y, mo, lim):
            v = [p for d, p in self.gas if d.year == y and d.month == mo and d + dt.timedelta(days=1) <= lim]
            return np.mean(v) if v else None
        pm = ref - dt.timedelta(days=1)
        g1, g0 = gmean(ref.year, ref.month, t.date()), gmean(pm.year, pm.month, t.date())
        if g1 is None or g0 is None: return None
        return [1.0, core12, 100 * math.log(g1 / g0)]

    def mc_at(self, ref, t):
        X, y = [], []
        for m, (v, x) in self.cpi.items():
            if m >= dt.date(2001, 1, 1) and v < t.date():
                f = self._mc_x(m, dt.datetime.combine(v, dt.time(12), UTC))
                if f is not None: X.append(f); y.append(x)
        x0 = self._mc_x(ref, t)
        if x0 is None or len(y) < 36: return None
        b = np.linalg.lstsq(np.array(X), np.array(y), rcond=None)[0]
        return float(np.dot(b, x0))

    # MP: payrolls = a + b*ADP + c*claims change + d*trailing 3m
    def _mp_x(self, ref, t):
        tl = t.date()
        known = sorted((m, x) for m, (v, x) in self.nfp.items() if v < tl and m < ref)
        if len(known) < 3: return None
        tr3 = np.mean([x for _, x in known[-3:]])
        adp = [(m, x) for m, (v, x) in self.adp.items() if v < tl and m <= ref]
        if not adp: return [tr3], tr3
        adp_x = sorted(adp)[-1][1]
        cl = [p for d, p in self.icsa if d + dt.timedelta(days=5) <= tl]
        if len(cl) < 8: return [tr3], tr3
        dcl = np.mean(cl[-4:]) - np.mean(cl[-8:-4])
        return [1.0, adp_x, dcl, tr3], tr3

    def mp_at(self, ref, t):
        r = self._mp_x(ref, t)
        if r is None: return None
        x0, tr3 = r
        if len(x0) == 1: return float(tr3)
        X, y = [], []
        for m, (v, x) in self.nfp.items():
            if m >= dt.date(2022, 8, 1) and v < t.date():
                f = self._mp_x(m, dt.datetime.combine(v, dt.time(0), UTC))
                if f is not None and len(f[0]) == 4: X.append(f[0]); y.append(x)
        if len(y) < 12: return float(tr3)
        b = np.linalg.lstsq(np.array(X), np.array(y), rcond=None)[0]
        return float(np.dot(b, x0))

    def nominated(self, e, t):
        if e["type"] == "CPI": return self.cf_at(e["ref"], t, "cpi")
        if e["type"] == "CORE": return self.cf_at(e["ref"], t, "core")
        if e["type"] == "NFP": return self.mp_at(e["ref"], t)


# ---------------------------------------------------------------- stats helpers
def perm_p(x, y, n=10000, rng=None):
    rng = rng or np.random.default_rng(1)
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.corrcoef(x, y)[0, 1]
    c = np.array([np.corrcoef(x, rng.permutation(y))[0, 1] for _ in range(n)])
    return float(r), float((1 + np.sum(c >= r)) / (n + 1))


def ols_hc1(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    X = np.column_stack([np.ones(len(x)), x]); b = np.linalg.lstsq(X, y, rcond=None)[0]; u = y - X @ b
    n, k = X.shape; XtXi = np.linalg.inv(X.T @ X)
    V = XtXi @ (X.T * u ** 2) @ X @ XtXi * n / (n - k)
    t = b[1] / math.sqrt(V[1, 1])
    from scipy import stats
    return float(b[1]), float(t), float(stats.t.sf(t, n - k))


def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1, run)
    return [float(a) for a in adj]


def dm_onesided(d):
    """H1: mean(d) > 0 (d = loss_base - loss_model), Newey-West lag 1."""
    from scipy import stats
    d = np.asarray(d, float); n = len(d); m = d.mean(); e = d - m
    g0 = np.dot(e, e) / n; g1 = np.dot(e[1:], e[:-1]) / n
    se = math.sqrt(max(g0 + 2 * 0.5 * g1, 1e-18) / n)
    return float(m / se), float(stats.norm.sf(m / se))


# ---------------------------------------------------------------- prices
class Px:
    def __init__(self, asset):
        D = sim.Data(asset); self.D = D
        self.by_date = {}
        for i, d in enumerate(D.close_date):
            if d is not None and D.decide[i]: self.by_date[d] = D.px[i]
        self.dates = sorted(self.by_date)
        r = np.full(len(D.days), np.nan); idx = np.flatnonzero(D.decide)
        r[idx[1:]] = np.log(D.px[idx[1:]] / D.px[idx[:-1]])
        self.var = (sim.ewvol(r, 20, 1)) ** 2   # one-session EWMA variance known at each panel day
        self.pidx = {d.isoformat(): i for i, d in enumerate(D.days)}
        self.lr = {self.dates[k]: math.log(self.by_date[self.dates[k]] / self.by_date[self.dates[k - 1]]) for k in range(1, len(self.dates))}

    def rel_return(self, rdate):
        """Log return over the session that contains the release (BTC: UTC day; gold: close before -> release-day close)."""
        return self.lr.get(rdate.isoformat())

    def var_at(self, t):
        i = self.pidx.get(t.date().isoformat())
        return float(self.var[i]) if i is not None and self.var[i] == self.var[i] else None

    def after(self, rdate, n):
        k = [j for j, d in enumerate(self.dates) if d > rdate.isoformat()]
        if len(k) < n: return None
        return [self.lr[self.dates[j]] for j in k[:n]]


# ---------------------------------------------------------------- tests
def sd_hist(ev, e, key="s_fin", min_n=6):
    prev = [x[key] for x in ev if x["type"] == e["type"] and x["rel"] < e["rel"] and x.get(key) is not None]
    return float(np.std(prev, ddof=1)) if len(prev) >= min_n else None


def build():
    ev = events(); NC = Nowcasts()
    for e in ev:
        e["s_fin"] = e["A"] - e["K_fin"] if e.get("K_fin") is not None else None
        if e["type"] == "FOMC": continue
        t = tau_pre(e); e["tau"] = t
        k = kalshi_at(e, t); e["K"] = k
        e["N"] = NC.nominated(e, t)
        e["MC"] = NC.mc_at(e["ref"], t) if e["type"] == "CPI" else None
        e["CFc"] = NC.cf_at(e["ref"], t, "cpi") if e["type"] == "CPI" else None
    for e in ev:
        e["sdh"] = sd_hist(ev, e)
    return ev, NC


def tests(ev):
    R = {"n_events": {t: sum(1 for e in ev if e["type"] == t) for t in ("CPI", "CORE", "NFP", "FOMC")}, "A1": {}, "A2": {}, "A3": {}, "A4": {}}
    # A1
    ps = []
    for typ in ("CPI", "CORE", "NFP"):
        rows = [e for e in ev if e["type"] == typ and e.get("K") and e.get("N") is not None]
        g = np.array([e["N"] - e["K"]["med"] for e in rows]); s = np.array([e["A"] - e["K"]["med"] for e in rows])
        r, p = perm_p(g, s)
        comb, base, beta_path = [], [], []
        for i, e in enumerate(rows):
            if i >= 12:
                gg, ss = g[:i], s[:i]; b = float(np.dot(gg, ss) / np.dot(gg, gg)) if np.dot(gg, gg) > 0 else 0.0
            else:
                b = 0.0
            beta_path.append(b); comb.append(abs(s[i] - b * g[i])); base.append(abs(s[i]))
        R["A1"][typ] = {"n": len(rows), "corr": round(r, 3), "p": round(p, 4), "mae_kalshi": round(float(np.mean(base)), 4),
                        "mae_combined_wf": round(float(np.mean(comb)), 4), "mae_nowcast": round(float(np.mean(np.abs(s - g))), 4),
                        "beta_last": round(beta_path[-1], 3), "first": rows[0]["rdate"].isoformat(), "last": rows[-1]["rdate"].isoformat(),
                        "sign_hit": round(float(np.mean(np.sign(g[s != 0]) == np.sign(s[s != 0]))), 3)}
        ps.append(p)
    for typ, a in zip(("CPI", "CORE", "NFP"), holm(ps)):
        x = R["A1"][typ]; x["p_holm"] = round(a, 4)
        x["PASS"] = bool(a < 0.05 and x["mae_combined_wf"] < x["mae_kalshi"])
    # secondary: MINT CPI model
    rows = [e for e in ev if e["type"] == "CPI" and e.get("K") and e.get("MC") is not None and e.get("CFc") is not None]
    g = np.array([e["MC"] - e["K"]["med"] for e in rows]); s = np.array([e["A"] - e["K"]["med"] for e in rows])
    r, p = perm_p(g, s)
    R["A1"]["secondary_MC"] = {"n": len(rows), "corr_gap_surprise": round(r, 3), "p": round(p, 4),
                               "mae_vs_actual_MC": round(float(np.mean([abs(e["A"] - e["MC"]) for e in rows])), 4),
                               "mae_vs_actual_CF": round(float(np.mean([abs(e["A"] - e["CFc"]) for e in rows])), 4),
                               "mae_vs_actual_Kalshi": round(float(np.mean([abs(e["A"] - e["K"]["med"]) for e in rows])), 4)}
    # long-history sanity: CF vs MC vs naive over all releases 2014-2025/06 (no Kalshi)
    R["A1"]["long_history"] = long_history()
    # A2, A3
    px = {a: Px(a) for a in ("btc", "gold")}
    p2, p3, p4 = [], [], []
    for a in ("btc", "gold"):
        P = px[a]
        rows = []
        for e in ev:
            if e["type"] not in ("CPI", "NFP") or not e.get("K") or e.get("N") is None: continue
            prev = [x["A"] - x["K"]["med"] for x in ev if x["type"] == e["type"] and x["rel"] < e["rel"] and x.get("K")]
            if len(prev) < 6: continue
            sdp = float(np.std(prev, ddof=1)); r = P.rel_return(e["rdate"]); v = P.var_at(e["tau"])
            if r is None or v is None: continue
            rows.append({"x": -(e["N"] - e["K"]["med"]) / sdp, "r": r, "w": e["K"]["sd"] / sdp, "v": v, "rdate": e["rdate"].isoformat(), "type": e["type"]})
        x = np.array([q["x"] for q in rows]); r = np.array([q["r"] for q in rows])
        rho, p = perm_p(x, r)
        nz = x != 0; hit = np.mean(np.sign(x[nz]) == np.sign(r[nz])); up = np.mean(r > 0); pl = np.mean(x[nz] > 0)
        mix = pl * up + (1 - pl) * (1 - up)
        R["A2"][a] = {"n": len(rows), "corr": round(rho, 3), "p": round(p, 4), "hit": round(float(hit), 3), "same_mix": round(float(mix), 3),
                      "excess_hit": round(float(hit - mix), 3), "mean_signed_ret_bp": round(float(np.mean(np.sign(x) * r) * 1e4), 1)}
        p2.append(p)
        # A3
        y = np.log((r ** 2 + 1e-10) / np.array([q["v"] for q in rows])); w = np.log(np.array([q["w"] for q in rows]))
        b, t, pp = ols_hc1(w, y)
        lb, lm = [], []
        for i in range(12, len(rows)):
            X = np.column_stack([np.ones(i), w[:i]]); bb = np.linalg.lstsq(X, y[:i], rcond=None)[0]
            c1 = np.mean(np.exp(y[:i] - X @ bb)); a0 = np.mean(y[:i]); c0 = np.mean(np.exp(y[:i] - a0))
            f1 = rows[i]["v"] * math.exp(bb[0] + bb[1] * w[i]) * c1; f0 = rows[i]["v"] * math.exp(a0) * c0
            lm.append(r[i] ** 2 / f1 + math.log(f1)); lb.append(r[i] ** 2 / f0 + math.log(f0))
        dmt, dmp = dm_onesided(np.array(lb) - np.array(lm))
        R["A3"][a] = {"n": len(rows), "slope": round(b, 3), "t": round(t, 2), "p": round(pp, 4), "qlike_const": round(float(np.mean(lb)), 4),
                      "qlike_model": round(float(np.mean(lm)), 4), "dm_t": round(dmt, 2), "dm_p": round(dmp, 4),
                      "event_var_ratio_mean": round(float(np.mean(r ** 2 / np.array([q["v"] for q in rows]))), 2)}
        p3.append(pp)
        # A4
        rows4 = []
        for e in ev:
            if e["type"] not in ("CPI", "NFP", "FOMC") or e.get("s_fin") is None or e.get("sdh") in (None, 0): continue
            z = e["s_fin"] / e["sdh"]; nxt = P.after(e["rdate"], 5)
            # baseline variance known at the first decision after the release session
            d1 = dt.datetime.combine(e["rdate"] + dt.timedelta(days=1), dt.time(0), UTC)
            if a == "gold":
                k = [d for d in P.dates if d > e["rdate"].isoformat()]
                if not k: continue
                d1 = dt.datetime.combine(dt.date.fromisoformat(k[0]), dt.time(0), UTC)  # first panel day after the release close
            v = P.var_at(d1)
            if nxt is None or v is None: continue
            rows4.append({"az": abs(z), "y": math.log(sum(q * q for q in nxt) / (5 * v)), "type": e["type"], "rdate": e["rdate"]})
        az = np.array([q["az"] for q in rows4]); y4 = np.array([q["y"] for q in rows4])
        b4, t4, pp4 = ols_hc1(az, y4)
        # placebo: same |z| values on random decision days in the Kalshi era
        cand = [d for d in P.dates if "2021-07-01" <= d <= "2025-06-20"]
        tp = []
        for _ in range(500):
            ds = RNG.choice(len(cand), len(rows4), replace=False); yy = []
            for j in ds:
                rd = dt.date.fromisoformat(cand[j]); nxt = P.after(rd, 5)
                k = [d for d in P.dates if d > cand[j]]
                v = P.var_at(dt.datetime.combine(dt.date.fromisoformat(k[0]) if a == "gold" else rd + dt.timedelta(days=1), dt.time(0), UTC)) if k else None
                yy.append(math.log(sum(q * q for q in nxt) / (5 * v)) if nxt and v else np.nan)
            yy = np.array(yy); ok = ~np.isnan(yy)
            tp.append(ols_hc1(az[ok], yy[ok])[1])
        R["A4"][a] = {"n": len(rows4), "by_type": {t_: sum(1 for q in rows4 if q["type"] == t_) for t_ in ("CPI", "NFP", "FOMC")},
                      "slope": round(b4, 3), "t": round(t4, 2), "p": round(pp4, 4), "placebo_p": round(float(np.mean(np.array(tp) >= t4)), 4)}
        p4.append(pp4)
    for fam, ps_, key in (("A2", p2, "p"), ("A3", p3, "p"), ("A4", p4, "p")):
        for a, h in zip(("btc", "gold"), holm(ps_)):
            x = R[fam][a]; x["p_holm"] = round(h, 4)
            if fam == "A2": x["PASS"] = bool(h < 0.05 and x["excess_hit"] > 0)
            if fam == "A3": x["PASS"] = bool(h < 0.05 and x["dm_p"] < 0.10)
            if fam == "A4": x["PASS"] = bool(h < 0.05 and x["placebo_p"] < 0.05)
    return R


def long_history():
    """Descriptive: Cleveland and MINT CPI nowcasts vs actual first print, 2014-01 .. 2025-05 ref months, at T-1 day."""
    NC = Nowcasts(); out = {"CF": [], "MC": [], "naive_core12": []}
    for m, (v, x) in sorted(NC.cpi.items()):
        if not (dt.date(2014, 1, 1) <= m and v <= DEV_END): continue
        t = dt.datetime.combine(v - dt.timedelta(days=1), dt.time(0), UTC)
        cf = NC.cf_at(m, t, "cpi"); mc = NC.mc_at(m, t)
        known = sorted((mm, xx) for mm, (vv, xx) in NC.core.items() if vv < t.date() and mm < m)
        nv = np.mean([xx for _, xx in known[-12:]])
        if cf is None or mc is None: continue
        out["CF"].append(abs(x - cf)); out["MC"].append(abs(x - mc)); out["naive_core12"].append(abs(x - nv))
    return {k: round(float(np.mean(v)), 4) for k, v in out.items()} | {"n": len(out["CF"])}


# ---------------------------------------------------------------- Amendment 1: distributional pilot (family P) and stage 2
GRID_HALF = {"CPI": 0.05, "CORE": 0.05, "NFP": 0.5}
FLOOR = 0.005


def bins_at(e, T):
    ts = int(T.timestamp()); lad = []
    for m in e["markets"]:
        k = m["floor"] if m["floor"] is not None else num(re.sub(r"[^0-9.,\-]", "", (m["label"] or "").replace("Above", "")))
        if k is None or m["type"] not in (None, "greater"): continue
        p = None
        for c in reversed(m["candles"]):
            if c[0] > ts: continue
            if c[0] < ts - 86400: break          # stale: last usable candle more than 24 h before T
            b, a, last = px01(c[1]), px01(c[2]), px01(c[3])
            if b is not None and a is not None and a > 0 and a - b <= 0.2: p = (a + b) / 2; break
            if last is not None: p = last; break
        if p is not None: lad.append((float(k), p))
    lad = sorted(set(lad))
    if len(lad) < 2: return None
    ks = np.array([k for k, _ in lad]); P = np.minimum.accumulate(np.clip([p for _, p in lad], 0, 1))
    pk = np.array([1 - P[0]] + list(P[:-1] - P[1:]) + [P[-1]])
    h = float(np.median(np.diff(ks))) if len(ks) > 1 else 0.1
    cen = np.array([ks[0] - h / 2] + list((ks[:-1] + ks[1:]) / 2) + [ks[-1] + h / 2])
    return {"ks": ks, "pK": norm(pk), "cen": cen}


def norm(p):
    p = np.clip(np.asarray(p, float), 0, None); p = p / p.sum() if p.sum() > 0 else np.full(len(p), 1 / len(p))
    p = np.maximum(p, FLOOR); return p / p.sum()


def normal_bins(ks, mu, sd, half):
    from scipy import stats
    c = stats.norm.cdf((ks + half - mu) / sd)
    return norm(np.diff(np.concatenate([[0.0], c, [1.0]])))


def bin_of(ks, A):
    return int(np.sum(A > ks + 1e-9))


def rps(p, j):
    o = np.zeros(len(p)); o[j] = 1
    return float(np.sum((np.cumsum(p) - np.cumsum(o)) ** 2))


def nowcast_err_hist(NC):
    """(release date, nowcast error) for CF headline/core since 2014 at T-24h, and MP since 2022-09."""
    H = {"CPI": [], "CORE": [], "NFP": []}
    for typ, src, fld in (("CPI", NC.cpi, "cpi"), ("CORE", NC.core, "core")):
        for m, (v, x) in sorted(src.items()):
            if m < dt.date(2014, 1, 1): continue
            t = dt.datetime.combine(v, dt.time(12, 30), UTC) - dt.timedelta(hours=24)
            n = NC.cf_at(m, t, fld)
            if n is not None: H[typ].append((v, x - n))
    for m, (v, x) in sorted(NC.nfp.items()):
        if m < dt.date(2022, 9, 1): continue
        t = dt.datetime.combine(v, dt.time(12, 30), UTC) - dt.timedelta(hours=24)
        n = NC.mp_at(m, t)
        if n is not None: H["NFP"].append((v, x - n))
    return H


def family_p(ev, NC, hours=24.0, types=("CPI", "CORE", "NFP")):
    H = nowcast_err_hist(NC); out = {}
    for typ in types:
        rows = []
        for e in [x for x in ev if x["type"] == typ]:
            T = e["rel"] - dt.timedelta(hours=hours)
            b = bins_at(e, T)
            N = NC.nominated(e, T)
            errs = [er for d, er in H[typ] if d < T.date()]
            if b is None or N is None: continue
            if len(errs) >= 6: sdN = float(np.sqrt(np.mean(np.square(errs))))
            else:
                ch = [x for m, (v, x) in sorted(NC.nfp.items()) if v < T.date()][-12:]; sdN = float(np.std(ch, ddof=1))
            pNB = normal_bins(b["ks"], N, sdN, GRID_HALF[typ])
            j = bin_of(b["ks"], e["A"])
            rows.append({"e": e, "T": T, "b": b, "pNB": pNB, "j": j, "N": N, "sdN": sdN})
        W = np.round(np.arange(0, 1.01, 0.1), 2)
        for i, r in enumerate(rows):
            if i < 12: w = 0.0
            else:
                sc = [np.mean([np.log(pool(q["b"]["pK"], q["pNB"], ww)[q["j"]]) for q in rows[:i]]) for ww in W]
                w = float(W[int(np.argmax(sc))])
            r["w"] = w; r["pM"] = pool(r["b"]["pK"], r["pNB"], w)
            r["ls"] = {k: float(np.log(r[p_][r["j"]] if p_ != "pK" else r["b"]["pK"][r["j"]])) for k, p_ in (("K", "pK"), ("NB", "pNB"), ("M", "pM"))}
            r["rps"] = {k: rps(r[p_] if p_ != "pK" else r["b"]["pK"], r["j"]) for k, p_ in (("K", "pK"), ("NB", "pNB"), ("M", "pM"))}
        if not rows: continue
        dM = np.array([r["ls"]["M"] - r["ls"]["K"] for r in rows]); dNB = np.array([r["ls"]["NB"] - r["ls"]["K"] for r in rows])
        bs = RNG.integers(0, len(dM), (10000, len(dM))); bm = dM[bs].mean(1); bnb = dNB[bs].mean(1)
        out[typ] = {"n": len(rows), "first": rows[0]["e"]["rdate"].isoformat(), "last": rows[-1]["e"]["rdate"].isoformat(),
                    "logscore_K": round(float(np.mean([r["ls"]["K"] for r in rows])), 4),
                    "logscore_NB": round(float(np.mean([r["ls"]["NB"] for r in rows])), 4),
                    "logscore_M": round(float(np.mean([r["ls"]["M"] for r in rows])), 4),
                    "M_minus_K": round(float(dM.mean()), 4), "M_minus_K_ci90": [round(float(np.percentile(bm, 5)), 4), round(float(np.percentile(bm, 95)), 4)],
                    "p": round(float((1 + np.sum(bm <= 0)) / 10001), 4),
                    "NB_minus_K": round(float(dNB.mean()), 4), "NB_minus_K_ci90": [round(float(np.percentile(bnb, 5)), 4), round(float(np.percentile(bnb, 95)), 4)],
                    "rps_K": round(float(np.mean([r["rps"]["K"] for r in rows])), 4), "rps_NB": round(float(np.mean([r["rps"]["NB"] for r in rows])), 4),
                    "rps_M": round(float(np.mean([r["rps"]["M"] for r in rows])), 4),
                    "w_path": [r["w"] for r in rows], "share_w_pos": round(float(np.mean([r["w"] > 0 for r in rows[12:]])) if len(rows) > 12 else None, 3) if len(rows) > 12 else None}
        out[typ]["_rows"] = rows
    return out


def pool(pK, pNB, w):
    return norm(np.exp((1 - w) * np.log(pK) + w * np.log(pNB)))


def stage2(ev, P_cpi, assets=("btc", "gold")):
    rows = P_cpi["_rows"]; out = {}; ps = []
    for a in assets:
        P = Px(a); tr = []
        for r in rows:
            e = r["e"]
            prev = [x for x in ev if x["type"] == "CPI" and x["rel"] < e["rel"] and x.get("s_fin") is not None and x.get("sdh")]
            zr = [(x["s_fin"] / x["sdh"], P.lr.get(x["rdate"].isoformat())) for x in prev]
            zr = [(z, y) for z, y in zr if y is not None]
            rr = P.lr.get(e["rdate"].isoformat())
            if len(zr) < 8 or rr is None or not e.get("sdh"): continue
            zz, yy = np.array(zr).T; beta = float(np.polyfit(zz, yy, 1)[0])
            mK = float(np.dot(r["b"]["pK"], r["b"]["cen"])); mM = float(np.dot(r["pM"], r["b"]["cen"]))
            z = (r["b"]["cen"] - mK) / e["sdh"]
            sig = float(np.dot(r["pM"], beta * z) - np.dot(r["b"]["pK"], beta * z))
            ab = r["w"] == 0 or abs(mM - mK) < 0.25 * e["sdh"]
            tr.append({"rdate": e["rdate"].isoformat(), "abstain": bool(ab), "signal": sig, "r": rr, "beta": beta,
                       "net": (np.sign(sig) * rr - 0.0018) if not ab else 0.0})
        T = [t for t in tr if not t["abstain"]]
        res = {"events": len(tr), "trades": len(T)}
        if len(T) >= 3:
            net = np.array([t["net"] for t in T]); bs = net[RNG.integers(0, len(net), (10000, len(net)))].mean(1)
            gross = np.array([np.sign(t["signal"]) * t["r"] for t in T])
            up = np.mean([t["r"] > 0 for t in T]); pl = np.mean([t["signal"] > 0 for t in T])
            res |= {"mean_net_bp": round(float(net.mean() * 1e4), 1), "ci90_bp": [round(float(np.percentile(bs, 5) * 1e4), 1), round(float(np.percentile(bs, 95) * 1e4), 1)],
                    "mean_gross_bp": round(float(gross.mean() * 1e4), 1), "hit": round(float(np.mean(gross > 0)), 3),
                    "same_mix": round(float(pl * up + (1 - pl) * (1 - up)), 3), "p": round(float((1 + np.sum(bs <= 0)) / 10001), 4)}
        else:
            res |= {"p": 1.0, "note": "fewer than 3 traded events"}
        out[a] = res; ps.append(res["p"])
    for a, h in zip(assets, holm(ps)):
        out[a]["p_holm"] = round(h, 4); out[a]["PASS"] = bool(h < 0.05 and out[a].get("ci90_bp", [0])[0] > 0)
    return out


# ---------------------------------------------------------------- features (PREREG section 6)
def calendar():
    out = []
    for name, typ in (("e_cpi_release", "CPI"), ("e_nfp_release", "NFP"), ("e_fomc_release", "FOMC")):
        for r in pit.series(name):
            t = dt.datetime.fromisoformat(r["t"].replace("Z", "+00:00"))
            if t.date() <= DEV_END: out.append((t, typ))
    return sorted(out)


def features(ev, R, FPc, Herr):
    cal = calendar()
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    meta = {}
    for a in ("btc", "gold"):
        P = Px(a); D = P.D
        Didx = list(np.flatnonzero(D.decide)); L = D.cfg["lag"]
        # trading date of the session each decision's executed return covers
        cover = {}
        for m in range(len(Didx) - 1 - L):
            cover[Didx[m]] = D.close_date[Didx[m + 1 + L]]
        tdates = P.dates
        def eff_date(t, typ):
            d = t.astimezone(NY).date().isoformat()
            if a == "gold" and typ == "FOMC":   # gold settles 13:30 ET, before the 14:00 decision: reaction is next session
                k = [x for x in tdates if x > d]; return k[0] if k else None
            return d
        cal_eff = {}
        for t, typ in cal:
            cal_eff.setdefault(eff_date(t, typ), []).append((t, typ))
        evk = {(e["type"], e["rdate"].isoformat()): e for e in ev}
        # walk-forward event variance ratios per release type (calendar since price history starts)
        rat = []   # (release time, type, r^2/v)
        for t, typ in cal:
            d = eff_date(t, typ); r = P.lr.get(d) if d else None
            k = [x for x in tdates if x < d] if d else []
            v = P.var_at(dt.datetime.combine(dt.date.fromisoformat(k[-1]), dt.time(0), UTC) + dt.timedelta(days=1)) if k else None
            if r is not None and v: rat.append((t, typ, r * r / v))
        # reaction betas per (type) on Kalshi-era events: r_rel on z_fin
        zrows = []
        for e in ev:
            if e["type"] in ("CPI", "NFP", "FOMC") and e.get("s_fin") is not None and e.get("sdh"):
                r = P.lr.get(eff_date(e["rel"], e["type"]))
                if r is not None: zrows.append((e["rel"], e["type"], e["s_fin"] / e["sdh"], r))
        A3pass = bool(R.get("A3", {}).get(a, {}).get("PASS"))
        for e in ev:
            # frozen: sd of surprises over events up to FROZEN_END, or over the first 6 events of that release if fewer exist then
            allS = [x for x in ev if x["type"] == e["type"] and x.get("s_fin") is not None]
            fz = [x["s_fin"] for x in allS if x["rel"].date() <= FROZEN_END]
            if len(fz) < 6: fz = [x["s_fin"] for x in allS[:6]]
            cut = max([x["rel"] for x in allS if x["s_fin"] in fz] or [e["rel"]])
            if e["rel"] > cut: e["sdh_frozen"] = float(np.std(fz, ddof=1))
            else:
                prevS = [x["s_fin"] for x in allS if x["rel"] < e["rel"]]
                e["sdh_frozen"] = float(np.std(prevS, ddof=1)) if len(prevS) >= 6 else None
        import bisect
        cal_t = {typ: [t for t, ty in cal if ty == typ] for typ in ("CPI", "NFP", "FOMC")}
        wmap = {}
        for r_ in FPc["_rows"]:
            wmap[r_["e"]["et"]] = r_["w"]
        first_after = [r_ for r_ in FPc["_rows"] if r_["e"]["rdate"] > FROZEN_END]
        w_frozen = first_after[0]["w"] if first_after else 0.0
        rows = []
        for i in Didx:
            day = D.days[i]
            if day < dt.date(2014, 9, 18) or day > DEV_END or i not in cover: continue
            T = dt.datetime.combine(day, dt.time(0), UTC)
            for model in ("ant1", "ant1_frozen"):
                lim = T if model == "ant1" else min(T, dt.datetime(2019, 12, 31, 23, 59, tzinfo=UTC))
                limK = T if model == "ant1" else min(T, dt.datetime.combine(FROZEN_END, dt.time(23, 59), UTC))
                row = {"date": day.isoformat(), "model": model}
                for typ in ("CPI", "NFP", "FOMC"):
                    lst = cal_t[typ]; q = bisect.bisect_right(lst, T)
                    row[f"ant_{typ.lower()}_days_to"] = round((lst[q] - T).total_seconds() / 86400, 2) if q < len(lst) else None
                cov = cal_eff.get(cover[i], [])
                row["ant_event_in_window"] = int(bool(cov))
                em = 1.0
                for t, typ in cov:
                    prev = [x for tt, ty, x in rat if ty == typ and tt < lim]
                    em = max(em, float(np.mean(prev)) if len(prev) >= 12 else 1.0)
                imp = 0.0
                for t, typ in cov:
                    if typ == "FOMC": continue
                    for sub in ((typ,) if typ == "NFP" else ("CPI", "CORE")):
                        e = evk.get((sub, t.astimezone(NY).date().isoformat()))
                        if not e: continue
                        k = kalshi_at(e, T)
                        prevS = [x["A"] - x["K"]["med"] for x in ev if x["type"] == sub and x["rel"] < limK and x.get("K") and x["rel"] < T]
                        if not k or len(prevS) < 6: continue
                        sdp = float(np.std(prevS, ddof=1)); nm = sub.lower()
                        N = Nowc.nominated(e, T)
                        row[f"ant_{nm}_gap_z"] = round((N - k["med"]) / sdp, 4) if N is not None else None
                        row[f"ant_{nm}_kalshi_sd_ratio"] = round(k["sd"] / sdp, 4)
                        h = 0.05 if sub != "NFP" else 50.0
                        row[f"ant_{nm}_p_hot"] = round(k["gt"](k["med"] + h), 4); row[f"ant_{nm}_p_cool"] = round(1 - k["gt"](k["med"] - h), 4)
                        if sub in ("CPI", "NFP"):
                            zr = [(z, r) for tt, ty, z, r in zrows if ty == sub and tt < limK and tt < T]
                            if len(zr) >= 8:
                                zz, rr = np.array(zr).T; b = float(np.polyfit(zz, rr, 1)[0])
                                row[f"ant_{nm}_react_beta"] = round(b, 5)
                                imp += abs(b) * math.sqrt(2 / math.pi) * k["sd"] / sdp
                        if sub == "CPI":
                            w = wmap.get(e["et"], 0.0) if (model == "ant1" or e["rdate"] <= FROZEN_END) else w_frozen
                            b_ = bins_at(e, T)
                            if b_ is not None and N is not None:
                                errs = [er for d_, er in Herr["CPI"] if d_ < T.date()]
                                sdN = float(np.sqrt(np.mean(np.square(errs)))) if len(errs) >= 6 else None
                                if sdN:
                                    pM = pool(b_["pK"], normal_bins(b_["ks"], N, sdN, 0.05), w)
                                    mK = float(np.dot(b_["pK"], b_["cen"])); mM = float(np.dot(pM, b_["cen"]))
                                    row["ant_cpi_logpool_w"] = w
                                    row["ant_cpi_M_mean"] = round(mM, 4)
                                    row["ant_cpi_M_sd"] = round(float(np.sqrt(np.dot(pM, (b_["cen"] - mM) ** 2))), 4)
                                    bet = row.get("ant_cpi_react_beta")
                                    row["ant_cpi_exp_ret_gap"] = round(bet * (mM - mK) / sdp, 6) if bet is not None else None
                row["ant_implied_move"] = round(imp, 5) if imp else None
                row["event_mult"] = round(em, 3)
                # surprises released since the previous decision row and decayed sum
                for typ in ("CPI", "CORE", "NFP", "FOMC"):
                    row[f"surprise_{typ.lower()}"] = None
                dec = 0.0
                prev_dec = [j for j in Didx if j < i]
                Tprev = dt.datetime.combine(D.days[prev_dec[-1]], dt.time(0), UTC) if prev_dec else T - dt.timedelta(days=1)
                for e in ev:
                    if e.get("s_fin") is None or e["rel"] >= T or (T - e["rel"]).days > 30: continue
                    if model == "ant1_frozen":
                        sdz = e.get("sdh_frozen")
                    else:
                        sdz = e.get("sdh")
                    if not sdz: continue
                    z = e["s_fin"] / sdz; age = (T - e["rel"]).total_seconds() / 86400
                    if Tprev <= e["rel"] < T: row[f"surprise_{e['type'].lower()}"] = round(z, 4)
                    dec += abs(z) * 0.5 ** (age / 2)
                row["surprise_absz_decay"] = round(dec, 4)
                rows.append(row)
        cols = []
        for r in rows:
            for k in r:
                if k not in cols: cols.append(k)
        import csv
        with open(os.path.join(HERE, "out", f"features_{a}.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
            for r in rows: w.writerow(r)
        meta[a] = {"rows": len(rows), "cols": cols, "event_rows": sum(r["ant_event_in_window"] for r in rows if r["model"] == "ant1")}
    return meta


if __name__ == "__main__":
    job = sys.argv[1] if len(sys.argv) > 1 else "all"
    ev, NC = build(); Nowc = NC
    if job in ("tests", "all"):
        R = tests(ev)
        FP = family_p(ev, NC, 24.0); F30 = family_p(ev, NC, 0.5)
        hp = holm([FP["CPI"]["p"], FP["CORE"]["p"]])
        for t_, h_ in zip(("CPI", "CORE"), hp):
            FP[t_]["p_holm"] = round(h_, 4); FP[t_]["PASS"] = bool(h_ < 0.05 and FP[t_]["M_minus_K_ci90"][0] > 0)
        R["P_T24h"] = {k: {kk: vv for kk, vv in v.items() if kk != "_rows"} for k, v in FP.items()}
        R["P_T30m"] = {k: {kk: vv for kk, vv in v.items() if kk != "_rows"} for k, v in F30.items()}
        R["A2_stage2"] = stage2(ev, FP["CPI"])
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        json.dump(R, open(os.path.join(HERE, "out", "results_ant1.json"), "w"), indent=1, default=str)
        print(json.dumps(R, indent=1, default=str))
    if job in ("features", "all"):
        R = json.load(open(os.path.join(HERE, "out", "results_ant1.json")))
        FPc = family_p(ev, NC, 24.0, types=("CPI",))["CPI"]
        print(features(ev, R, FPc, nowcast_err_hist(NC)))
