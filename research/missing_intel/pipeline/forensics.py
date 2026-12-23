#!/usr/bin/env python3
"""MI-1 Track B: pipeline forensics on MINT's own live record. ALREADY SEEN, SMALL SAMPLE. Audits decisions already made;
tunes nothing. Read-only on MINT.

Run: python3 forensics.py [path to a checkout of main]     (about a minute; writes results.json and table.csv here)
Inputs: main's data/seen_events.json, data/prices.json, paper/validation/*, plus inputs/ (hourly prices rebuilt from the
git history of main's data/price_history_*.json; labels merged from the V2 reader branch)."""
import bisect, collections, copy, csv, glob, json, math, os, subprocess, sys
from datetime import datetime, timezone
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
MINT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mint"
sys.dont_write_bytecode = True
sys.path.insert(0, MINT)
from paper import unified_learn as L  # noqa: E402
COST, B, SEED = 0.18, 4000, 20261223
RNG = np.random.default_rng(SEED)
P = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() if s else None
iso = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
J = lambda p: json.load(open(os.path.join(MINT, p), encoding="utf-8"))
JL = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
r_ = lambda x, n=4: None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), n)

# ------------------------------------------------------------------ load
EV = {e["id"]: e for e in J("data/seen_events.json")["events"]}
JR = J("paper/validation/gates/opportunities.json")["items"]
LED = [r for f in sorted(glob.glob(f"{MINT}/paper/validation/ledger/*.jsonl")) for r in JL(f)]
UL = {p: JL(f"{MINT}/paper/validation/{d}/ledger.jsonl") for p, d in (("U", "unified"), ("UB", "unified_btc"), ("UG", "unified_gold"))}
STATE = J("paper/validation/state/state.json")
LAB = {r["id"]: r for r in csv.DictReader(open(f"{HERE}/inputs/labels_merged.csv"))}
PX = {}
for a in ("Bitcoin", "Gold"):
    d = {int(r["ms"]) / 1e3: float(r["price"]) for r in csv.DictReader(open(f"{HERE}/inputs/hourly_prices_from_git.csv")) if r["asset"] == a}
    d.update({P(r["time"]): r[a] for r in J("data/prices.json") if r.get(a)})
    k = np.array(sorted(d)); PX[a] = (k, np.array([d[x] for x in k]))


def px(a, t):
    k, v = PX[a]
    return float(np.interp(t, k, v)) if k[0] <= t <= k[-1] else None


mv = lambda a, t0, t1: None if px(a, t0) is None or px(a, t1) is None else 100 * (px(a, t1) / px(a, t0) - 1)


def sim(a, side, t0, t1, T, S, entry=None):
    """Bracket trade on MINT's own price series (hourly to 5 Dec, 5-minute after). Gross %. Stop first."""
    k, v = PX[a]
    e = entry or px(a, t0)
    i, j = bisect.bisect_right(k, t0), bisect.bisect_right(k, t1)
    m = side * 100 * (np.r_[v[i:j], px(a, min(t1, k[-1]))] / e - 1)
    s, g = np.flatnonzero(m <= -S), np.flatnonzero(m >= T)
    s, g = (s[0] if len(s) else 10**9), (g[0] if len(g) else 10**9)
    return -S if s <= g and s < 10**9 else T if g < 10**9 else float(m[-1])


def boot(x, cl, q=(5, 95)):
    """Mean and its 90% range, resampling whole clusters."""
    x = np.asarray(x, float); ok = np.isfinite(x); x = x[ok]; cl = np.asarray(cl, object)[ok]
    if not len(x):
        return dict(n=0)
    u, ix = np.unique(cl.astype(str), return_inverse=True)
    s, c = np.bincount(ix, x), np.bincount(ix)
    w = np.random.default_rng(SEED).multinomial(len(u), np.ones(len(u)) / len(u), size=B)   # same seed per call: stable ranges
    m = (w @ s) / (w @ c)
    return dict(mean=r_(x.mean()), ci90=[r_(v) for v in np.percentile(m, q)], n=int(len(x)), episodes=int(len(u)))


# ------------------------------------------------------------------ forecasts
FC = []
for k in sorted(set(EV) | set(JR)):
    e, j = EV.get(k), JR.get(k)
    f = ((e or {}).get("prediction") or {}).get("forecast") if e else None
    if e and (not f or f.get("note") or e["prediction"].get("direction") not in ("up", "down")) and not j:
        continue
    if not e and not j:
        continue
    r = dict(id=k)
    if j:
        r.update(asset=j["asset"], dir=j["direction"], made=P(j["made"]), win=j["window_h"], state=j["state"], factor=j["factor"],
                 title=j["title"], p=j["probability"], size=j["forecast_pct"], T=j["trade"]["target_pct"], S=j["trade"]["stop_pct"],
                 gross=j["trade"]["gross_pct"], net=j["trade"]["net_pct"], why=j["trade"]["exit_reason"], mend=j["trade"]["move_to_window_end_pct"],
                 hours=j["trade"]["hours"], sigw=j["features"]["sigma_window_pct"], done_j=j["features"]["done_before_pct"], age_j=j["features"]["news_age_min"],
                 src_j=j["sources"], ev=j["ex_ante_ev_pct"], gates=j["gates"])
    else:
        r.update(asset=e["asset"], dir=e["prediction"]["direction"], made=P(f["made"]), win=f["window_hours"], state=e["state"], factor=e["factor"],
                 title=e["title"][:160], p=f["probability"], size=abs(f["mid"]))
    r["side"] = 1 if r["dir"] == "up" else -1
    r["mkt"] = bool(e and e.get("market_triggered"))
    if e:
        S0 = [s for s in e["sources"] if P(s.get("found_at")) and P(s["found_at"]) <= r["made"] + 1]
        r["det"] = P(e["first_seen"]); r["pub_now"] = P(e["earliest_report"])
        pubs = [P(s.get("published")) for s in S0 if s.get("published")]
        r["pub"] = min(pubs + [r["det"]]) if pubs else min(r["pub_now"], r["det"])     # known at decision time
        r["src"] = max(len({s["organisation"] for s in S0 if s.get("organisation")}), 1)
        r["verdict"] = ((e.get("outcome") or {}).get("result") or {}).get("verdict")
    else:
        r.update(det=r["made"], pub=r["made"] - 60 * r["age_j"], src=1, verdict=None, pub_now=r["made"] - 60 * r["age_j"])
    FC.append(r)
RM = json.load(open(f"{HERE}/inputs/removed_forecasts.json"))            # live forecasts MINT later merged and deleted (from git history)
for x in RM:
    e, f = x["event"], x["forecast"]
    old = next((r for r in FC if r["id"] == e["id"]), None)
    if old:                                                             # scored by the journal before MINT deleted it
        old["deleted"] = x["removed_at"]
        continue
    made, T = P(f["made"]), abs(f["mid"]); sw = f["sigma"] * math.sqrt(max(f["window_hours"], 1) / 24)
    S0 = [q for q in x["sources"] if P(q["found_at"]) <= made + 1]; pubs = [P(q["published"]) for q in S0 if q.get("published")]
    r = dict(id=e["id"], asset=e["asset"], dir=x["direction"], side=1 if x["direction"] == "up" else -1, made=made, win=f["window_hours"], state=e["state"], factor=e["factor"], title=(e["title"] or "")[:160],
             p=f["probability"], size=T, mkt=bool(e["market_triggered"]), det=P(e["first_seen"]), pub_now=P(e["earliest_report"]), src=max(len({q["organisation"] for q in S0}), 1), verdict=None, deleted=x["removed_at"], alert_dir=x["alert_direction"])
    r["pub"] = min(pubs + [r["det"]]) if pubs else min(r["pub_now"], r["det"])
    end = made + 3600 * f["window_hours"]
    if end <= PX[e["asset"]][0][-1]:
        S = max(T, sw); g = sim(e["asset"], r["side"], made + 60, end, T, S)
        r.update(T=T, S=S, gross=g, net=g - COST, why="stop" if g == -S else "target" if g == T else "window", mend=r["side"] * mv(e["asset"], made + 60, end), sigw=sw, ev=f["probability"] * T - (1 - f["probability"]) * S - COST, hours=None)
    FC.append(r)
