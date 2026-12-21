"""Stage 6: scheduled macro events with genuine surprise (Kalshi consensus vs settled actual), daily granularity.
Re-uses research/stage5/kalshi.json and the Stage-5 parsing rules (implied median from the strike ladder; FOMC expected change).
Point-in-time standardisation: z = s / sd_t, where sd_t is a shrinkage estimate from PRIOR surprises of the same type only
(prior sd fixed ex ante: CPI/core 0.1pp, NFP 75k, FOMC 10bp; prior weight 5 observations). Sign convention: positive = hawkish
(hotter inflation, stronger payrolls, bigger hike / smaller cut). CPI and core CPI release together: the event-day surprise is
the mean of the available z's. Output: data/events.json (one row per release day)."""
import os, re, json, numpy as np
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../..")
NY = ZoneInfo("America/New_York"); K = json.load(open(ROOT + "/research/stage5/kalshi.json"))
PRIOR_SD = {"CPI": 0.1, "CORE": 0.1, "NFP": 75000.0, "FOMC": 10.0}; PRIOR_N = 5

def fed_delta(txt):
    t = (txt or "").lower()
    if "maintain" in t or "hold" in t or "no change" in t: return 0
    m = re.search(r"(\d+)", t); n = int(m.group(1)) if m else 25
    if ">" in t: n = n + 25
    return n if "hike" in t or "raise" in t else -n if "cut" in t else None

def num(x):
    try: return float(str(x).replace(",", "").replace("%", "").replace("K", "e3"))
    except ValueError: return None

def raw_events():
    EVT = []
    for et, e in K.items():
        for m in e["markets"]:
            if m["type"] is None and (m["label"] or "").startswith("Above"):
                m["type"] = "greater"; m["floor"] = num(re.sub(r"[^0-9.\-]", "", m["label"]))
        val = next((m["value"] for m in e["markets"] if m["value"]), None)
        ms = [m for m in e["markets"] if m["p"] is not None]
        if not ms: continue
        close = min(datetime.fromisoformat(m["close"].replace("Z", "+00:00")) for m in e["markets"])
        if e["series"] == "KXFEDDECISION":
            ps = [(fed_delta(m["label"]), m["p"]) for m in ms if fed_delta(m["label"]) is not None]
            if not ps: continue
            tot = sum(p for _, p in ps); exp = sum(d_ * p for d_, p in ps) / tot
            yes = [m for m in e["markets"] if m["result"] == "yes"]
            act = fed_delta(yes[0]["label"]) if yes else fed_delta(val); d = close.astimezone(NY).date()
            if act is None: continue
            EVT.append({"type": "FOMC", "et": et, "date": d.isoformat(), "rel": datetime(d.year, d.month, d.day, 14, 0, tzinfo=NY), "s": act - exp})
        else:
            gr = sorted([(m["floor"], m["p"]) for m in ms if m["type"] == "greater" and m["floor"] is not None])
            act = num(val)
            if len(gr) < 2 or act is None: continue
            ks = np.array([k for k, _ in gr], float); P = np.minimum.accumulate(np.clip([p for _, p in gr], 0, 1))
            if P[0] < 0.5: med = ks[0]
            elif P[-1] > 0.5: med = ks[-1]
            else:
                j = int(np.argmax(P < 0.5)); k0, k1, p0, p1 = ks[j - 1], ks[j], P[j - 1], P[j]
                med = k0 + (p0 - 0.5) / (p0 - p1) * (k1 - k0) if p0 != p1 else (k0 + k1) / 2
            d = close.astimezone(NY).date(); rel = datetime(d.year, d.month, d.day, 8, 30, tzinfo=NY)
            if not (timedelta(0) <= rel - close <= timedelta(hours=6)): continue
            EVT.append({"type": {"KXCPI": "CPI", "KXCPICORE": "CORE", "KXPAYROLLS": "NFP"}[e["series"]], "et": et, "date": d.isoformat(), "rel": rel, "s": act - med})
    return sorted(EVT, key=lambda e: e["rel"])

def build():
    EVT = raw_events(); hist = {t: [] for t in PRIOR_SD}
    for e in EVT:                                    # chronological, PIT shrinkage sd
        h = hist[e["type"]]; n = len(h)
        var = (sum(x * x for x in h) + PRIOR_N * PRIOR_SD[e["type"]] ** 2) / (n + PRIOR_N)
        e["z"] = e["s"] / np.sqrt(var); h.append(e["s"])
    days = {}
    for e in EVT:
        k = (e["date"], "INFL" if e["type"] in ("CPI", "CORE") else e["type"])
        days.setdefault(k, []).append(e)
    out = []
    for (d, cat), es in sorted(days.items()):
        out.append({"date": d, "cat": cat, "z": float(np.mean([e["z"] for e in es])), "parts": {e["type"]: round(float(e["z"]), 3) for e in es},
                    "release_utc": es[0]["rel"].astimezone(timezone.utc).isoformat()})
    json.dump(out, open(HERE + "/data/events.json", "w"), indent=0)
    return out

if __name__ == "__main__":
    ev = build(); dev = [e for e in ev if e["date"] < "2025-07-01"]
    print(len(ev), "event days;", len(dev), "dev; first", dev[0]["date"], "last dev", dev[-1]["date"])
    from collections import Counter; print(Counter(e["cat"] for e in dev)); print("median dev date", dev[len(dev) // 2]["date"])
