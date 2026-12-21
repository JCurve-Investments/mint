"""
MINT intelligence audit: empirical scoring of every live news forecast (research only, read-only).

Reads (never writes) MINT's live memory and price history, and writes ONLY research/intel/audit_scores.json.

Data
  events : data/seen_events.json at a git ref (default origin/main, i.e. the newest live run). Use --ref WORKTREE to
           read the working-tree file instead.
  prices : MINT's own hourly CoinGecko history (data/price_history_{bitcoin,gold}.json). Each saved copy holds only
           the last 30 days, so the full series is rebuilt from the file's git history (one snapshot every ~12 h,
           later snapshots overwrite earlier ones). Gold = PAX Gold (CoinGecko), as MINT uses.

Population
  "live forecast" = a news event (not market-triggered) with an up/down prediction and a version-2 forecast that was
  made live (not flagged "made after the event (re-judged)"). Forecast time t0 = first_seen (MINT's detection time,
  the same start MINT's own judge uses). Publication time = earliest_report.

Outcome definitions (state the limits: hourly prices, linear interpolation between hourly points)
  r(h)       log return from t0 to t0+h hours (h = 1, 4, 24, 72 and the forecast's own window).
  correct(h) sign(r(h)) == predicted sign (exact zeros dropped).
  MINT verdict: MINT's own judge (forecast.judge) re-run on the rebuilt history, because the live file loses
             verdicts once an event is older than the 30-day price window ("no_price").

Run:  python research/intel/audit.py [--ref origin/main]
"""

import argparse
import copy
import json
import math
import random
import statistics as S
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = Path(__file__).resolve().parent / "audit_scores.json"
COST_RT = 0.18          # % round trip, as in Stages 1-5 and the paper engine
SEED = 20261221
EPISODE_GAP_H = 6       # forecasts of one asset within 6 h of each other = one episode (one price move)
HORIZONS = [1, 4, 24, 72]


# ---------------------------------------------------------------------------------------------- data loading
def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def load_events(ref):
    if ref == "WORKTREE":
        return json.loads((ROOT / "data" / "seen_events.json").read_text(encoding="utf-8"))["events"]
    return json.loads(git("show", f"{ref}:data/seen_events.json"))["events"]


def load_prices(ref, asset):
    """Hourly [ms, price] points rebuilt from every ~12-hourly snapshot of MINT's own 30-day price file."""
    f = f"data/price_history_{asset}.json"
    if ref == "WORKTREE":
        ref = "HEAD"
    log = [l.split() for l in git("log", ref, "--format=%h %cI", "--", f).splitlines() if l.strip()]
    picked, nxt = [], None
    for h, t in reversed(log):
        tt = datetime.fromisoformat(t)
        if nxt is None or tt >= nxt:
            picked.append(h)
            nxt = tt + timedelta(hours=12)
    if log and log[0][0] not in picked:
        picked.append(log[0][0])                       # always include the newest snapshot
    pts = {}
    for h in picked:
        try:
            d = json.loads(git("show", f"{h}:{f}"))
        except Exception:
            continue
        for ms, p in d.get("points", []):
            if p:
                pts[int(ms)] = float(p)
    return sorted(pts.items()), len(picked)


class Series:
    def __init__(self, pts):
        self.t = [p[0] / 1000.0 for p in pts]
        self.p = [p[1] for p in pts]

    def at(self, ts):
        """Linear interpolation; None outside the covered range or across a gap > 3 h."""
        import bisect
        i = bisect.bisect_left(self.t, ts)
        if i == 0 or i >= len(self.t):
            if i < len(self.t) and abs(self.t[i] - ts) < 1:
                return self.p[i]
            return None
        t0, t1 = self.t[i - 1], self.t[i]
        if t1 - t0 > 3 * 3600:
            return None
        w = (ts - t0) / (t1 - t0) if t1 > t0 else 0
        return self.p[i - 1] * (1 - w) + self.p[i] * w

    def ret(self, a, b):
        pa, pb = self.at(a), self.at(b)
        return None if pa is None or pb is None else math.log(pb / pa) * 100

    def path(self, a, b):
        out = [(a, self.at(a))]
        out += [(t, p) for t, p in zip(self.t, self.p) if a < t <= b]
        return [(t, p) for t, p in out if p is not None]


