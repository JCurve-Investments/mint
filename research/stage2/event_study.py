"""MINT Stage 2, part A: event study on MINT's own timestamped events. READ-ONLY research.

Inputs : data/seen_events.json (MINT's events: publication time = earliest_report, detection time = first_seen),
         Kraken Futures 1-minute trade candles (min.pkl).
Control: for every event window, the same-length window starting at the SAME minute of the day on each of the 14 days
         before and after -> removes intraday seasonality. MINT has events on almost every day, so control days are
         NOT news-free: the ratio asks 'is the time right after THIS publication unusual vs the same clock time on
         other days', which is the relevant question for a trader.
Clusters: events of one asset first published within 2 hours of each other are ONE market episode (counted once).
Limits : publication times come from news feeds and cannot be independently verified; a pre-publication placebo test
         shows whether moves start before the stated time.
"""
import json, pickle, re, random, statistics as S, collections
import numpy as np
from datetime import datetime, timedelta, timezone

D = "research/stage2/"
EV = json.load(open("data/seen_events.json"))["events"]
M = pickle.load(open(D + "min.pkl", "rb"))
SYM = {"Bitcoin": "PF_XBTUSD", "Gold": "PF_PAXGUSD"}
rng = random.Random(7)

# ---- minute price arrays: price(t) = close of the last COMPLETED minute bar at time t
PX = {}
for a, s in SYM.items():
    c = M[s]; t0 = c[0][0]
    arr = np.full(int((c[-1][0] - t0).total_seconds() // 60) + 1, np.nan)
    for t, o, h, l, cl in c:
        arr[int((t - t0).total_seconds() // 60)] = cl
    # forward-fill short gaps (<= 5 min); longer gaps stay NaN
    last, gap = np.nan, 0
    for i in range(len(arr)):
        if np.isnan(arr[i]):
            gap += 1
            if gap <= 5: arr[i] = last
        else: last, gap = arr[i], 0
    PX[a] = (t0, arr)


def price(a, t):
    t0, arr = PX[a]; i = int((t - t0).total_seconds() // 60) - 1
    return arr[i] if 0 <= i < len(arr) else np.nan


def ret(a, t1, t2):
    p1, p2 = price(a, t1), price(a, t2)
    return np.log(p2 / p1) if p1 > 0 and p2 > 0 else np.nan


P = lambda s: datetime.fromisoformat(s)
SURPRISE = re.compile(r"\b(unexpected\w*|surpris\w*|than expected|than forecast|beats?|misses|missed|tops? (estimates|forecasts|expectations)|"
                      r"above (estimates|forecasts|expectations)|below (estimates|forecasts|expectations)|hotter|cooler|stronger-than|weaker-than|shock\w*)\b", re.I)


def rows():
    out = []
    for e in EV:
        if e.get("market_triggered"): continue                      # triggered BY a price move: would be circular
        a = e["asset"]; t_pub = P(e["earliest_report"]); t_det = P(e["first_seen"])
        if t_pub < PX[a][0] + timedelta(days=2): continue
        p = e.get("prediction") or {}; an = e.get("analysis") or {}; dc = e.get("decision") or {}
        f = (p.get("forecast") or {})
        out.append({"id": e["id"], "asset": a, "factor": e["factor"], "state": e["state"], "t_pub": t_pub, "t_det": t_det,
                    "lag_h": (t_det - t_pub).total_seconds() / 3600, "title": e["title"],
                    "surprise": bool(SURPRISE.search(e["title"])),
                    "mint_dir": {"up": 1, "down": -1}.get(p.get("direction")), "llm_dir": {"up": 1, "down": -1}.get(an.get("direction")),
                    "llm_conf": an.get("confidence"), "impact": dc.get("impact"), "prob": f.get("probability"),
                    "rejudged": "made after the event" in (f.get("note") or "")})
    out.sort(key=lambda r: (r["asset"], r["t_pub"]))
    cid, last = 0, {}
    for r in out:                                                    # 2-hour clusters per asset
        if r["asset"] in last and (r["t_pub"] - last[r["asset"]][0]).total_seconds() <= 7200:
            r["cluster"] = last[r["asset"]][1]
        else:
            cid += 1; r["cluster"] = cid
        last[r["asset"]] = (r["t_pub"], r["cluster"])
    return out


R = rows()
EVENT_DAYS = collections.defaultdict(set)
for r in R: EVENT_DAYS[r["asset"]].add(r["t_pub"].date())


def control_abs(a, t, mins):
    """Median |return| of same-length windows at the same minute of day, +-14 days."""
    vals = []
    for k in list(range(-14, 0)) + list(range(1, 15)):
        tc = t + timedelta(days=k)
        x = ret(a, tc, tc + timedelta(minutes=mins))
        if np.isfinite(x): vals.append(abs(x))
    return np.median(vals) if len(vals) >= 8 else np.nan


def cluster_boot(values_by_cluster, n=2000):
    keys = list(values_by_cluster);
    if len(keys) < 5: return None
    means = []
    for _ in range(n):
        smp = [values_by_cluster[rng.choice(keys)] for _ in keys]
        means.append(np.mean(smp))
    return [round(float(np.percentile(means, 2.5)), 3), round(float(np.percentile(means, 97.5)), 3)]


def abn_ratio(rows_, anchor, start_min, mins):
    """Mean log(|event move| / |control move|), one value per cluster (its first event)."""
    seen = {}
    for r in rows_:
        if r["cluster"] in seen: continue
        t = r[anchor] + timedelta(minutes=start_min)
        x = ret(r["asset"], t, t + timedelta(minutes=mins)); c = control_abs(r["asset"], t, mins)
        if np.isfinite(x) and np.isfinite(c) and c > 0:
            seen[r["cluster"]] = np.log(max(abs(x), 1e-6) / c)
    if len(seen) < 5: return None
    v = np.array(list(seen.values()))
    return {"clusters": len(v), "ratio": round(float(np.exp(v.mean())), 2), "ci95": [round(float(np.exp(z)), 2) for z in cluster_boot(seen)]}


if __name__ == "__main__":
    live = [r for r in R if not r["rejudged"]]
    print(f"events used {len(R)} (excluded market-triggered), clusters {len({r['cluster'] for r in R})}")
    print("\n== A1. Is anything unusual happening around publication? (abnormal |move| ratio, 1.00 = normal; CI by episode)")
    for nm, s, m in (("4h-1h BEFORE publication", -240, 180), ("1h BEFORE publication", -60, 60), ("first 15 min after", 0, 15),
                     ("first hour after", 0, 60), ("hours 1-4 after", 60, 180), ("hours 4-24 after", 240, 1200)):
        print(f"  {nm:28s}", abn_ratio(R, "t_pub", s, m))
    print("\n== A2. By event category (first hour after publication, and 4-24h after)")
    for f in sorted({r["factor"] for r in R}):
        x = [r for r in R if r["factor"] == f]
        print(f"  {f:6s} n_events={len(x):3d}", "| 0-1h:", abn_ratio(x, "t_pub", 0, 60), "| 4-24h:", abn_ratio(x, "t_pub", 240, 1200))
    print("\n== A3. 'Surprise' wording (proxy: headline says unexpected/than expected/beats/misses...; NOT consensus data)")
    for nm, fn in (("surprise wording", lambda r: r["surprise"]), ("no surprise wording", lambda r: not r["surprise"])):
        x = [r for r in R if fn(r)]
        print(f"  {nm:20s} n={len(x):3d}", "| 0-1h:", abn_ratio(x, "t_pub", 0, 60), "| 1-24h:", abn_ratio(x, "t_pub", 60, 1380))
    print("\n== A4. By AI-rated impact")
    for imp in ("high", "medium", "low"):
        x = [r for r in R if r["impact"] == imp]
        if x: print(f"  impact {imp:7s} n={len(x):3d}", "| 0-1h:", abn_ratio(x, "t_pub", 0, 60), "| 1-24h:", abn_ratio(x, "t_pub", 60, 1380))
    print("\n== A5. Reaction speed and what is left at DETECTION (episodes detected 15 min - 24 h after publication)")
    late = [r for r in R if 0.25 <= r["lag_h"] <= 24]
    print("  episodes:", len({r['cluster'] for r in late}))
    print("  publication -> +1h          ", abn_ratio(late, "t_pub", 0, 60))
    print("  detection   -> +1h          ", abn_ratio(late, "t_det", 0, 60))
    print("  detection   -> +24h         ", abn_ratio(late, "t_det", 0, 1440))
    # share of the publication->+24h move that already happened at detection, in the eventual direction
    sh = []
    for r in late:
        full = ret(r["asset"], r["t_pub"], r["t_pub"] + timedelta(hours=24)); pre = ret(r["asset"], r["t_pub"], r["t_det"])
        if np.isfinite(full) and np.isfinite(pre) and abs(full) > 1e-4: sh.append(pre / full)
    print(f"  share of the 24h move already done at detection: median {np.median(sh):.0%} (n={len(sh)})")
    pickle.dump(R, open(D + "rows.pkl", "wb"))