FC.sort(key=lambda r: r["made"])
ep = L.episodes([dict(id=r["id"], asset=r["asset"], made=datetime.fromtimestamp(r["made"], timezone.utc).isoformat()) for r in FC])
SIG = {r["event_id"]: r for r in LED if r["type"] == "signal"}
for r in FC:
    a, s, t0, t1 = r["asset"], r["side"], r["made"], r["made"] + 3600 * r["win"]
    r["ep"] = ep[r["id"]]; r["age"] = (t0 - r["pub"]) / 60; r["pend"] = "net" not in r
    r["pre_det"], r["pre_dec"] = mv(a, r["pub"], r["det"]), mv(a, r["pub"], t0)
    r["m24"] = mv(a, t0, t0 + 86400); r["mend_raw"] = None if r["pend"] else s * r["mend"]
    if r["pre_dec"] is not None and r["mend_raw"] is not None:
        A, D, E = abs(r["pre_det"]), abs(r["pre_dec"]), abs(r["mend_raw"])
        r["sh_det"], r["sh_dec"] = (A / (A + E) if A + E else None), (D / (D + E) if D + E else None)
    l = LAB.get(r["id"]) or (dict(label_source="mint_merge", event_type="unknown", novelty="repeat", channel="", sign="") if r.get("deleted") else None)
    r["lab"] = l
    if r["mkt"] or not l or l["sign"] == "":
        r["interp"] = "unknown"
    else:
        g = int(float(l["sign"] or 0))
        r["interp"] = "no directional news (call forced)" if g == 0 else "right" if g == s else "wrong"
    if not r["pend"]:
        T, S = r["T"], r["S"]
        r["not"] = min(1 / S, 0.5)                                     # notional / equity under MINT's own risk rules
        r["sim"] = sim(a, s, t0 + 60, t1, T, S)
        # the opposite side: exact when MINT's trade stopped (the opposite hits its nearer target); path-simulated otherwise
        r["opp"] = T if r["why"] == "stop" else (sim(a, -s, t0 + 60, t1, T, S) if r["why"] == "target" else max(-S, min(T, -r["mend"])) if
                                                sim(a, -s, t0 + 60, t1, T, S) != T else T)
        w = max(abs(r["mend"]), 0.01)                                  # perfect size: target = the move that really happened
        r["psize"] = sim(a, s, t0 + 60, t1, w, max(w, r["sigw"]))
        r["pubsim"] = sim(a, s, r["pub"], t1, T, S)
        r["orig"] = s * (r["pre_dec"] or 0)
