"""Stage 5: GENUINE-SURPRISE test with free market-implied consensus (Kalshi). Backtest only, paper research.
Consensus = Kalshi's last pre-release implied median (CPI headline MoM, core CPI MoM, nonfarm payrolls) or implied expected
rate change (FOMC). Actual = Kalshi's official settled value. Surprise z = (actual - consensus) / train std of surprises.
PRE-REGISTERED QUESTION: does the sign of the surprise predict the move AFTER the first 5 minutes (entry 6 min after the
release, i.e. 1-minute execution delay), over 15 min / 1 h / 4 h / 24 h, net of 0.18% costs, on held-out events?
Response sign per (release type, asset, horizon) is estimated on TRAIN events (before 2025-01-01) only; test = 2025-01-01 on.
Measure check: the surprise must explain the FIRST 5 minutes (where theory says it is priced), else the measure is wrong.
Also compared: the Stage-3 market-implied proxy (sign of the first-5-minute move) on the same events."""
import os, json, numpy as np, re, sys
os.environ["MINT_LONG"] = "1"; sys.path.insert(0, "/tmp/claude-0/s/829126457879/scratchpad/stage3")
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import common as C
NY = ZoneInfo("America/New_York"); K = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/kalshi.json"))
SPLIT = datetime(2025, 1, 1, tzinfo=timezone.utc); DEAD = 0.25
FED = {"H26": 50, "H25": 25, "H0": 0, "C25": -25, "C26": -50}
def fed_delta(txt):
    t = (txt or "").lower()
    if "maintain" in t or "hold" in t or "no change" in t: return 0
    m = re.search(r"(\d+)", t); n = int(m.group(1)) if m else 25
    if ">" in t: n = n + 25
    return n if "hike" in t or "raise" in t else -n if "cut" in t else None
def num(x):
    try: return float(str(x).replace(",", "").replace("%", "").replace("K", "e3"))
    except ValueError: return None
EVT = []
for et, e in K.items():
    for m in e["markets"]:                       # older markets carry no strike_type: 'Above X%' is the same 'greater' contract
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
        rel = datetime(d.year, d.month, d.day, 14, 0, tzinfo=NY)
        if act is None: continue
        EVT.append({"type": "FOMC", "et": et, "rel": rel, "cons": exp, "act": act, "s": act - exp, "close": close})
    else:
        gr = sorted([(m["floor"], m["p"]) for m in ms if m["type"] == "greater" and m["floor"] is not None])
        act = num(val)
        if len(gr) < 2 or act is None: continue
        ks = np.array([k for k, _ in gr], float); P = np.minimum.accumulate(np.clip([p for _, p in gr], 0, 1))   # P(X > k), forced non-increasing
        if P[0] < 0.5: med = ks[0]
        elif P[-1] > 0.5: med = ks[-1]
        else:
            j = int(np.argmax(P < 0.5)); k0, k1, p0, p1 = ks[j - 1], ks[j], P[j - 1], P[j]
            med = k0 + (p0 - 0.5) / (p0 - p1) * (k1 - k0) if p0 != p1 else (k0 + k1) / 2
        d = close.astimezone(NY).date(); rel = datetime(d.year, d.month, d.day, 8, 30, tzinfo=NY)
        if not (timedelta(0) <= rel - close <= timedelta(hours=6)): continue
        EVT.append({"type": {"KXCPI": "CPI", "KXCPICORE": "CORE", "KXPAYROLLS": "NFP"}[e["series"]], "et": et, "rel": rel, "cons": med, "act": act, "s": act - med, "close": close})
for t in {e["type"] for e in EVT}:
    tr = [e["s"] for e in EVT if e["type"] == t and e["rel"] < SPLIT]; sd = np.std(tr) if len(tr) > 3 else np.std([e["s"] for e in EVT if e["type"] == t])
    for e in EVT:
        if e["type"] == t: e["z"] = e["s"] / sd if sd else 0
A = {"BTC": "PF_XBTUSD", "Gold": "PF_PAXGUSD"}
def mv(s, i, j):
    p = C.PX[s]; return np.log(p[j] / p[i]) if 0 <= i < j < len(p) and p[i] > 0 and p[j] > 0 else np.nan
res = {"events": {t: {"train": sum(1 for e in EVT if e["type"] == t and e["rel"] < SPLIT), "test": sum(1 for e in EVT if e["type"] == t and e["rel"] >= SPLIT)} for t in sorted({e["type"] for e in EVT})}}
# 1) measure check: surprise vs first-5-minute move
chk = {}
for t in sorted({e["type"] for e in EVT}):
    for a, s in A.items():
        x = [(e["z"], mv(s, C.idx(e["rel"]), C.idx(e["rel"]) + 5)) for e in EVT if e["type"] == t]; x = [(z, r) for z, r in x if not np.isnan(r)]
        if len(x) > 5: chk[f"{t} {a}"] = {"n": len(x), "corr_z_first5": round(float(np.corrcoef(*zip(*x))[0, 1]), 2)}
res["measure_check"] = chk
# 2) pre-registered trading test
out = {}
for H in (15, 60, 240, 1440):
    for a, s in A.items():
        tr_all = {"surprise": [], "proxy_first5": []}
        for t in sorted({e["type"] for e in EVT}):
            ev = [e for e in EVT if e["type"] == t and abs(e["z"]) >= DEAD]
            i0 = lambda e: C.idx(e["rel"])
            post = lambda e: mv(s, i0(e) + 6, i0(e) + 6 + H)
            trn = [(np.sign(e["z"]), post(e)) for e in ev if e["rel"] < SPLIT]; trn = [(z, r) for z, r in trn if not np.isnan(r)]
            beta = np.sign(sum(z * r for z, r in trn)) if trn else 0
            f5 = lambda e: mv(s, i0(e), i0(e) + 5)
            trn5 = [(np.sign(f5(e)), post(e)) for e in EVT if e["type"] == t and e["rel"] < SPLIT]; trn5 = [(z, r) for z, r in trn5 if not np.isnan(r) and z != 0]
            beta5 = np.sign(sum(z * r for z, r in trn5)) if trn5 else 0
            for e in [e for e in EVT if e["type"] == t and e["rel"] >= SPLIT]:
                if abs(e["z"]) >= DEAD and beta:
                    x = C.trade(s, i0(e) + 6, H, int(beta * np.sign(e["z"])))
                    if x is not None: tr_all["surprise"].append((i0(e) + 6, x))
                sg = np.sign(f5(e))
                if sg and beta5:
                    x = C.trade(s, i0(e) + 6, H, int(beta5 * sg))
                    if x is not None: tr_all["proxy_first5"].append((i0(e) + 6, x))
            out.setdefault(f"H={H} {a}", {})[f"beta {t}"] = (int(beta), len(trn))
        for k, v in tr_all.items(): out[f"H={H} {a}"][k] = C.metrics(v)
res["test"] = out
json.dump(res, open(os.path.dirname(os.path.abspath(__file__)) + "/true_surprise.json", "w"), indent=1, default=str)
print(json.dumps(res["events"])); print(json.dumps(res["measure_check"]))
for k, v in out.items():
    print(k, {t: v[t] for t in v if t.startswith("beta")}, "| SURPRISE", {x: v["surprise"].get(x) for x in ("n", "mean_bp", "ci_bp", "hit", "sharpe")}, "| PROXY", {x: v["proxy_first5"].get(x) for x in ("n", "mean_bp", "ci_bp")})