def ts(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


# ---------------------------------------------------------------------------------------------- statistics
def binom_p_two(k, n, p=0.5):
    """Exact two-sided binomial p-value."""
    if n == 0:
        return None
    from math import comb
    probs = [comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    obs = probs[k]
    return min(1.0, sum(q for q in probs if q <= obs * (1 + 1e-9)))


def binom_p_greater(k, n, p=0.5):
    if n == 0:
        return None
    from math import comb
    return min(1.0, sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def holm(pvals):
    """Holm-adjusted p-values (dict name -> p)."""
    items = sorted((p, k) for k, p in pvals.items() if p is not None)
    m, out, run = len(items), {}, 0.0
    for i, (p, k) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = round(run, 4)
    return out


def episodes(rows):
    """Assign an episode id: same asset, within EPISODE_GAP_H hours of the previous forecast."""
    ep, last, eid = {}, {}, 0
    for r in sorted(rows, key=lambda r: r["t0"]):
        a = r["asset"]
        if a in last and r["t0"] - last[a][0] <= EPISODE_GAP_H * 3600:
            ep[r["id"]] = last[a][1]
        else:
            eid += 1
            ep[r["id"]] = eid
        last[a] = (r["t0"], ep[r["id"]])
    return ep


def cluster_boot(rows, fn, n=4000, seed=SEED):
    """95% range of fn(rows) by resampling whole episodes."""
    rng = random.Random(seed)
    by = defaultdict(list)
    for r in rows:
        by[r["ep"]].append(r)
    keys = list(by)
    if len(keys) < 5:
        return None
    vals = []
    for _ in range(n):
        sample = [x for _ in keys for x in by[keys[rng.randrange(len(keys))]]]
        v = fn(sample)
        if v is not None:
            vals.append(v)
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)]


def acc(rows, key, side=lambda r: r["side"]):
    v = [(side(r) * r[key] > 0) for r in rows if r.get(key) is not None and r[key] != 0 and side(r) != 0]
    return (sum(v) / len(v), sum(v), len(v)) if v else (None, 0, 0)


def spearman(x, y):
    if len(x) < 5:
        return None
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = S.mean(rx), S.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return round(num / den, 3) if den else None


def auc(scores, labels):
    pos = [s for s, l in zip(scores, labels) if l]
    neg = [s for s, l in zip(scores, labels) if not l]
    if not pos or not neg:
        return None
    w = sum((p > q) + 0.5 * (p == q) for p in pos for q in neg)
    return round(w / (len(pos) * len(neg)), 3)


# ---------------------------------------------------------------------------------------------- text helpers
import re
PRICE_WRAP = re.compile(
    r"\b(gold|bitcoin|btc|crypto\w*|bullion|ether|silver|precious metals?|prices?)\b[^.]{0,40}?\b("
    r"rise[sn]?|rising|rose|jump\w*|climb\w*|gain\w*|surg\w*|soar\w*|rall\w*|rebound\w*|recover\w*|extend\w*|"
    r"fall\w*|fell|slid\w*|slip\w*|drop\w*|tumbl\w*|sink\w*|sank|slump\w*|declin\w*|retreat\w*|plung\w*|crash\w*|"
    r"steady|steadies|holds?|edges?|eases?|dips?|gives back|hits?|tops?|near\w*|record|highs?|lows?|"
    r"weekly (gain|loss)|set for)\b", re.I)
FORECAST_OPINION = re.compile(r"\b(could|may|might|will reach|forecast\w*|predict\w*|expects?|outlook|says|analyst\w*|"
                              r"strategist\w*|target|why|how|what)\b", re.I)


def headline_type(title):
    if PRICE_WRAP.search(title or ""):
        return "price-move report"
    if FORECAST_OPINION.search(title or ""):
        return "opinion/forecast"
    return "news fact"


# ---------------------------------------------------------------------------------------------- rows
def build_rows(events, series, now_ts):
    import forecast as FC
    import predict as PR
    rows, excluded = [], Counter()
    pts_ms = {a: [[int(t * 1000), p] for t, p in zip(s.t, s.p)] for a, s in series.items()}
    for e in events:
        p = e.get("prediction") or {}
        f = p.get("forecast")
        if e.get("market_triggered"):
            excluded["market-triggered"] += 1
            continue
        if p.get("direction") not in ("up", "down"):
            excluded["no direction (abstained)"] += 1
            continue
        if not f:
            excluded["no forecast"] += 1
            continue
        if "made after the event" in (f.get("note") or ""):
            excluded["re-judged (forecast made after the event)"] += 1
            continue
        s = series[e["asset"]]
        side = 1 if p["direction"] == "up" else -1
        t0, tpub = ts(e["first_seen"]), ts(e["earliest_report"])
        tmade = ts(f["made"]) if f.get("made") else None
        w = float(f.get("window_hours") or 24)
        r = {"id": e["id"], "asset": e["asset"], "factor": e["factor"], "title": e.get("title", ""),
             "state": e.get("state"), "side": side, "prob": f.get("probability"), "window": w,
             "mid": f.get("mid"), "lo": f.get("low"), "hi": f.get("high"), "sigma": f.get("sigma"),
             "agree": f.get("agree"), "similar": f.get("similar"), "by": p.get("by"),
             "lens_scores": f.get("lens_scores"), "lens_votes": f.get("lenses") or {}, "t0": t0, "tpub": tpub, "tmade": tmade,
             "first_seen": e["first_seen"], "earliest_report": e["earliest_report"],
             "org": (sorted(e.get("sources") or [], key=lambda x: x.get("published") or "")[:1] or [{}])[0].get("organisation", "?"),
             "kind": e.get("proof"), "n_sources": len(e.get("sources") or []),
             "impact": (e.get("decision") or {}).get("impact"),
             "ai_decision_dir": (e.get("decision") or {}).get("expected_direction"),
             "ai_analysis_dir": (e.get("analysis") or {}).get("direction"),
             "confidence": (e.get("analysis") or {}).get("confidence"),
             "htype": headline_type(e.get("title", "")),
             "reason": p.get("reason", ""), "basis": f.get("basis", ""),
             "similar_list": [(x.get("date"), (x.get("title") or "")[:70], x.get("d1"), x.get("source")) for x in (p.get("similar") or [])[:5]],
             "lens_notes": f.get("lens_notes"), "live_verdict": ((e.get("outcome") or {}).get("result") or {}).get("verdict")}
        rule = PR.predict(e["factor"], e.get("title", ""), e["asset"])["direction"]
        r["rule_side"] = {"up": 1, "down": -1}.get(rule, 0)
        lib = sum((x.get("score") or 0) * (1 if x["d1"] >= 0.1 else -1 if x["d1"] <= -0.1 else 0)
                  for x in (p.get("similar") or []) if x.get("d1") is not None)
        r["lib_side"] = 1 if lib > 0 else -1 if lib < 0 else 0
        r["n_mint_similar"] = sum(1 for x in (p.get("similar") or []) if x.get("source") == "MINT")
        r["ai_side"] = {"up": 1, "down": -1}.get(r["ai_analysis_dir"], 0)
        for h in HORIZONS:
            r[f"r{h}"] = s.ret(t0, t0 + h * 3600) if t0 + h * 3600 <= now_ts else None
        r["rw"] = s.ret(t0, t0 + w * 3600) if t0 + w * 3600 <= now_ts else None
        r["pre"] = s.ret(tpub, t0) if t0 > tpub else 0.0
        r["pub24"] = s.ret(tpub, tpub + 24 * 3600) if tpub + 24 * 3600 <= now_ts else None
        r["trend24"] = s.ret(t0 - 24 * 3600, t0)
        r["trend7d"] = s.ret(t0 - 7 * 86400, t0)
        r["trend72"] = s.ret(t0 - 72 * 3600, t0)
        # realised path after t0 (up to 120 h) for peak timing
        path = s.path(t0, min(t0 + 120 * 3600, now_ts))
        if len(path) > 3 and path[0][1]:
            sp = path[0][1]
            best = max(path, key=lambda q: side * math.log(q[1] / sp))
            r["peak_h"] = (best[0] - t0) / 3600
            r["peak_fav"] = side * math.log(best[1] / sp) * 100
            r["mae_max_abs_h"] = (max(path, key=lambda q: abs(math.log(q[1] / sp)))[0] - t0) / 3600
        # MINT's own judge, re-run on the full rebuilt history (repairs "no_price" verdicts)
        ev2 = copy.deepcopy(e)
        try:
            jr = FC.judge(ev2, pts_ms[e["asset"]], datetime.fromtimestamp(now_ts, timezone.utc))
            r["verdict"] = jr.get("verdict")
            r["verdict_final"] = jr.get("final")
            r["opposite"] = jr.get("opposite")
        except Exception as ex:                       # pragma: no cover
            r["verdict"] = f"error: {ex}"
        rows.append(r)
    return rows, excluded


# ---------------------------------------------------------------------------------------------- analyses
def direction_block(rows, key, series_by_asset, now_ts, rng_seed=SEED, matched=True):
    """Directional accuracy of MINT vs drift-adjusted benchmarks at outcome column `key`."""
    R = [r for r in rows if r.get(key) is not None and r[key] != 0]
    out = {"n": len(R), "episodes": len({r["ep"] for r in R})}
    if not R:
        return out
    a, k, n = acc(R, key)
    out["mint"] = round(a, 4)
    out["mint_k"] = k
    out["binom_p_vs_50"] = round(binom_p_two(k, n), 4)
    up_share = sum(r[key] > 0 for r in R) / len(R)
    q = sum(r["side"] > 0 for r in R) / len(R)
    out["realised_up_share"] = round(up_share, 4)
    out["mint_up_share"] = round(q, 4)
    out["always_up"] = round(up_share, 4)
    out["always_down"] = round(1 - up_share, 4)
    out["drift_matched_expected"] = round(q * up_share + (1 - q) * (1 - up_share), 4)
    for nm, fn in (("trend24", lambda r: (r["trend24"] or 0) > 0 and 1 or ((r["trend24"] or 0) < 0 and -1 or 0)),
                   ("trend7d", lambda r: (r["trend7d"] or 0) > 0 and 1 or ((r["trend7d"] or 0) < 0 and -1 or 0))):
        aa = acc(R, key, side=fn)
        out[f"momentum_{nm}"] = round(aa[0], 4) if aa[0] is not None else None
        out[f"reversal_{nm}"] = round(1 - aa[0], 4) if aa[0] is not None else None
    # McNemar-style: where MINT differs from always-down (i.e. MINT says up), is it right more than half the time?
    ups = [r for r in R if r["side"] > 0]
    ku = sum(r[key] > 0 for r in ups)
    out["up_calls"] = {"n": len(ups), "right": ku, "p_two_sided": binom_p_two(ku, len(ups)) if ups else None}
    out["ci_mint_minus_always_down"] = cluster_boot(
        R, lambda rs: (acc(rs, key)[0] or 0) - (sum(x[key] < 0 for x in rs) / len(rs)))
    # circular-shift permutation within asset (keeps MINT's up/down mix and clustering; breaks alignment with time)
    rng = random.Random(rng_seed)
    by_a = {a_: sorted([r for r in R if r["asset"] == a_], key=lambda r: r["t0"]) for a_ in ("Bitcoin", "Gold")}
    obs = k
    ge, NP = 0, 5000
    for _ in range(NP):
        tot = 0
        for a_, rs in by_a.items():
            if not rs:
                continue
            sh = rng.randrange(1, len(rs)) if len(rs) > 1 else 0
            sides = [x["side"] for x in rs]
            sides = sides[sh:] + sides[:sh]
            tot += sum((sd * x[key] > 0) for sd, x in zip(sides, rs))
        ge += tot >= obs
    out["perm_p_circular_shift"] = round((ge + 1) / (NP + 1), 4)
    # matched random-time baseline: MINT's own direction applied at random times within +-3.5 days
    if matched:
        hits, cnt = [], 0
        per = []
        for r in R:
            s = series_by_asset[r["asset"]]
            h = r["_h"] if "_h" in r else None
            hh = {"r1": 1, "r4": 4, "r24": 24, "r72": 72}.get(key, r["window"])
            vals = []
            for _ in range(60):
                tt = r["t0"] + rng.uniform(-3.5, 3.5) * 86400
                if abs(tt - r["t0"]) < 2 * 3600 or tt + hh * 3600 > now_ts:
                    continue
                rr = s.ret(tt, tt + hh * 3600)
                if rr:
                    vals.append(r["side"] * rr > 0)
            if vals:
                per.append(sum(vals) / len(vals))
                r["_matched_" + key] = sum(vals) / len(vals)
        out["matched_random_time"] = round(S.mean(per), 4) if per else None
        out["ci_mint_minus_matched"] = cluster_boot(
            [r for r in R if ("_matched_" + key) in r],
            lambda rs: S.mean([(x["side"] * x[key] > 0) - x["_matched_" + key] for x in rs]))
    # signed move and net after costs
    sm = [r["side"] * r[key] for r in R]
    out["mean_signed_move_pct"] = round(S.mean(sm), 4)
    out["mean_net_after_cost_pct"] = round(S.mean(sm) - COST_RT, 4)
    out["ci_mean_signed_move"] = cluster_boot(R, lambda rs: S.mean([x["side"] * x[key] for x in rs]))
    out["always_down_mean_move_pct"] = round(S.mean([-r[key] for r in R]), 4)
    return out


def brier_block(rows, ykey):
    R = [r for r in rows if r.get(ykey) is not None and r.get("prob") is not None]
    if not R:
        return {"n": 0}
    p = [r["prob"] for r in R]
    y = [1 if r[ykey] else 0 for r in R]
    bs = S.mean([(pi - yi) ** 2 for pi, yi in zip(p, y)])
    base = S.mean(y)
    bs_clim = S.mean([(base - yi) ** 2 for yi in y])
    bs_half = 0.25
    buckets = [(0.0, 0.5), (0.5, 0.55), (0.55, 0.6), (0.6, 0.65), (0.65, 0.7), (0.7, 1.01)]
    rel = []
    for lo, hi in buckets:
        b = [(pi, yi) for pi, yi in zip(p, y) if lo <= pi < hi]
        if b:
            rel.append({"bucket": f"{lo:.2f}-{min(hi, 1):.2f}", "n": len(b), "mean_stated": round(S.mean(x for x, _ in b), 3),
                        "observed": round(S.mean(z for _, z in b), 3)})
    return {"n": len(R), "brier": round(bs, 4), "base_rate": round(base, 4), "brier_climatology_insample": round(bs_clim, 4),
            "bss_vs_climatology": round(1 - bs / bs_clim, 4) if bs_clim else None,
            "bss_vs_0.5": round(1 - bs / bs_half, 4), "auc_prob_vs_outcome": auc(p, y),
            "mean_stated": round(S.mean(p), 4), "reliability": rel}


def magnitude_block(rows):
    R = [r for r in rows if r.get("rw") is not None and r.get("mid") is not None and r.get("sigma")]
    if not R:
        return {}
    pred = [abs(r["mid"]) for r in R]
    real = [abs(r["rw"]) for r in R]
    naive = [r["sigma"] * math.sqrt(r["window"] / 24) * math.sqrt(2 / math.pi) for r in R]
    mae = S.mean(abs(a - b) for a, b in zip(pred, real))
    mae_n = S.mean(abs(a - b) for a, b in zip(naive, real))
    fav = [r for r in R if r.get("peak_fav") is not None]
    inside = sum(1 for r in R if min(abs(r["lo"]), abs(r["hi"])) <= abs(r["rw"]) <= max(abs(r["lo"]), abs(r["hi"]))
                 and r["side"] * r["rw"] > 0)
    return {"n": len(R), "mae_mint_pct": round(mae, 3), "mae_naive_vol_pct": round(mae_n, 3),
            "mae_ratio_mint_over_naive": round(mae / mae_n, 3),
            "median_pred_abs_mid": round(S.median(pred), 3), "median_realised_abs_move_at_window": round(S.median(real), 3),
            "median_naive": round(S.median(naive), 3),
            "spearman_pred_vs_realised_abs": spearman(pred, real),
            "spearman_naive_vs_realised_abs": spearman(naive, real),
            "share_inside_predicted_range_right_way": round(inside / len(R), 3),
            "median_pred_over_sigma_of_window": round(S.median([abs(r["mid"]) / (r["sigma"] * math.sqrt(r["window"] / 24)) for r in R]), 3)}


def timing_block(rows):
    R = [r for r in rows if r.get("peak_h") is not None and r.get("window")]
    if not R:
        return {}
    w = [r["window"] for r in R]
    pk = [r["peak_h"] for r in R]
    mx = [r["mae_max_abs_h"] for r in R]
    med_w = S.median(w)
    return {"n": len(R), "median_window_h": round(med_w, 1), "median_peak_fav_h": round(S.median(pk), 1),
            "spearman_window_vs_peak_fav_h": spearman(w, pk),
            "spearman_window_vs_time_of_largest_abs_move": spearman(w, mx),
            "mae_window_vs_peak_h": round(S.mean(abs(a - b) for a, b in zip(w, pk)), 1),
            "mae_constant_median_window_vs_peak_h": round(S.mean(abs(med_w - b) for b in pk), 1),
            "share_peak_beyond_window": round(sum(b > a for a, b in zip(w, pk)) / len(R), 3)}


def delay_block(rows):
    def q(v):
        v = sorted(v)
        if not v:
            return None
        return {"n": len(v), "p25": round(v[len(v) // 4], 2), "median": round(S.median(v), 2),
                "p75": round(v[3 * len(v) // 4], 2), "p90": round(v[int(0.9 * len(v))], 2), "max": round(v[-1], 1)}
    out = {"pub_to_detect_h": {}, "detect_to_forecast_min": {}}
    for a in ("all", "Bitcoin", "Gold"):
        rs = [r for r in rows if a == "all" or r["asset"] == a]
        out["pub_to_detect_h"][a] = q([(r["t0"] - r["tpub"]) / 3600 for r in rs])
        out["detect_to_forecast_min"][a] = q([(r["tmade"] - r["t0"]) / 60 for r in rs if r["tmade"]])
    bykind = defaultdict(list)
    for r in rows:
        bykind[r["kind"]].append((r["t0"] - r["tpub"]) / 3600)
    out["pub_to_detect_by_proof_kind"] = {k: q(v) for k, v in bykind.items()}
    # how much of the publication->+24h move happened before MINT saw it
    sh = [abs(r["pre"]) / (abs(r["pre"]) + abs(r["r24"])) for r in rows
          if r.get("pre") is not None and r.get("r24") is not None and (abs(r["pre"]) + abs(r["r24"])) > 0]
    out["share_of_abs_move_before_detection_median"] = round(S.median(sh), 3) if sh else None
    # does MINT predict continuation of the pre-detection move?
    big = [r for r in rows if r.get("pre") is not None and r["sigma"] and abs(r["pre"]) > 0.25 * r["sigma"]]
    same = [r for r in big if r["side"] * r["pre"] > 0]
    out["pre_move_alignment"] = {"n_with_pre_move_over_quarter_sigma": len(big), "prediction_same_sign_as_pre_move": len(same),
                                 "share": round(len(same) / len(big), 3) if big else None}
    for nm, sub in (("aligned", same), ("against", [r for r in big if r["side"] * r["pre"] < 0])):
        a = acc(sub, "r24")
        out["pre_move_alignment"][f"acc24_{nm}"] = [round(a[0], 3) if a[0] is not None else None, a[2]]
    return out


def group_table(rows, key_fn, okey="r24", min_n=8):
    groups = defaultdict(list)
    for r in rows:
        groups[key_fn(r)].append(r)
    out, pv = {}, {}
    for g, rs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        R = [r for r in rs if r.get(okey) is not None and r[okey] != 0]
        if len(R) < min_n:
            out[str(g)] = {"n": len(R), "note": f"fewer than {min_n}"}
            continue
        a, k, n = acc(R, okey)
        up = sum(r[okey] > 0 for r in R) / len(R)
        q = sum(r["side"] > 0 for r in R) / len(R)
        best_lazy = max(up, 1 - up)
        p = binom_p_two(k, n)
        pv[str(g)] = p
        out[str(g)] = {"n": n, "episodes": len({r["ep"] for r in R}), "mint": round(a, 3), "always_up": round(up, 3),
                       "always_down": round(1 - up, 3), "best_lazy": round(best_lazy, 3),
                       "drift_matched": round(q * up + (1 - q) * (1 - up), 3), "share_down_calls": round(1 - q, 3),
                       "mean_signed_move": round(S.mean([r["side"] * r[okey] for r in R]), 3),
                       "binom_p_vs_50": round(p, 4)}
    hp = holm(pv)
    for g in hp:
        out[g]["holm_p"] = hp[g]
    return out


def component_block(rows, okey="r24"):
    out = {}
    for nm, fn in (("final MINT", lambda r: r["side"]), ("factor rule (predict.py)", lambda r: r["rule_side"]),
                   ("library vote only", lambda r: r["lib_side"]), ("AI analysis direction", lambda r: r["ai_side"])):
        R = [r for r in rows if r.get(okey) is not None and r[okey] != 0 and fn(r) != 0]
        a = acc(R, okey, side=fn)
        if not R:
            continue
        up = sum(r[okey] > 0 for r in R) / len(R)
        q = sum(fn(r) > 0 for r in R) / len(R)
        tr = sum(fn(r) * (r["trend72"] or 0) > 0 for r in R if r.get("trend72")) / max(1, sum(1 for r in R if r.get("trend72")))
        out[nm] = {"n": a[2], "acc": round(a[0], 3), "always_down_same_rows": round(1 - up, 3), "share_down_calls": round(1 - q, 3),
                   "drift_matched": round(q * up + (1 - q) * (1 - up), 3), "binom_p_vs_50": round(binom_p_two(a[1], a[2]), 4),
                   "share_calls_same_sign_as_prior_72h_trend": round(tr, 3)}
    agree = [r for r in rows if r["rule_side"] and r["ai_side"]]
    out["agreement"] = {"ai_vs_rule_same": sum(r["rule_side"] == r["ai_side"] for r in agree), "n": len(agree),
                        "final_equals_ai": sum(r["side"] == r["ai_side"] for r in rows if r["ai_side"]),
                        "final_equals_rule": sum(r["side"] == r["rule_side"] for r in rows if r["rule_side"])}
    return out


def selection_block(rows, series, now_ts):
    """Event selection quality: is |move| after detection larger than at matched random times? By AI impact/state/htype."""
    rng = random.Random(SEED + 7)
    for r in rows:
        if r.get("r24") is None:
            continue
        s = series[r["asset"]]
        vals = []
        for _ in range(60):
            tt = r["t0"] + rng.uniform(-3.5, 3.5) * 86400
            if abs(tt - r["t0"]) < 2 * 3600 or tt + 24 * 3600 > now_ts:
                continue
            rr = s.ret(tt, tt + 24 * 3600)
            if rr is not None:
                vals.append(abs(rr))
        if vals:
            r["abn24"] = abs(r["r24"]) / S.median(vals) if S.median(vals) > 0 else None
        vals1 = []
        for _ in range(60):
            tt = r["tpub"] + rng.uniform(-3.5, 3.5) * 86400
            if abs(tt - r["tpub"]) < 2 * 3600 or tt + 3600 > now_ts:
                continue
            rr = s.ret(tt, tt + 3600)
            if rr is not None:
                vals1.append(abs(rr))
        r1p = s.ret(r["tpub"], r["tpub"] + 3600)
        if vals1 and r1p is not None and S.median(vals1) > 0:
            r["abn1_pub"] = abs(r1p) / S.median(vals1)
    out = {}
    for nm, fn in (("all", lambda r: "all"), ("ai_impact", lambda r: r["impact"]), ("state", lambda r: r["state"]),
                   ("headline_type", lambda r: r["htype"]), ("asset", lambda r: r["asset"])):
        g = defaultdict(list)
        for r in rows:
            if r.get("abn24") is not None:
                g[fn(r)].append(r)
        out[nm] = {}
        for k, rs in g.items():
            a1 = [r["abn1_pub"] for r in rs if r.get("abn1_pub") is not None]
            out[nm][str(k)] = {"n": len(rs), "median_abn_abs_move_24h_after_detection": round(S.median([r["abn24"] for r in rs]), 3),
                               "ci": cluster_boot(rs, lambda xs: S.median([x["abn24"] for x in xs])),
                               "median_abn_abs_move_1h_after_publication": round(S.median(a1), 3) if a1 else None}
    return out


def verdict_block(rows):
    c = Counter(r["verdict"] for r in rows)
    lc = Counter(r["live_verdict"] for r in rows)
    fin = [r for r in rows if r.get("verdict_final") and r["verdict"] in ("hit", "miss", "partial", "no_clear_move")]
    cc = Counter(r["verdict"] for r in fin)
    dec = cc["hit"] + cc["miss"] + cc["partial"]
    opp = Counter(r.get("opposite") for r in fin)
    out = {"rejudged_on_full_history": dict(c), "live_file_verdicts": dict(lc), "final": dict(cc),
           "site_score_hit_plus_partial_over_decided": round((cc["hit"] + cc["partial"]) / dec, 4) if dec else None,
           "strict_hit_over_hit_miss": round(cc["hit"] / (cc["hit"] + cc["miss"]), 4) if cc["hit"] + cc["miss"] else None,
           "strict_hit_over_all_final": round(cc["hit"] / len(fin), 4) if fin else None,
           "opposite_direction_strict_hit_over_hit_miss": round(opp["hit"] / (opp["hit"] + opp["miss"]), 4) if opp["hit"] + opp["miss"] else None}
    k, n = cc["hit"], cc["hit"] + cc["miss"]
    out["binom_p_hit_vs_miss"] = round(binom_p_two(k, n), 4) if n else None
    for a in ("Bitcoin", "Gold"):
        f2 = Counter(r["verdict"] for r in fin if r["asset"] == a)
        o2 = Counter(r.get("opposite") for r in fin if r["asset"] == a)
        out[a] = {"final": dict(f2), "strict_hit_over_hit_miss": round(f2["hit"] / (f2["hit"] + f2["miss"]), 3) if f2["hit"] + f2["miss"] else None,
                  "opposite_strict": round(o2["hit"] / (o2["hit"] + o2["miss"]), 3) if o2["hit"] + o2["miss"] else None}
    return out


def weekly_block(rows, okey="r24"):
    g = defaultdict(list)
    for r in rows:
        if r.get(okey) is not None and r[okey] != 0:
            g[datetime.fromtimestamp(r["t0"], timezone.utc).strftime("%G-W%V")].append(r)
    out = {}
    for wk, rs in sorted(g.items()):
        a = acc(rs, okey)
        up = sum(r[okey] > 0 for r in rs) / len(rs)
        out[wk] = {"n": len(rs), "mint": round(a[0], 3), "always_down": round(1 - up, 3),
                   "share_down_calls": round(sum(r["side"] < 0 for r in rs) / len(rs), 3)}
    return out


def attribution(r):
    """Was the outcome explained by the event, the broad trend, or noise? (heuristic, stated in AUDIT.md)"""
    if r.get("rw") is None or not r.get("sigma"):
        return "unknown"
    z = r["rw"] / (r["sigma"] * math.sqrt(r["window"] / 24))
    tr = r.get("trend7d") or 0
    if abs(z) < 1:
        return "noise (|move| < 1 sd of the window)"
    if tr and (tr > 0) == (r["rw"] > 0):
        return "broad trend (same sign as the 7-day trend before detection)"
    return "possibly event-driven (large move against or without the trend)"


def case_list(rows, correct, n=10):
    R = [r for r in rows if r.get("verdict") in (("hit",) if correct else ("miss",))]
    R.sort(key=lambda r: (-(r["prob"] or 0), -(r["agree"] or 0), r["t0"]))
    out = []
    for r in R[:n]:
        z = r["rw"] / (r["sigma"] * math.sqrt(r["window"] / 24)) if r.get("rw") is not None and r.get("sigma") else None
        out.append({"id": r["id"], "asset": r["asset"], "factor": r["factor"], "title": r["title"], "org": r["org"],
                    "published": r["earliest_report"][:16], "detected": r["first_seen"][:16],
                    "delay_h": round((r["t0"] - r["tpub"]) / 3600, 1), "direction": "up" if r["side"] > 0 else "down",
                    "prob": r["prob"], "agree_similar": f'{r["agree"]}/{r["similar"]}', "mid": r["mid"], "window_h": r["window"],
                    "by": r["by"], "basis": r["basis"], "reason": r["reason"][:260], "similar": r["similar_list"],
                    "lens_notes": r["lens_notes"], "verdict": r["verdict"],
                    "pre_move": round(r["pre"], 2) if r.get("pre") is not None else None,
                    "r24": round(r["r24"], 2) if r.get("r24") is not None else None,
                    "rw": round(r["rw"], 2) if r.get("rw") is not None else None, "z_window": round(z, 2) if z is not None else None,
                    "trend7d_before": round(r["trend7d"], 2) if r.get("trend7d") is not None else None,
                    "trend24_before": round(r["trend24"], 2) if r.get("trend24") is not None else None,
                    "matched_random_acc_window": round(r.get("_matched_rw"), 2) if r.get("_matched_rw") is not None else None,
                    "htype": r["htype"], "attribution": attribution(r)})
    return out


def library_block(events):
    """What does the library actually learn from? Share of similar-event votes that are MINT's own events, and how much
    of those own events' d1 (measured from PUBLICATION) had already happened before MINT detected them."""
    own = [e for e in events if ((e.get("outcome") or {}).get("d1") or {}).get("move") is not None]
    pre_share = []
    for e in own:
        o = e["outcome"]
        d1 = o["d1"]["move"]
        pre = o.get("moved_before_mint")
        if pre is not None and abs(d1) >= 0.1:
            pre_share.append(pre / d1)
    sims = [x for e in events for x in ((e.get("prediction") or {}).get("similar") or [])]
    src = Counter(x.get("source", "?")[:8] for x in sims)
    d1s = [x["d1"] for x in sims if x.get("d1") is not None]
    return {"own_events_with_d1": len(own), "similar_votes_by_source": dict(src),
            "share_similar_votes_down": round(sum(d < 0 for d in d1s) / len(d1s), 3) if d1s else None,
            "own_d1_fraction_already_moved_before_detection_median": round(S.median(pre_share), 3) if pre_share else None,
            "own_d1_same_sign_as_pre_detection_move": round(sum(1 for x in pre_share if x > 0) / len(pre_share), 3) if pre_share else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="origin/main")
    args = ap.parse_args()
    events = load_events(args.ref)
    series, snaps = {}, {}
    for a, nm in (("Bitcoin", "bitcoin"), ("Gold", "gold")):
        pts, snaps[a] = load_prices(args.ref, nm)
        series[a] = Series(pts)
    now_ts = min(series[a].t[-1] for a in series)
    rows, excluded = build_rows(events, series, now_ts)
    ep = episodes(rows)
    for r in rows:
        r["ep"] = ep[r["id"]]
        r["correct_w"] = None if r.get("rw") in (None, 0) else (r["side"] * r["rw"] > 0)
        r["correct_24"] = None if r.get("r24") in (None, 0) else (r["side"] * r["r24"] > 0)
        r["strict_hit"] = None if not r.get("verdict_final") or r["verdict"] not in ("hit", "miss", "partial", "no_clear_move") \
            else r["verdict"] == "hit"

    res = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "ref": args.ref,
           "price_series": {a: {"snapshots": snaps[a], "points": len(series[a].t),
                                "from": datetime.fromtimestamp(series[a].t[0], timezone.utc).isoformat(),
                                "to": datetime.fromtimestamp(series[a].t[-1], timezone.utc).isoformat()} for a in series},
           "events_total": len(events), "excluded": dict(excluded), "live_forecasts": len(rows),
           "episodes": len(set(ep.values())),
           "by_asset_counts": dict(Counter(r["asset"] for r in rows)),
           "direction_counts": {f"{a} {d}": c for (a, d), c in Counter((r["asset"], "up" if r["side"] > 0 else "down") for r in rows).items()},
           "first_forecast": min(r["first_seen"] for r in rows), "last_forecast": max(r["first_seen"] for r in rows)}

    res["direction"] = {}
    for scope in ("all", "Bitcoin", "Gold"):
        rs = [r for r in rows if scope == "all" or r["asset"] == scope]
        res["direction"][scope] = {k: direction_block(rs, k, series, now_ts) for k in ("r1", "r4", "r24", "r72", "rw")}
    allp = {f"{s}/{k}": res["direction"][s][k].get("binom_p_vs_50") for s in res["direction"] for k in res["direction"][s]}
    res["direction_holm"] = holm(allp)
    res["mint_verdicts"] = verdict_block(rows)
    res["brier"] = {"direction_at_window": brier_block(rows, "correct_w"), "direction_at_24h": brier_block(rows, "correct_24"),
                    "mint_strict_hit": brier_block(rows, "strict_hit")}
    for a in ("Bitcoin", "Gold"):
        res["brier"][f"{a}_direction_at_window"] = brier_block([r for r in rows if r["asset"] == a], "correct_w")
    res["magnitude"] = {s: magnitude_block([r for r in rows if s == "all" or r["asset"] == s]) for s in ("all", "Bitcoin", "Gold")}
    res["timing"] = {s: timing_block([r for r in rows if s == "all" or r["asset"] == s]) for s in ("all", "Bitcoin", "Gold")}
    res["delay"] = delay_block(rows)
    ab = Counter(e["asset"] for e in events if (e.get("prediction") or {}).get("direction") not in ("up", "down")
                 and not e.get("market_triggered"))
    res["abstention"] = {"abstained_events": dict(ab), "news_events": sum(1 for e in events if not e.get("market_triggered")),
                         "note": "PREDICT_INSTRUCTIONS and ANALYSE_INSTRUCTIONS force the AI to choose up or down"}
    res["by_factor_24h"] = group_table(rows, lambda r: f'{r["asset"][:4]} {r["factor"]}')
    res["by_factor_window"] = group_table(rows, lambda r: f'{r["asset"][:4]} {r["factor"]}', okey="rw")
    res["by_source_24h"] = group_table(rows, lambda r: r["org"])
    res["by_proof_kind_24h"] = group_table(rows, lambda r: r["kind"])
    res["by_state_24h"] = group_table(rows, lambda r: r["state"])
    res["by_headline_type_24h"] = group_table(rows, lambda r: r["htype"])
    res["by_method_24h"] = group_table(rows, lambda r: r["by"])
    res["by_ai_confidence_24h"] = group_table(rows, lambda r: r["confidence"])
    res["by_delay_24h"] = group_table(rows, lambda r: ("<1h" if r["t0"] - r["tpub"] < 3600 else "1-4h" if r["t0"] - r["tpub"] < 4 * 3600
                                                       else "4-12h" if r["t0"] - r["tpub"] < 12 * 3600 else ">12h"))
    res["by_trend_relation_24h"] = group_table(rows, lambda r: "with 7d trend" if (r["trend7d"] or 0) * r["side"] > 0 else "against 7d trend")
    def lens_key(r):
        ls = r.get("lens_scores") or {}
        v = [ls.get(k) for k in ("volume", "buy_sell") if ls.get(k) is not None]
        if not v:
            return "no lens data"
        a, d = sum(x > 0.5 for x in v), sum(x < 0.5 for x in v)
        return "lenses agree" if a > d else "lenses disagree" if d > a else "lenses neutral"
    res["by_lens_agreement_24h"] = group_table(rows, lens_key)
    res["by_pre_move_24h"] = group_table(rows, lambda r: "no pre-move (<0.25 sd)" if r.get("pre") is None or abs(r["pre"]) <= 0.25 * r["sigma"]
                                         else "predicts continuation of pre-detection move" if r["side"] * r["pre"] > 0
                                         else "predicts reversal of pre-detection move")
    # the market lenses as a stand-alone direction signal (sum of volume + buy/sell votes recorded at forecast time)
    lens_rows = []
    for r in rows:
        v = sum((r["lens_votes"] or {}).get(k) or 0 for k in ("volume", "buy_sell"))
        r["lens_side"] = 1 if v > 0 else -1 if v < 0 else 0
    res["lens_signal"] = {}
    for okey in ("r4", "r24", "rw"):
        R = [r for r in rows if r["lens_side"] and r.get(okey) not in (None, 0)]
        a = acc(R, okey, side=lambda r: r["lens_side"])
        up = sum(r[okey] > 0 for r in R) / len(R) if R else None
        dis = [r for r in R if r["lens_side"] != r["side"]]
        res["lens_signal"][okey] = {"n": a[2], "episodes": len({r["ep"] for r in R}), "lens_acc": round(a[0], 3) if a[0] else None,
                                    "reverse_lens_acc": round(1 - a[0], 3) if a[0] else None,
                                    "always_down_same_rows": round(1 - up, 3) if up is not None else None,
                                    "binom_p": binom_p_two(a[1], a[2]) if a[2] else None,
                                    "ci_reverse_minus_always_down": cluster_boot(R, lambda rs: (1 - acc(rs, okey, side=lambda x: x["lens_side"])[0]) - sum(x[okey] < 0 for x in rs) / len(rs)),
                                    "mint_when_lens_disagrees": [round(acc(dis, okey)[0], 3) if dis else None, len(dis)],
                                    "share_lens_vote_same_sign_as_prior_24h_move": round(sum(r["lens_side"] * (r["trend24"] or 0) > 0 for r in R) / len(R), 3) if R else None}
    # novelty: does an earlier event (any state) of the same asset+factor in the previous 7 days share >= 2 key words?
    from supervisor import key_words, GENERIC
    prior = sorted(((ts(e["first_seen"]), e["asset"], e["factor"], set(key_words(e.get("title", ""))) - GENERIC) for e in events),
                   key=lambda x: x[0])
    for r in rows:
        kw = set(key_words(r["title"])) - GENERIC
        r["repeat"] = any(t < r["t0"] and r["t0"] - t <= 7 * 86400 and a == r["asset"] and f == r["factor"] and len(kw & w) >= 2
                          for t, a, f, w in prior)
    res["by_novelty_24h"] = group_table(rows, lambda r: "repeats a theme seen in the past 7 days" if r["repeat"] else "new theme")
    res["components_24h"] = component_block(rows)
    res["components_window"] = component_block(rows, "rw")
    res["selection"] = selection_block(rows, series, now_ts)
    res["weekly_24h"] = weekly_block(rows)
    res["library"] = library_block(events)
    res["headline_types"] = dict(Counter(r["htype"] for r in rows))
    pw = [r for r in rows if r["htype"] == "price-move report" and r.get("pre") is not None]
    res["price_wrap_follow_pre_move"] = {"n": len(pw), "prediction_same_sign_as_pre_move": sum(1 for r in pw if r["side"] * r["pre"] > 0)}
    res["cases_confident_correct"] = case_list(rows, True)
    res["cases_confident_wrong"] = case_list(rows, False)
    # integrity: was any forecast frozen long after detection?
    late = [r for r in rows if r["tmade"] and r["tmade"] - r["t0"] > 3600]
    res["integrity"] = {"forecast_made_over_1h_after_detection": len(late),
                        "forecast_sign_differs_from_direction": sum(1 for r in rows if r["mid"] and (r["mid"] > 0) != (r["side"] > 0)),
                        "live_verdict_no_price_repaired": sum(1 for r in rows if r["live_verdict"] == "no_price")}
    OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    d = res["direction"]["all"]["r24"]
    print(f"live forecasts {len(rows)} ({res['episodes']} episodes). 24h: MINT {d.get('mint')} vs always-down {d.get('always_down')} "
          f"drift-matched {d.get('drift_matched_expected')} matched-random {d.get('matched_random_time')} perm p {d.get('perm_p_circular_shift')}")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