D = [r for r in FC if not r["pend"]]
arr = lambda k, rows=D: np.array([np.nan if r.get(k) is None else r[k] for r in rows], float)
EP = [r["ep"] for r in D]
OUT = dict(label="ALREADY SEEN, SMALL SAMPLE: audit of MINT's own live record; not evidence for any strategy",
           main_commit=subprocess.run(["git", "-C", MINT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())


# ------------------------------------------------------------------ real trades
TR = [t for t in LED if t["type"] == "trade"] + [t for u in UL.values() for t in u if t["type"] == "trade"]
ctl = collections.defaultdict(lambda: collections.defaultdict(list))
for t in TR:
    t["ret"] = 100 * t["net_pnl"] / t["notional"]; t["g0"] = 100 * (t["gross_pnl"] + t["entry_slip_cost"] + t["exit_slip_cost"]) / t["notional"]
    if t.get("control"):
        ctl[t["portfolio"][0]][t["event_id"]].append(t)
FI = {r["id"]: r for r in FC}
REAL = [t for t in TR if not t.get("control")]
for t in REAL:
    a, s = t["asset"], t["side"]; t["t0"], t["t1"], t["tx"] = P(t["entry_time"]), P(t["exit_time"]), min(P(t["expiry"]), PX[a][0][-1])
    fc = FI.get(t["event_id"]); t["fc"] = fc
    t["ep"] = fc["ep"] if fc else t["event_id"]
    t["T"], t["S"] = 100 * abs(t["target"] / t["entry_price"] - 1), 100 * abs(t["stop"] / t["entry_price"] - 1)
    t["costp"] = t["g0"] - t["ret"]
    pub = fc["pub"] if fc else None
    t["pregain"] = s * mv(a, pub, t["t0"]) if pub else 0.0
    t["resim"] = sim(a, s, t["t0"], t["tx"], t["T"], t["S"])
    t["opp"] = t["T"] if t["exit_reason"].startswith("stop") else sim(a, -s, t["t0"], t["tx"], t["T"], t["S"])
    w = max(abs(mv(a, t["t0"], t["tx"])), 0.01); sg = fc["sigw"] if fc and "sigw" in fc else t["S"]
    t["psize"] = sim(a, s, t["t0"], t["tx"], w, max(w, sg))
    F = ctl["F"].get(t["event_id"], []); E = ctl["E"].get(t["event_id"], [])
    t["F"] = float(np.mean([x["ret"] for x in F])) if F else None
    t["F_same"] = (sum(x["side"] == s for x in F), len(F)); t["E"] = float(np.mean([x["ret"] for x in E])) if E else None


# ------------------------------------------------------------------ conventional rules, from MINT's own price series only
day0 = math.ceil(PX["Bitcoin"][0][0] / 86400) * 86400
DAYS = np.arange(day0, PX["Bitcoin"][0][-1], 86400)
CONV = {}
for a, target, fee, slip in (("Bitcoin", .40, .0005, .0003),):
    c = np.array([px(a, t) for t in DAYS]); ret = np.r_[np.nan, c[1:] / c[:-1] - 1]
    lam, v, vol = .5 ** (1 / 20), None, []
    for x in ret:
        v = v if x != x else x * x if v is None else lam * v + (1 - lam) * x * x
        vol.append(math.sqrt(v * 365) if v else np.nan)
    sg = np.array([c[i] / c[i - 30] - 1 > 0 if i >= 30 else False for i in range(len(c))], float)
    w = np.nan_to_num(sg * np.clip(target / np.array(vol), 0, 1)); held = np.zeros(len(w))
    for i in range(1, len(w)):
        held[i] = w[i] if abs(w[i] - held[i - 1]) > .1 else held[i - 1]
    CONV[a] = dict(c=c, held=held, vol=np.array(vol), sig=sg)


def conv_run(t0, t1):
    c, h, vol = (CONV["Bitcoin"][k] for k in ("c", "held", "vol"))
    n = tot = 0; eq = 1.0; prev = 0.0
    for i, t in enumerate(DAYS):
        if t < t0 or t > t1:
            continue
        end = c[i + 1] if i + 1 < len(c) else PX["Bitcoin"][1][-1]
        cost = abs(h[i] - prev) * (.0005 + .0003 + .02 * vol[i] / math.sqrt(365)); prev = h[i]
        eq *= 1 + h[i] * (end / c[i] - 1) - cost - h[i] * .08 / 365; n += 1; tot += h[i] > 0
    return dict(return_pct=r_(100 * (eq - 1), 2), days=n, days_long=int(tot))


conv_pos = lambda t: float(CONV["Bitcoin"]["held"][max(0, int((t - day0) // 86400))])
W = {"forecast_window_17Nov_23Dec": (P("2026-11-17T12:00:00Z"), PX["Bitcoin"][0][-1]), "trial_window_9Dec_23Dec": (P(STATE["start"]), PX["Bitcoin"][0][-1])}
gold = np.array([px("Gold", t) for t in DAYS])
OUT["conventional_rules_descriptive"] = {k: dict(btc_mom30=conv_run(*v), btc_hold_pct=r_(mv("Bitcoin", *v), 2), gold_hold_pct=r_(mv("Gold", *v), 2),
    gold_sma_rule="SMA200 needs prices older than MINT's own record (starts 10 Oct 2026), so it is NOT computed; the SH shadow log records the gold rule "
                  "FLAT (0.0) on 22 Dec 2026. Bracket: 0% (flat) to about the gold hold return x size (if long)") for k, v in W.items()}
i50 = [i for i in range(len(DAYS)) if i >= 50]
OUT["conventional_rules_descriptive"]["gold_price_below_its_SMA50_days"] = f"{sum(gold[i] < gold[i-49:i+1].mean() for i in i50)} of {len(i50)}"
OUT["conventional_rules_descriptive"]["G_live_buy_hold_50_50_pct"] = r_(STATE["portfolios"]["G"]["equity"] / 100 - 100, 2)

# ------------------------------------------------------------------ 0. sample and detection


def clusters(rows, hours):
    last, lab, n = {}, [], 0
    for r in rows:
        if r["asset"] not in last or r["made"] - last[r["asset"]] > hours * 3600:
            n += 1
        last[r["asset"]] = r["made"]; lab.append(n)
    return n


def nonoverlap(rows):
    end, n = {}, 0
    for r in rows:
        if r["made"] >= end.get(r["asset"], 0):
            n += 1; end[r["asset"]] = r["made"] + 3600 * r["win"]
    return n


by = {a: [r for r in D if r["asset"] == a] for a in ("Bitcoin", "Gold")}
OUT["sample"] = dict(live_forecasts=len(FC), scored=len(D), pending=len(FC) - len(D), first=iso(FC[0]["made"]), last=iso(FC[-1]["made"]),
    market_triggered=sum(r["mkt"] for r in FC), episodes_2h=len({r["ep"] for r in FC}), scored_episodes_2h=len(set(EP)),
    per_asset={a: dict(scored=len(v), episodes=len({r["ep"] for r in v}), down_share=r_(np.mean([r["side"] < 0 for r in v]), 3),
                       nonoverlapping_windows=nonoverlap(v)) for a, v in by.items()},
    clusters_6h=clusters(D, 6), clusters_24h=clusters(D, 24), nonoverlapping_windows=nonoverlap(D),
    real_trades={p: sum(t["portfolio"] == p for t in REAL) for p in "ABCDU"}, real_trade_events=len({t["event_id"] for t in REAL}),
    real_trade_episodes=len({t["ep"] for t in REAL}), labels=dict(collections.Counter((r["lab"] or {}).get("label_source", "none") for r in FC)))
nz = [r for r in D if r.get("sh_dec") is not None and not r["mkt"]]
OUT["detection"] = {a: dict(n=len(v), age_at_decision_median_min=r_(np.median([r["age"] for r in v]), 1), over_60min=r_(np.mean([r["age"] > 60 for r in v]), 3),
    share_done_before_detection_median=r_(np.median([r["sh_det"] for r in v]), 3), share_done_before_decision_median=r_(np.median([r["sh_dec"] for r in v]), 3),
    share_done_before_decision_mean=r_(np.mean([r["sh_dec"] for r in v]), 3), detect_to_decision_median_sec=r_(np.median([60 * (r["made"] - r["det"]) / 60 for r in v]), 1),
    move_before_decision_in_forecast_direction=boot([r["orig"] for r in v], [r["ep"] for r in v]))
    for a, v in (("all", nz), ("Bitcoin", [r for r in nz if r["asset"] == "Bitcoin"]), ("Gold", [r for r in nz if r["asset"] == "Gold"]))}

# ------------------------------------------------------------------ 1. attribution on every scored forecast
notl = arr("not"); gross, net, opp = arr("gross"), arr("net"), arr("opp")
usd = lambda pct: 100 * notl * np.asarray(pct)                          # pct of notional x notional on $10,000
def both(pct):
    return dict(pct=boot(pct, EP), usd_per_10k=boot(usd(pct), EP))
mend = arr("mend"); pre = arr("orig")
ends = mend + pre                                                       # publication -> window end, in MINT's direction
steps = [("0 ceiling: enter at publication, true direction, hold to window end, no cost", np.abs(ends)),
         ("1 after detection delay: enter at decision, true direction, hold", np.abs(mend)),
         ("2 after direction: MINT's direction, hold to window end", mend),
         ("3 after exits: MINT's target and stop (size and geometry)", gross),
         ("4 after costs: 0.18% round trip", net)]
wf = []
for i, (n, v) in enumerate(steps):
    d = dict(stage=n, level=both(v))
    if i:
        d["change"] = both(v - steps[i - 1][1])
    wf.append(d)
OUT["waterfall_all_forecasts"] = wf
OUT["waterfall_by_asset"] = {a: [dict(stage=n, level=boot([x for x, r in zip(v, D) if r["asset"] == a], [r["ep"] for r in D if r["asset"] == a])) for n, v in steps] for a in by}
OUT["direction_value"] = {}
for a, ix in (("all", np.ones(len(D), bool)), ("Bitcoin", np.array([r["asset"] == "Bitcoin" for r in D])), ("Gold", np.array([r["asset"] == "Gold" for r in D]))):
    e_ = [x for x, k in zip(EP, ix) if k]; side = arr("side")[ix]; g, o = gross[ix], opp[ix]
    down = np.where(side < 0, g, o); up = np.where(side > 0, g, o)
    # permutation of MINT's calls across episodes would break clustering; circular shift keeps up/down mix and order
    raw = np.where(side > 0, g, -9e9); n = len(side)
    sh = np.array([np.mean(np.where(np.roll(side, k) > 0, up, down)) for k in range(1, n)])
    OUT["direction_value"][a] = dict(mint_gross=boot(g, e_), random_side_gross=boot((g + o) / 2, e_), mint_minus_random=boot((g - o) / 2, e_),
        always_down_gross=boot(down, e_), always_up_gross=boot(up, e_), mint_minus_always_down=boot(g - down, e_),
        circular_shift_p=r_((1 + (sh >= g.mean()).sum()) / n, 3), shifted_calls_mean=r_(sh.mean()))
t9_ = P(STATE["start"])
OUT["waterfall_by_period"] = {n: [dict(stage=st, level=boot(v[m], [e for e, z in zip(EP, m) if z])) for st, v in steps] for n, m in (("before 9 Dec", arr("made") < t9_), ("9 Dec onward", arr("made") >= t9_))}
day = [f"{r['asset']}{int(r['made'] // 86400)}" for r in D]; wk = [f"{r['asset']}{int((r['made'] - 4 * 86400) // (7 * 86400))}" for r in D]
OUT["wider_clusters"] = {n: {k: boot(v, c) for k, v in (("net", net), ("gross", gross), ("mint_minus_random_side", (gross - opp) / 2), ("exits_minus_hold", gross - mend), ("window_direction_right", (mend > 0).astype(float)))} for n, c in (("asset_day", day), ("asset_week", wk))}
# one-at-a-time counterfactuals for the same standard trade (each against the actual net)
p_ = arr("p"); T, S = arr("T"), arr("S")
tend = np.array([r["made"] + 3600 * r["win"] for r in D]); made = arr("made"); isb = np.array([r["asset"] == "Bitcoin" for r in D])
pcal = np.full(len(D), .5)
for i in range(len(D)):                                                 # calibrated = running base rate, known outcomes only, prior 10 at 50%
    k = (tend < made[i]) & (isb == isb[i]); pcal[i] = ((gross[k] > 0).sum() + 5) / (k.sum() + 10)
evcal, evraw = pcal * T - (1 - pcal) * S - COST, p_ * T - (1 - p_) * S - COST
rep = np.array([bool(r["lab"]) and r["lab"]["novelty"] == "repeat" for r in D]); lab = np.array([bool(r["lab"]) for r in D])
ne = np.array([bool(r["lab"]) and r["lab"]["event_type"] in ("price_report", "opinion_forecast", "other") for r in D])
def cf(v, keep=None):
    keep = np.ones(len(D), bool) if keep is None else keep
    z = np.where(keep, v, 0.0)                                          # a skipped forecast earns 0
    return dict(value=boot(z, EP), change_vs_actual=boot(z - net, EP), change_usd=boot(usd(z - net), EP), traded=int(keep.sum()),
                mean_of_traded=boot(np.asarray(v)[keep], [e for e, k in zip(EP, keep) if k]) if 0 < keep.sum() else None)
OUT["one_at_a_time_all_forecasts"] = dict(actual=both(net), zero_cost=cf(gross), publication_price_same_exit=cf(net + pre), publication_price_resimulated=cf(arr("pubsim") - COST),
    perfect_direction_same_exits=cf(np.maximum(gross, opp) - COST), perfect_size_mint_direction=cf(arr("psize") - COST),
    calibrated_probability_EV_gate=cf(net, evcal > 0), stated_probability_EV_gate=cf(net, evraw > 0), without_repeats=cf(net, ~rep),
    without_repeats_and_non_events=cf(net, ~rep & ~ne), random_direction=cf((gross + opp) / 2 - COST), always_down=cf(np.where(arr("side") < 0, gross, opp) - COST))
OUT["repeat_vs_new"] = {k: dict(net=boot(net[m], [e for e, q in zip(EP, m) if q]), move_before_decision=boot(pre[m], [e for e, q in zip(EP, m) if q]))
    for k, m in (("repeat", rep), ("new", lab & ~rep), ("non_event", ne), ("real_event_and_new", lab & ~ne & ~rep))}
OUT["interpretation"] = {}
for k in ("right", "wrong", "no directional news (call forced)", "unknown"):
    m = np.array([r["interp"] == k for r in D]); q = [e for e, z in zip(EP, m) if z]
    OUT["interpretation"][k] = dict(n=int(m.sum()), window_direction_right=boot((mend[m] > 0).astype(float), q), h24_direction_right=boot([np.nan if r["m24"] is None else float(r["side"] * r["m24"] > 0) for r in np.array(D, object)[m]], q), net=boot(net[m], q))
OUT["replication_check"] = dict(note="coarse MINT-price replay vs the journal's 1-minute result, same side", mean_diff_pct=r_(np.mean(arr("sim") - gross)), corr=r_(np.corrcoef(arr("sim"), gross)[0, 1], 3),
    same_sign=r_(np.mean(np.sign(arr("sim")) == np.sign(gross)), 3))
OUT["size_forecast"] = {a: dict(stated_median=r_(np.median([r["size"] for r in v]), 2), realised_abs_move_median=r_(np.median([abs(r["mend"]) for r in v]), 2),
    corr_log=r_(np.corrcoef(np.log([r["size"] for r in v]), np.log([max(abs(r["mend"]), .01) for r in v]))[0, 1], 3), corr_log_sigma_window=r_(np.corrcoef(np.log([r["sigw"] for r in v]), np.log([max(abs(r["mend"]), .01) for r in v]))[0, 1], 3),
    below_one_swing=r_(np.mean([r["size"] < r["sigw"] for r in v]), 3)) for a, v in by.items()}

# ------------------------------------------------------------------ 1b. real portfolios
def summ(ts, key=None):
    return boot([t["net_pnl"] if key is None else key(t) for t in ts], [t["ep"] for t in ts])
PF = {}
for p in list("ABCDU") + ["A-D", "A-D+U"]:
    ts = [t for t in REAL if t["portfolio"] in (p if len(p) == 1 else "ABCD" if p == "A-D" else "ABCDU")]
    N = np.array([t["notional"] for t in ts]) / 100; tot = lambda v: r_(float(np.sum(v)), 2)
    netu = np.array([t["net_pnl"] for t in ts]); cl = [t["ep"] for t in ts]
    tb = lambda v: (lambda b: dict(total=tot(v), ci90_total=[r_(x * len(ts), 1) for x in b["ci90"]]))(boot(v, cl))
    fee = np.array([t["fees"] for t in ts]); sl = np.array([t["entry_slip_cost"] + t["exit_slip_cost"] for t in ts]); fu = np.array([t["funding"] for t in ts])
    win = netu > 0; hasF = np.array([t["F"] is not None for t in ts]); Fv = np.array([t["F"] or 0 for t in ts]); Ev_ = np.array([t["E"] if t["E"] is not None else np.nan for t in ts])
    cost = np.array([t["costp"] for t in ts]); rept = np.array([bool(t["fc"] and t["fc"]["lab"] and t["fc"]["lab"]["novelty"] == "repeat") for t in ts])
    h_need = np.array([(t["S"] + t["costp"]) / (t["T"] + t["S"]) for t in ts]); g0 = np.array([t["g0"] for t in ts]); op = np.array([t["opp"] for t in ts]); rs = np.array([t["resim"] for t in ts])
    pf = [t["portfolio"] for t in ts]; fcs = [t["fc"] for t in ts]
    pc = np.array([.5 if not f or "T" not in f else pcal[[r["id"] for r in D].index(f["id"])] for f in fcs])
    TT, SS = np.array([t["T"] for t in ts]), np.array([t["S"] for t in ts])
    ps = np.array([t["probability"] if t.get("probability") is not None else .5 for t in ts]); evs, evc = ps * TT - (1 - ps) * SS - cost, pc * TT - (1 - pc) * SS - cost
    PF[p] = dict(trades=len(ts), events=len({t["event_id"] for t in ts}), episodes=len(set(cl)), net_usd=tb(netu), net_pct_per_trade=boot([t["ret"] for t in ts], cl),
        gross_mid_to_mid_usd=tot(netu + fee + sl - fu), fees_usd=tot(-fee), slippage_usd=tot(-sl), funding_usd=tot(fu), cost_pct_per_trade=r_(cost.mean()),
        change_usd=dict(zero_cost=tb(fee + sl - fu), publication_price=tb(N * np.array([t["pregain"] for t in ts])), perfect_direction_same_exits=tb(N * (np.maximum(g0, op) - g0)),
                        perfect_size=tb(N * (np.array([t["psize"] for t in ts]) - rs)), calibrated_probability_EV_gate=tb(np.where(evc > 0, 0, -netu)), stated_probability_EV_gate=tb(np.where(evs > 0, 0, -netu)),
                        without_repeats=tb(np.where(rept, -netu, 0)), random_direction_F_same_event=tb(np.where(hasF, N * Fv - netu, 0)) if p != "U" else None),
        repeats=int(rept.sum()), EV_positive_by_stated_p=int((evs > 0).sum()), EV_positive_by_calibrated_p=int((evc > 0).sum()), mean_stated_EV_pct=r_(evs.mean()),
        minus_random_entry_same_event_pct=boot(np.array([t["ret"] for t in ts])[hasF] - Fv[hasF], [c for c, h in zip(cl, hasF) if h]) if hasF.any() else None,
        minus_random_selector_same_event_pct=boot(np.array([t["ret"] for t in ts]) - Ev_, cl), geometry=dict(target_pct=r_(TT.mean()), stop_pct=r_(SS.mean()), reward_to_risk=r_(np.mean(TT / SS), 3),
        breakeven_hit_needed=r_(h_need.mean(), 3), breakeven_if_free=r_(np.mean(SS / (TT + SS)), 3), wins=int(win.sum()), hit_rate=r_(win.mean(), 3), avg_win_usd=r_(netu[win].mean(), 2) if win.any() else None, avg_loss_usd=r_(netu[~win].mean(), 2) if (~win).any() else None,
        breakeven_from_realised_payoffs=r_(-netu[~win].mean() / (netu[win].mean() - netu[~win].mean()), 3) if win.any() and (~win).any() else None,
        time_exits=sum(t["exit_reason"].startswith("time") for t in ts), time_exit_net_usd=tot([t["net_pnl"] for t in ts if t["exit_reason"].startswith("time")])),
        replay_check_mean_diff_pct=r_(np.mean(rs - g0)))
    if p in "ABCD":
        PF[p]["equity_now"] = r_(STATE["portfolios"][p]["equity"], 2)
OUT["portfolios"] = PF
ts = [t for t in REAL if t["portfolio"] in "ABCD"]; N, cl = np.array([t["notional"] for t in ts]) / 100, [t["ep"] for t in ts]
m1 = np.array([t["side"] * mv(t["asset"], t["t0"], t["tx"]) for t in ts]); g1 = np.array([t["pregain"] for t in ts])
RS = [("0 ceiling: enter at publication, true direction, hold to window end", np.abs(m1 + g1)), ("1 enter at the real entry, true direction, hold", np.abs(m1)), ("2 the trade's own side, hold", m1), ("3 the real exits, no cost", np.array([t["g0"] for t in ts])), ("4 net, as recorded", np.array([t["ret"] for t in ts]))]
OUT["waterfall_real_trades_A_D"] = []
for i, (n, v) in enumerate(RS):
    q = lambda z: (lambda b: dict(total_usd=r_((N * z).sum(), 1), ci90_total=[r_(c * len(ts), 1) for c in b["ci90"]], pct_per_trade=boot(z, cl)))(boot(N * z, cl))
    OUT["waterfall_real_trades_A_D"].append(dict(stage=n, level=q(v), **(dict(change=q(v - RS[i - 1][1])) if i else {})))
ct = {}
for k in "EF":
    tot_ = np.array([STATE["portfolios"][f"{k}{i:02d}"]["equity"] - 1e4 for i in range(1, 26)])
    ct[k] = dict(runs=25, mean_usd=r_(tot_.mean(), 1), p5=r_(np.percentile(tot_, 5), 1), p95=r_(np.percentile(tot_, 95), 1),
                 share_of_runs_worse_than={p: r_(np.mean(tot_ < STATE["portfolios"][p]["equity"] - 1e4), 2) for p in "ABCD"})
OUT["controls"] = ct

# ------------------------------------------------------------------ 1c. decision stage: what the filters kept and dropped
t9 = P(STATE["start"]); post = [r for r in D if r["made"] >= t9]
elig = {k for k, s in SIG.items() if s["eligible"]}
A_dec = {r["event_id"]: r for r in LED if r["type"] == "decision" and r["portfolio"] == "A" and r["stage"] == "signal"}
grp = lambda ids: (lambda x: boot([r["net"] for r in x], [r["ep"] for r in x]))([r for r in post if r["id"] in ids])
opened = {k for k, d in A_dec.items() if d["action"] == "open"}; blocked = {k for k, d in A_dec.items() if d["action"] == "rejected"}
OUT["decision_stage_since_9Dec"] = dict(all=grp({r["id"] for r in post}), eligible=grp(elig), not_eligible=grp({r["id"] for r in post} - elig), A_opened=grp(opened),
    A_blocked_already_holding=grp(blocked), A_cost_hurdle=grp({k for k, d in A_dec.items() if d["action"] == "none"}), counts=dict(forecasts=len([r for r in FC if r["made"] >= t9]), signals=len(SIG), eligible=len(elig), A_opened=len(opened), A_blocked=len(blocked)),
    note="mean net % of the standard trade for the forecasts in each group")

# ------------------------------------------------------------------ 2. calibration
def auc(p, y):
    a, b = p[y == 1], p[y == 0]
    return float((a[:, None] > b).mean() + .5 * (a[:, None] == b).mean()) if len(a) and len(b) else np.nan
def calib(rows, y):
    RNG = np.random.default_rng(SEED)
    ok = np.array([v is not None for v in y]); rows = [r for r, k in zip(rows, ok) if k]; y = np.array([v for v in y if v is not None], float)
    p = np.array([r["p"] for r in rows]); cl = np.array([r["ep"] for r in rows]); u, ix = np.unique(cl, return_inverse=True); mem = [np.flatnonzero(ix == i) for i in range(len(u))]
    bs = np.mean((p - y) ** 2); b0 = np.mean((y.mean() - y) ** 2); sk, au = [], []
    for _ in range(1000):
        i = np.concatenate([mem[j] for j in RNG.integers(0, len(u), len(u))]); q, z = p[i], y[i]
        d = np.mean((z.mean() - z) ** 2); sk.append(1 - np.mean((q - z) ** 2) / d if d else np.nan); au.append(auc(q, z))
    edges = [0, .5, .55, .6, .65, .7, 1.01]
    return dict(n=len(y), episodes=len(u), mean_stated_p=r_(p.mean(), 3), base_rate=r_(y.mean(), 3), brier=r_(bs), brier_base_rate=r_(b0), brier_coin=0.25, skill_vs_base=r_(1 - bs / b0, 3), skill_ci90=[r_(v, 3) for v in np.nanpercentile(sk, [5, 95])],
                auc=r_(auc(p, y), 3), auc_ci90=[r_(v, 3) for v in np.nanpercentile(au, [5, 95])],
                reliability=[dict(band=f"{lo:.2f}-{min(hi,1):.2f}", n=int(m.sum()), stated=r_(p[m].mean(), 3), happened=r_(y[m].mean(), 3)) for lo, hi in zip(edges, edges[1:]) for m in [(p >= lo) & (p < hi)] if m.any()])
OUT["calibration"] = {}
for a, v in (("all", D), *by.items()):
    OUT["calibration"][a] = dict(direction_right_at_window_end=calib(v, [float(r["mend"] > 0) for r in v]), direction_right_at_24h=calib(v, [None if r["m24"] is None else float(r["side"] * r["m24"] > 0) for r in v]),
        target_hit_before_stop_or_time=calib(v, [float(r["why"] == "target") for r in v]), standard_trade_net_positive=calib(v, [float(r["net"] > 0) for r in v]))
    OUT["calibration"][a]["always_down_right_at_window_end"] = r_(np.mean([r["side"] * r["mend"] < 0 for r in v]), 3)
    OUT["calibration"][a]["always_down_right_at_24h"] = r_(np.mean([r["m24"] < 0 for r in v if r["m24"] is not None]), 3)

# ------------------------------------------------------------------ 4. geometry on all forecasts
OUT["geometry_standard_trade"] = {}
for a, v in (("all", D), *by.items()):
    T_, S_, w = np.array([r["T"] for r in v]), np.array([r["S"] for r in v]), collections.Counter(r["why"] for r in v)
    n_ = np.array([r["net"] for r in v]); W_ = n_ > 0; tz = np.array([r["why"] == "window" for r in v])
    OUT["geometry_standard_trade"][a] = dict(target=r_(T_.mean()), stop=r_(S_.mean()), reward_to_risk=r_(np.mean(T_ / S_), 3), stop_wider_than_target=r_(np.mean(S_ > T_), 3), breakeven_hit_two_outcome=r_(np.mean((S_ + COST) / (T_ + S_)), 3),
        breakeven_hit_free=r_(np.mean(S_ / (T_ + S_)), 3), exits=dict(w), net_win_rate=r_(W_.mean(), 3), avg_win=r_(n_[W_].mean()), avg_loss=r_(n_[~W_].mean()), breakeven_from_realised_payoffs=r_(-n_[~W_].mean() / (n_[W_].mean() - n_[~W_].mean()), 3),
        time_exit_net_mean=r_(n_[tz].mean()), EV_positive_by_stated_p=int(sum(r["ev"] > 0 for r in v)), required_p_mean=r_(np.mean((S_ + COST) / (T_ + S_)), 3), stated_p_mean=r_(np.mean([r["p"] for r in v]), 3))
OUT["stated_EV_vs_outcome"] = [dict(band=f"{lo} to {hi}", **boot([r["net"] for r in D if lo <= r["ev"] < hi], [r["ep"] for r in D if lo <= r["ev"] < hi])) for lo, hi in ((-99, -.5), (-.5, 0), (0, 99))]

# ------------------------------------------------------------------ 3. learning
lr = {}
def fixed(j, r):                                                        # the journal row with only what was known when the forecast was made
    x = copy.deepcopy(j)
    x["sources"] = r["src"]; x["features"]["news_age_min"] = r["age"]
    if r["pub"] - r["pub_now"] > 60 and r["pre_dec"] is not None:
        x["features"]["done_before_pct"] = r["side"] * r["pre_dec"]
    return x
DJ = [r for r in D if r["id"] in JR]
JR = {k: {**v, "id": k} for k, v in JR.items()}
rowsJ = [JR[r["id"]] for r in DJ]; rowsF = [fixed(JR[r["id"]], r) for r in DJ]
chg = [r for r in DJ if r["src"] != max(r["src_j"], 1)]; chp = [r for r in DJ if r["pub"] - r["pub_now"] > 60]
lr["journal_uses_later_information"] = dict(scored=len(DJ), sources_count_changed=len(chg), earliest_report_moved_back=len(chp), median_minutes_moved=r_(np.median([(r["pub"] - r["pub_now"]) / 60 for r in chp]), 0),
    examples=[dict(id=r["id"], sources_known=r["src"], sources_in_journal=r["src_j"], age_known_min=r_(r["age"], 1), age_in_journal_min=r["age_j"]) for r in chp[:20]])
for pid, asset, fn in (("UB", "Bitcoin", "btc"), ("UG", "Gold", "gold")):
    mf = J(f"paper/unified_{fn}_model.json"); m = mf["models"][mf["initial"]]; lc = J(f"paper/validation/unified_{fn}/learning.json")
    st = J(f"paper/validation/unified_{fn}/state.json"); dec = [d for d in UL[pid] if d["type"] == "decision"]
    f_ = lambda rows: [x for x in rows if x["asset"] == asset]
    go = lambda rows: [x for x in rows if L.decide(m, L.vector(L.from_journal(x)))[0]]
    gj, gf = go(f_(rowsJ)), go(f_(rowsF)); nm = dict(zip(m["features"], zip(m["mu"], m["sd"], m["weights"])))
    built = P(mf["built"])                                              # exactly the rows the model builder could see
    tr0, tr1 = [x for x in rowsJ if P(x["recorded_at"]) <= built], [x for x in rowsF if P(x["recorded_at"]) <= built]
    a0, a1 = L.fit_asset(tr0, asset, "repro"), L.fit_asset(tr1, asset, "decision-time facts")
    pick = lambda z: dict(forecasts=z["trained_on"]["forecasts"], intercept=z["intercept"], weights={k: w for k, w in zip(z["features"], z["weights"]) if w})
    need = {}
    for k in ("sources", "done_fraction"):
        mu, sd, w = nm[k]
        if w:
            need[k + "_needed_alone_others_average"] = r_(mu - m["intercept"] / w * sd, 2)
    evs = [d["expected_net_pct"] for d in dec if d.get("expected_net_pct") is not None]
    days = (P(st["last_run"]) - P(st["inception"])) / 86400
    allr = [r for r in FC if r["asset"] == asset and (r["id"] in JR or not r.get("deleted"))]; span = (allr[-1]["made"] - allr[0]["made"]) / 86400; last14 = [r for r in allr if r["made"] > FC[-1]["made"] - 14 * 86400]
    fpd, epd = len(allr) / span, len({r["ep"] for r in allr}) / span; f14, e14 = len(last14) / 14, len({r["ep"] for r in last14}) / 14
    cp = P(st["inception"]) + L.CHECKPOINT_DAYS * 86400; wait = lambda f, e: cp + 86400 * max(L.MIN_VALID / f, L.MIN_VALID_EPISODES / e)
    lr[pid] = dict(active=mf["initial"], approved=mf["approved"], auto_adopt=mf["auto_adopt"], candidates=len(lc["candidates"]), intercept=m["intercept"], intercept_rule=m["intercept_rule"], nonzero_weights={k: v[2] for k, v in nm.items() if v[2]}, **need,
        live_decisions=dict(collections.Counter(d["action"] for d in dec)), live_forecasts_seen=len({d["event_id"] for d in dec}), live_trades=st["closed_trades"], best_live_expected_net_pct=max(evs), days_running=r_(days, 2),
        would_trade_on_history_with_journal_facts=f"{len(gj)} of {len(f_(rowsJ))}", would_trade_with_decision_time_facts=f"{len(gf)} of {len(f_(rowsF))}",
        history_net_pct_of_those=dict(journal_facts=[x["trade"]["net_pct"] for x in gj], decision_time_facts=[x["trade"]["net_pct"] for x in gf]),
        refit_reproduces_model=pick(a0), refit_with_decision_time_facts=pick(a1), decisions_changed_by_learning=0, first_candidate_due=iso(cp),
        forecasts_per_day=dict(all=r_(fpd, 2), last14=r_(f14, 2)), episodes_per_day=dict(all=r_(epd, 2), last14=r_(e14, 2)), earliest_verdict=dict(at_average_rate=iso(wait(fpd, epd)), at_last14_rate=iso(wait(f14, e14))))
    # can the validation test ever say yes? value per forecast = net if traded else 0; demeaned outcomes + a true edge
    y = np.array([x["trade"]["net_pct"] for x in f_(rowsJ)]); eps = [r["ep"] for r in DJ if r["asset"] == asset]; u, ix = np.unique(eps, return_inverse=True); mem = [np.flatnonzero(ix == i) for i in range(len(u))]
    y0 = y - y.mean(); pw = {}; RNG = np.random.default_rng(SEED)
    for rate in (0.05, 0.25, 1.0):
        for edge in (0.25, 0.5, 1.0):
            hit = 0; R = 400
            for _ in range(R):
                g = RNG.integers(0, len(u), len(u)); acc, k = [], 0
                sel = []
                for j in g:
                    sel.append(mem[j]); k += len(mem[j])
                    if k >= 60 and len(sel) >= 30: break
                val = [np.where(RNG.random(len(s)) < rate, y0[s] + edge, 0.) for s in sel]
                s1, c1 = np.array([v.sum() for v in val]), np.array([len(v) for v in val])
                w = RNG.multinomial(len(s1), np.ones(len(s1)) / len(s1), size=300); d = (w @ s1) / (w @ c1)
                hit += np.percentile(d, 2.5) > 0 and s1.sum() > 0
            pw[f"trades {rate:.0%} of forecasts, true edge +{edge}% per trade"] = r_(hit / R, 2)
    lr[pid]["chance_a_truly_good_candidate_is_validated"] = pw
    b_ = boot(y, eps); se = (b_["ci90"][1] - b_["ci90"][0]) / 3.29
    lr[pid]["episodes_for_80pct_power_if_every_forecast_traded"] = {f"+{g}%": int(len(u) * (2.8 * se / g) ** 2) for g in (.25, .5, 1.)}
    zero, allin, late = {**m, "weights": [0.0] * len(m["weights"])}, {**m, "weights": [0.0] * len(m["weights"]), "intercept": 1.0}, [x for x in f_(rowsJ) if P(x["made"]) > P("2026-12-05T00:00:00Z")]
    v_ = L.validate(zero, allin, late); lr[pid]["stop_trading_candidate_vs_always_trade_model"] = {k: v_.get(k) for k in ("status", "candidate_value_pct", "active_value_pct", "diff_ci95")}
    lr[pid]["abstaining_candidate_verdict"] = L.validate(zero, zero, f_(rowsJ))["status"]
OUT["learning"] = lr

# ------------------------------------------------------------------ 5. bugs that change numbers
bug = {}
dl = np.array([bool(r.get("deleted")) for r in D]); ups = arr("side") > 0
q_ = lambda m: [e for e, z in zip(EP, m) if z]
simnet = arr("sim") - COST                                              # same (coarse) price path for both groups
bug["deleted_forecasts"] = dict(live_forecasts_total=len(FC), deleted=sum(bool(r.get("deleted")) for r in FC), deleted_alerted=sum(r["state"] == "alerted" for r in FC if r.get("deleted")), surviving_alerted=sum(r["state"] == "alerted" for r in FC if not r.get("deleted")),
    up_share=dict(deleted=r_(ups[dl].mean(), 3), surviving=r_(ups[~dl].mean(), 3)), window_direction_right=dict(deleted=boot((mend[dl] > 0).astype(float), q_(dl)), surviving=boot((mend[~dl] > 0).astype(float), q_(~dl))),
    net_same_price_path=dict(deleted=boot(simnet[dl], q_(dl)), surviving=boot(simnet[~dl], q_(~dl))), median_hours_forecast_to_deletion=r_(np.median([(P(r["deleted"]) - r["made"]) / 3600 for r in FC if r.get("deleted")]), 1),
    traded_then_deleted=sorted({t["event_id"] for t in REAL if t["fc"] and t["fc"].get("deleted")}), traded_then_deleted_trades=sum(bool(t["fc"] and t["fc"].get("deleted")) for t in REAL),
    deleted_not_in_gate_journal=sum(bool(r.get("deleted")) and r["id"] not in JR for r in FC))
dec_dir = [(e["id"], e["decision"]["expected_direction"], e["prediction"]["direction"], e["title"][:90]) for e in EV.values() if e["state"] == "alerted" and e.get("decision") and (e["prediction"].get("forecast") or {}) and not e["prediction"]["forecast"].get("note") and e["decision"].get("expected_direction") in ("up", "down")]
mis = [d for d in dec_dir if d[1] != d[2]]; mid = {d[0]: d for d in mis}
rm = [r for r in D if r["id"] in mid]
bug["alert_text_direction_differs_from_forecast"] = dict(alerts=len(dec_dir), contradict=len(mis), forecast_side_net=boot([r["net"] for r in rm], [r["ep"] for r in rm]), alert_side_net=boot([r["opp"] - COST for r in rm], [r["ep"] for r in rm]),
    traded=sorted({t["event_id"] for t in REAL if t["event_id"] in mid}), examples=mis[-6:])
import types
for _m in ("feedparser", "requests"):                                 # only the news feeds need these; the judge does not
    try:
        __import__(_m)
    except ImportError:
        sys.modules[_m] = types.ModuleType(_m)
import forecast as FQ  # noqa: E402  MINT's own judge, applied the same way to both groups
hist = {a: [[1e3 * t, v] for t, v in zip(*PX[a])] for a in PX}; now = datetime.fromtimestamp(PX["Bitcoin"][0][-1], timezone.utc)
RMI = {x["event"]["id"]: x for x in RM}; vd = {}
for r in FC:
    if r["mkt"]: continue
    f = EV[r["id"]]["prediction"]["forecast"] if r["id"] in EV else RMI[r["id"]]["forecast"] if r["id"] in RMI else None
    if not f: continue
    th = FQ.threshold(r["asset"], f["sigma"], f["mid"])
    v = FQ.judge(dict(asset=r["asset"], first_seen=datetime.fromtimestamp(r["det"], timezone.utc).isoformat(), prediction=dict(direction=r["dir"], forecast=dict(f, threshold=th[0], floor=th[1]))), hist[r["asset"]], now)
    if v.get("final"): vd[r["id"]] = (v["verdict"], bool(r.get("deleted")))
sc = lambda q: (lambda c: dict(hit=c["hit"], partial=c["partial"], miss=c["miss"], no_clear_move=c["no_clear_move"], site_score=r_((c["hit"] + c["partial"]) / (c["hit"] + c["partial"] + c["miss"]), 3)))(collections.Counter(v for v, d in vd.values() if d in q))
okv = {k for k, e in EV.items() if ((e.get("outcome") or {}).get("result") or {}).get("verdict") in ("hit", "miss", "partial", "no_clear_move")}
sub = collections.Counter(v for k, (v, d) in vd.items() if k in okv); gone = collections.Counter(v for k, (v, d) in vd.items() if k in EV and k not in okv)
bug["score_split_by_price_age"] = {n: dict(c, score=r_((c["hit"] + c["partial"]) / max(c["hit"] + c["partial"] + c["miss"], 1), 3)) for n, c in (("still judged on the site", sub), ("lost to no_price", gone))}
OUT["sources_known_at_decision"] = dict(collections.Counter(str(r["src"]) for r in FC))
jm = np.array([r["id"] in JR for r in D]); OUT["direction_value_journal_rows_only"] = boot(((gross - opp) / 2)[jm], q_(jm))
bug["site_score_with_and_without_deleted"] = dict(note="MINT's own judge on one price series; live forecasts only", surviving_only=sc((False,)), deleted_only=sc((True,)), all_live_forecasts=sc((False, True)),
    site_accuracy_function_now={k: FQ.accuracy(list(EV.values()))[k] for k in ("judged", "hit", "partial", "miss", "score", "lazy")})
ref = []
for k, s in SIG.items():
    if s["eligible"] and k in FI and s["features"].get("reaction_pct") is not None and P(s["time"]) - FI[k]["pub"] > 6 * 3600 - 60:
        t, pub, a = P(s["time"]), FI[k]["pub"], s["asset"]; hc = (pub // 3600 + 1) * 3600
        ref.append(dict(id=k, engine=s["features"]["reaction_pct"], true_from_publication=r_(mv(a, pub, t), 3), from_next_hour_close=r_(mv(a, hc, t), 3), minutes_ahead=int((hc - pub) / 60)))
E1, E2 = (float(np.mean([abs(x["engine"] - x[k]) for x in ref])) for k in ("true_from_publication", "from_next_hour_close"))
bug["reaction_reference_after_the_news"] = dict(rows=ref, mean_abs_gap_to_publication_price=r_(E1, 3), mean_abs_gap_to_next_hour_close=r_(E2, 3))
OUT["bugs"] = bug

# ------------------------------------------------------------------ 6. earlier audits, re-checked on today's record
sv = [r for r in D if not r.get("deleted")]; jj = [r for r in D if r["id"] in JR]; cut18 = P("2026-12-18T07:32:00Z")
old = [t for t in REAL if t["portfolio"] in "ABCD" and t["t1"] < cut18]
blt = P(J("paper/unified_btc_model.json")["built"])
OUT["earlier_audits_rechecked"] = dict(
    trade_audit_18Dec=dict(reported="A 11 -71.7, B 6 -92.9, C 3 -67.5, D 9 -20.6; all 29 trades -252.7", now={p: [sum(t["portfolio"] == p for t in old), r_(sum(t["net_pnl"] for t in old if t["portfolio"] == p), 1)] for p in "ABCD"}),
    intel_audit_21Dec=dict(reported="319 forecasts, right 54.6% at 24 h, AUC 0.456, Brier skill -0.066, 77% down", surviving_now={k: v for k, v in calib([r for r in sv if not r["mkt"]], [None if r["m24"] is None else float(r["side"] * r["m24"] > 0) for r in sv if not r["mkt"]]).items() if k in ("n", "base_rate", "auc", "skill_vs_base")},
        surviving_down_share=r_(np.mean([r["side"] < 0 for r in sv]), 3), all_live_down_share=r_(np.mean([r["side"] < 0 for r in FC]), 3)),
    r2_20Dec=dict(reported="307 forecasts: Bitcoin +0.40, Gold -0.11 net % per standard trade", same_rows={a: r_(np.mean([r["net"] for r in jj if r["asset"] == a and P(JR[r["id"]]["recorded_at"]) <= blt]), 3) for a in by}, today={a: boot([r["net"] for r in jj if r["asset"] == a], [r["ep"] for r in jj if r["asset"] == a]) for a in by}),
    site_score_18Dec="59.1% (107 hit, 20 partial, 88 miss); today's figure is under bugs.site_score_with_and_without_deleted", verdicts_lost_to_no_price=sum(((e.get("outcome") or {}).get("result") or {}).get("verdict") == "no_price" for e in EV.values() if ((e.get("prediction") or {}).get("forecast") or {}) and not e["prediction"]["forecast"].get("note")))

# ------------------------------------------------------------------ the row-level table
dA = collections.defaultdict(dict); nt = collections.defaultdict(dict)
for r in LED:
    if r["type"] == "decision" and not r["control"] and r["event_id"]:
        x = r["action"]; rs = r.get("reason", "")
        dA[r["event_id"]][r["portfolio"]] = x if x == "open" else "blocked: already holding" if "already holding" in rs else f"{x}: {rs[:45]}" if x in ("none", "rejected") else x
for p, u in UL.items():
    for r in u:
        if r["type"] == "decision": dA[r["event_id"]][p] = r["action"] if r["action"] != "wait" else dA[r["event_id"]].get(p, "wait")
for t in REAL: nt[t["event_id"]][t["portfolio"]] = nt[t["event_id"]].get(t["portfolio"], 0) + t["net_pnl"]
cols = ["row", "id", "portfolio", "asset", "direction", "made_utc", "window_h", "state", "title", "sources_at_decision", "news_age_min", "label_source", "event_type", "novelty", "move_pub_to_detect_pct", "move_pub_to_decision_pct", "share_done_before_detection",
        "share_done_before_decision", "interpretation", "later_deleted_as_duplicate", "scored_on", "direction_right_window", "direction_right_24h", "stated_probability", "stated_size_pct", "realised_window_move_pct", "action_A", "action_B", "action_C", "action_D", "action_U", "action_UB", "action_UG",
        "news_changed_decision", "side", "exit_reason", "gross_pct", "fees_usd", "slippage_usd", "funding_usd", "net_pct", "net_usd", "random_entry_same_event_pct", "random_entry_same_side", "random_selector_same_event_pct", "opposite_side_gross_pct",
        "conventional_position", "conventional_same_period_pct", "hold_same_period_pct", "episode"]
def base(r):
    l = r["lab"] or {}; b = r["asset"] == "Bitcoin"
    return dict(id=r["id"], asset=r["asset"], direction=r["dir"], made_utc=iso(r["made"]), window_h=r["win"], state=r["state"], title=r["title"][:90], sources_at_decision=r["src"], news_age_min=r_(r["age"], 1), label_source=l.get("label_source", "none"),
        event_type=l.get("event_type", "market_triggered" if r["mkt"] else "unknown"), novelty=l.get("novelty", "unknown"), move_pub_to_detect_pct=r_(r["pre_det"], 3), move_pub_to_decision_pct=r_(r["pre_dec"], 3), share_done_before_detection=r_(r.get("sh_det"), 3), share_done_before_decision=r_(r.get("sh_dec"), 3),
        interpretation=r["interp"], later_deleted_as_duplicate="yes" if r.get("deleted") else "no", scored_on="" if r["pend"] else "journal 1-min" if r["id"] in JR else "MINT 5-min/hourly prices", direction_right_window="pending" if r["pend"] else int(r["mend"] > 0), direction_right_24h="pending" if r["m24"] is None else int(r["side"] * r["m24"] > 0), stated_probability=r["p"], stated_size_pct=r["size"], realised_window_move_pct=r_(r["mend_raw"], 3),
        conventional_position=r_(conv_pos(r["made"]), 3) if b else (0.0 if r["made"] >= P("2026-12-22T00:00:00Z") else "unknown"), episode=r["ep"])
def conv_ret(r, t0, t1):
    h = mv(r["asset"], t0, t1); c = r["conventional_position"]
    return dict(hold_same_period_pct=r_(h, 3), conventional_same_period_pct=r_(c * h, 3) if isinstance(c, float) and h is not None else "unknown" if h is not None else None)
with open(f"{HERE}/table.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, cols, extrasaction="ignore"); w.writeheader()
    for r in FC:
        b = dict(base(r), row="forecast", portfolio="standard hypothetical trade"); b["side"] = r["side"]
        b.update({f"action_{p}": dA[r["id"]].get(p, "") for p in ("A", "B", "C", "D", "U", "UB", "UG")})
        tr = [p for p in "ABCDU" if p in nt[r["id"]]]
        b["news_changed_decision"] = ("before the trial" if r["made"] < t9 else f"yes: {'/'.join(tr)} traded" if tr else "no trade closed on it")
        if not r["pend"]:
            b.update(exit_reason=r["why"], gross_pct=r["gross"], fees_usd=r_(-100 * r["not"] * COST, 2), net_pct=r["net"], net_usd=r_(100 * r["not"] * r["net"], 2), opposite_side_gross_pct=r_(r["opp"], 3))
        for k in "FE":
            x = ctl[k].get(r["id"], [])
            if x: b["random_entry_same_event_pct" if k == "F" else "random_selector_same_event_pct"] = r_(np.mean([z["ret"] for z in x]), 3)
        b.update(conv_ret(b, r["made"], r["made"] + 3600 * r["win"])); w.writerow(b)
    for t in sorted(REAL, key=lambda t: (t["portfolio"], t["t0"])):
        b = dict(base(t["fc"]), row="trade", portfolio=t["portfolio"], side=t["side"], exit_reason=t["exit_reason"], gross_pct=r_(t["g0"], 3), fees_usd=r_(-t["fees"], 2), slippage_usd=r_(-t["entry_slip_cost"] - t["exit_slip_cost"], 2), funding_usd=r_(t["funding"], 2),
                 net_pct=r_(t["ret"], 3), net_usd=r_(t["net_pnl"], 2), random_entry_same_event_pct=r_(t["F"], 3), random_entry_same_side=f"{t['F_same'][0]} of {t['F_same'][1]}", random_selector_same_event_pct=r_(t["E"], 3), opposite_side_gross_pct=r_(t["opp"], 3))
        b["news_changed_decision"] = ("yes: opened by the alert; direction beat random entry" if t["F"] is not None and t["ret"] > t["F"] else "yes: opened by the alert; direction did not beat random entry" if t["F"] is not None else "yes: opened by the forecast; no random-entry control")
        b.update(conv_ret(b, t["t0"], t["t1"])); w.writerow(b)
json.dump(OUT, open(f"{HERE}/results.json", "w"), indent=1)
if __name__ == "__main__":
    print(json.dumps(OUT, indent=1)[:200000])
