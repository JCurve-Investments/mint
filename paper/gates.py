"""Gate study: a read-only record of EVERY MINT forecast, the four proposed gates, and what a standard paper trade
would have made, so we can measure on fresh data whether filtering helps.

It never changes the forecasting engine, the trading engine, the ledger, any portfolio or the frozen trial.
It reads data/seen_events.json, data/forecast_archive.json (forecasts of events that were later joined or removed, so
none is lost), the ledger and public Kraken prices, and writes two files of its own:
  <journal dir>/opportunities.json   one record per forecast (the decision journal; append-only in spirit)
  <page folder>/gates.json           the evaluation shown to people

WHY EVERY FORECAST. Learning only from trades that were taken teaches the wrong lesson: the rejected and missed
opportunities are the other half of every filter's result. So each forecast gets the SAME hypothetical trade whether it
passed or failed a gate, and whether or not a strategy traded it. The strategies' real results are attached alongside.

THE STANDARD HYPOTHETICAL TRADE (same rule for every forecast, fixed here):
  side   = MINT's forecast direction; decision time t0 = when the forecast was made
  entry  = open of the first 1-minute candle at least 60 s after t0
  target = MINT's forecast move; stop = the larger of the target and one normal swing over the forecast window
           (the engine's own 'ride' geometry); exits at stop, target or the end of the window, stop checked first
  cost   = ROUND_TRIP_COST_PCT, funding ignored. Bitcoin: PF_XBTUSD trades. Gold: the PAXG spot index (the perpetual's
           1-minute prints are mostly flat, which would fake stops and targets).

THE FOUR GATES (fixed before any fresh result; RULES_VERSION and the hash identify them). Only data up to t0 is used.
  fresh      news at most 60 min old at t0, and less than half the forecast move already done since the first report
  above_noise forecast move at least one normal swing over its window AND at least 4x the round-trip cost
  relevant   not a price-recap / opinion headline, and not a minor legal or crime story (MINT categories B1/B2 unless
             the headline signals something large: billions, insolvency, customer funds frozen, a regulator such as the SEC)
  calendar   not in the 30 minutes before a scheduled Fed decision (14:00 New York) or US jobs / CPI release (08:30)

DECISIONS VS OUTCOMES. A single win does not make a decision good, nor a loss bad. Results are therefore only ever
judged in aggregate: per gate and combination, against random subsets of the same size, with episode-level confidence
ranges. 'ex_ante_ev_pct' records what the trade was worth by MINT's OWN stated probability at t0, so we can later test
whether that belief ranks outcomes at all.

ADOPTION. Nothing here changes a live rule. The page shows 'advantage shown' only when, on FRESH data, a gate set
has at least MIN_PASSED opportunities from MIN_EPISODES independent episodes, beats random subsets after a Holm
correction across all 15 sets, has a positive mean, and its passed-minus-rejected difference has a 95% range above
zero. Even then a human decides.
"""

import collections
import hashlib
import itertools
import json
import math
import random
import re
import statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from .util import iso, parse_time, utcnow, write_json_atomic

RULES_VERSION = 1
ROUND_TRIP_COST_PCT = 0.18
FRESH_MAX_MIN = 60
DONE_MAX_FRACTION = 0.5
NOISE_MIN = 1.0
COST_MULTIPLE = 4.0
CALENDAR_BEFORE_MIN = 30
MAX_PER_RUN = 8                 # forecasts finalised per cycle, so one cycle never does much network work
MIN_PASSED, MIN_EPISODES = 60, 30
FACTS = "at forecast"          # marks records whose facts are only those known when the forecast was made
GATES = ("fresh", "above_noise", "relevant", "calendar")
SIGN = {"up": 1, "down": -1}
NY = ZoneInfo("America/New_York")
BASE = "https://futures.kraken.com"
SERIES = {"Bitcoin": ("trade", "PF_XBTUSD"), "Gold": ("spot", "PF_PAXGUSD")}

RECAP = re.compile(r"\b(hits?|falls?|fell|rises?|rose|climbs?|slips?|slides?|drops?|jumps?|surges?|rall(y|ies)|retreats?|edges?|steadies|"
                   r"holds?|extends?|pares?|tumbles?|soars?|gains?|loses?|dips?|sinks?|rebounds?|plunges?|spikes?|eases?)\b.*"
                   r"\b(gold|bitcoin|btc|crypto|bullion|prices?)\b|\b(gold|bitcoin|btc|crypto|bullion|prices?)\b.*\b(hits?|falls?|fell|rises?|"
                   r"rose|climbs?|slips?|slides?|drops?|jumps?|surges?|rall(y|ies)|retreats?|edges?|steadies|holds?|extends?|pares?|tumbles?|"
                   r"soars?|gains?|loses?|dips?|sinks?|rebounds?|plunges?|spikes?|eases?)\b|\b(week|month|year|record|all-time)[- ](high|low|peak)\b|"
                   r"\b(outlook|price prediction|price analysis|technical analysis|forecast for|could reach|what's next|here's why|why (gold|bitcoin))\b",
                   re.I)
MAJOR = re.compile(r"\b(billion|bn\b|\$\d+(\.\d+)?\s?b\b|bankrupt\w*|insolven\w*|withdr[a]wals?|collapse\w*|\bsec\b|treasury|nationwide|"
                   r"central bank|etf)\b", re.I)
RULES_HASH = hashlib.sha256(json.dumps([RULES_VERSION, ROUND_TRIP_COST_PCT, FRESH_MAX_MIN, DONE_MAX_FRACTION, NOISE_MIN, COST_MULTIPLE,
                                         CALENDAR_BEFORE_MIN, RECAP.pattern, MAJOR.pattern]).encode()).hexdigest()[:12]


# ------------------------------------------------------------------ inputs
def _candles(venue, asset, res, start, end):
    """[(epoch_s, o, h, l, c)] with start <= t < end, oldest first. Same paging as the venue's own candle reader."""
    kind, sym = SERIES[asset]
    out, s0, to = {}, int(start.timestamp()), int(end.timestamp())
    frm = s0
    for _ in range(30):
        d = venue.get(f"{BASE}/api/charts/v1/{kind}/{sym}/{res}?from={frm}&to={to}")
        batch = []
        for c in d.get("candles") or []:
            try:
                t = int(c["time"]) // 1000
                o, h, l, cl = (float(c[k]) for k in ("open", "high", "low", "close"))
            except (KeyError, TypeError, ValueError):
                continue
            if l <= min(o, cl) and h >= max(o, cl) and l > 0:
                batch.append((t, o, h, l, cl))
        for b in batch:
            out[b[0]] = b
        if not d.get("more_candles") or not batch:
            break
        frm = batch[-1][0] + 1
    return [out[k] for k in sorted(out) if s0 <= k < to]


def _price_before(c1, t):
    """Close of the last 1-minute candle that ended at or before t (no look-ahead)."""
    best = None
    for c in c1:
        if c[0] + 60 <= t:
            best = c[4]
        else:
            break
    return best


def calendar_times(path):
    """Scheduled release instants (UTC epoch s) from the repo's backup calendar."""
    try:
        evs = json.load(open(path, encoding="utf-8")).get("events") or []
    except (OSError, ValueError):
        return []
    out = []
    for e in evs:
        try:
            y, m, d = (int(x) for x in e["date"].split("-"))
        except (KeyError, ValueError):
            continue
        hh, mm = (14, 0) if "Fed" in e.get("event", "") else (8, 30)
        out.append(datetime(y, m, d, hh, mm, tzinfo=NY).timestamp())
    return sorted(out)


def relevance(title, factor):
    t = title or ""
    if RECAP.search(t):
        return False, "price recap or opinion headline"
    if factor in ("B1", "B2") and not MAJOR.search(t):
        return False, "minor legal, crime or hack story"
    return True, "relevant"


def _forecasts(events):
    """MINT forecasts usable for the study: a live (not re-made) forecast with a direction, a size and a window."""
    for e in events:
        p = e.get("prediction") or {}
        f = p.get("forecast") or {}
        if p.get("direction") not in SIGN or not f or f.get("note") or e.get("asset") not in SERIES:
            continue
        made, mid = parse_time(f.get("made")), f.get("mid")
        if not made or mid is None or (mid > 0) != (p["direction"] == "up"):
            continue
        yield e, p, f, made


def known_at(e, made):
    """(news time, number of organisations) as MINT knew them when it made the forecast. Reports found later are left
    out: they raise the source count and can move the first report back, which the live strategies could not have seen."""
    src = e.get("sources") or []
    known = [s for s in src if s.get("found_at") and parse_time(s["found_at"]) <= made]
    first_seen = parse_time(e.get("first_seen")) or made
    if known:
        news = min(parse_time(s.get("published")) or parse_time(s["found_at"]) for s in known)
    elif src and all(s.get("found_at") for s in src):
        news = first_seen                                             # every report was found after the forecast
    else:
        news = parse_time(e.get("earliest_report")) or first_seen     # no reports (market signal) or no found times
    return news, max(len({s["organisation"] for s in known if s.get("organisation")}), 1)


def _all_events(events_path):
    """Live events plus archived ones (the live copy wins if an id is in both)."""
    live = json.load(open(events_path, encoding="utf-8")).get("events") or []
    try:
        old = json.load(open(Path(events_path).with_name("forecast_archive.json"), encoding="utf-8")).get("events") or []
    except FileNotFoundError:
        old = []
    ids = {e["id"] for e in live}
    return live + [e for e in old if e["id"] not in ids]


# ------------------------------------------------------------------ one forecast
def _done_before(c1, tn, t0, side):
    """How far (%) the price had already moved in the forecast direction between the first report and the forecast."""
    p_news, p0 = _price_before(c1, tn), _price_before(c1, t0)
    return side * 100 * (p0 / p_news - 1) if p_news and p0 else 0.0


def _is_fresh(age_min, done, mag):
    return age_min <= FRESH_MAX_MIN and done < DONE_MAX_FRACTION * mag


def correct_record(r, e, made, venue):
    """Records written before FACTS = "at forecast" used the event as it stood after the forecast window. Put the
    source count, news age and move-already-done back to what was known at the forecast; the first values are kept in
    'first_recorded'. The hypothetical trade and its result do not change. Returns False if prices are missing."""
    news, orgs = known_at(e, made)
    t0, ft = made.timestamp(), r["features"]
    age, done = round((t0 - news.timestamp()) / 60, 1), ft["done_before_pct"]
    if abs(age - ft["news_age_min"]) > 0.1:
        tn = min(news.timestamp(), t0)
        c1 = _candles(venue, r["asset"], "1m", datetime.fromtimestamp(tn - 120, timezone.utc), datetime.fromtimestamp(t0, timezone.utc))
        if _price_before(c1, t0) is None:
            return False
        done = round(_done_before(c1, tn, t0, SIGN[r["direction"]]), 4)
    else:
        age = ft["news_age_min"]
    if (orgs, age, done) != (r["sources"], ft["news_age_min"], ft["done_before_pct"]):
        r["first_recorded"] = {"sources": r["sources"], "news_age_min": ft["news_age_min"], "done_before_pct": ft["done_before_pct"],
                               "fresh": r["gates"]["fresh"]}
        r["sources"], ft["news_age_min"], ft["done_before_pct"] = orgs, age, done
        r["gates"]["fresh"] = _is_fresh(age, done, r["forecast_pct"])
        r["passes_all"] = all(r["gates"].values())
    r["facts"] = FACTS
    return True


def build_record(e, p, f, made, venue, cal, now):
    """The full record for one forecast whose window has ended, or None if prices are not available yet."""
    asset, side = e["asset"], SIGN[p["direction"]]
    t0, win = made.timestamp(), float(f.get("window_hours") or 4)
    t_end = t0 + win * 3600
    news, orgs = known_at(e, made)
    tn = min(news.timestamp(), t0)
    h1 = _candles(venue, asset, "1h", datetime.fromtimestamp(t0 - 8 * 86400, timezone.utc), datetime.fromtimestamp(t0, timezone.utc))
    h1 = [c for c in h1 if c[0] + 3600 <= t0]                       # closed hourly candles only
    c1 = _candles(venue, asset, "1m", datetime.fromtimestamp(tn - 120, timezone.utc), datetime.fromtimestamp(t_end + 120, timezone.utc))
    if len(h1) < 48 or not c1 or c1[-1][0] < t_end - 300:
        return None
    rets = [math.log(b[4] / a[4]) for a, b in zip(h1, h1[1:])]
    sig_day = statistics.pstdev(rets) * math.sqrt(24) * 100
    sig_win = sig_day * math.sqrt(max(win, 1) / 24)
    trend = 100 * (h1[-1][4] / h1[-25][4] - 1) if len(h1) >= 25 else 0.0
    mag = abs(float(f["mid"]))
    done = _done_before(c1, tn, t0, side)
    age_min = (t0 - news.timestamp()) / 60
    rel, rel_why = relevance(e.get("title"), e.get("factor"))
    before = [c for c in cal if 0 <= c - t0 <= CALENDAR_BEFORE_MIN * 60]
    g = {"fresh": _is_fresh(age_min, done, mag),
         "above_noise": mag >= NOISE_MIN * sig_win and mag >= COST_MULTIPLE * ROUND_TRIP_COST_PCT,
         "relevant": rel, "calendar": not before}
    # the standard hypothetical trade
    path = [c for c in c1 if c[0] >= t0 + 60 and c[0] < t_end]
    if not path:
        return None
    entry = path[0][1]
    tgt, stp = mag, max(mag, sig_win)
    exit_p, why, t_exit = None, "window", t_end
    for t, o, h, l, cl in path:
        adv, fav = (l, h) if side > 0 else (h, l)
        if side * 100 * (adv / entry - 1) <= -stp:
            exit_p, why, t_exit = entry * (1 - side * stp / 100), "stop", t
            break
        if side * 100 * (fav / entry - 1) >= tgt:
            exit_p, why, t_exit = entry * (1 + side * tgt / 100), "target", t
            break
    if exit_p is None:
        exit_p = path[-1][4]
    gross = side * 100 * (exit_p / entry - 1)
    move_end = side * 100 * (path[-1][4] / entry - 1)
    # downside of holding to the window end (rule R2), and the standard stop with no profit target (rule R5)
    mae = min(side * 100 * ((l if side > 0 else h) / entry - 1) for t, o, h, l, cl in path)
    r5 = next((-stp for t, o, h, l, cl in path if side * 100 * ((l if side > 0 else h) / entry - 1) <= -stp), move_end)
    prob = float(f.get("probability") or 0.5)
    return {
        "id": e["id"], "asset": asset, "direction": p["direction"], "made": iso(made), "window_h": win, "state": e.get("state"),
        "factor": e.get("factor"), "title": (e.get("title") or "")[:160], "probability": prob, "forecast_pct": round(mag, 4),
        "sources": orgs, "facts": FACTS,
        "features": {"news_age_min": round(age_min, 1), "done_before_pct": round(done, 4), "sigma_window_pct": round(sig_win, 4),
                     "sigma_daily_pct": round(sig_day, 4), "trend_24h_pct": round(trend, 4), "forecast_vs_noise": round(mag / sig_win, 3) if sig_win else None,
                     "relevance": rel_why},
        "gates": g, "passes_all": all(g.values()),
        "trade": {"entry": entry, "target_pct": round(tgt, 4), "stop_pct": round(stp, 4), "exit": round(exit_p, 6), "exit_reason": why,
                  "hours": round((t_exit - path[0][0]) / 3600, 2), "gross_pct": round(gross, 4), "net_pct": round(gross - ROUND_TRIP_COST_PCT, 4),
                  "move_to_window_end_pct": round(move_end, 4), "beyond_noise": abs(move_end) >= sig_win,
                  "worst_against_to_end_pct": round(mae, 4), "stop_no_target_net_pct": round(r5 - ROUND_TRIP_COST_PCT, 4)},
        "ex_ante_ev_pct": round(prob * tgt - (1 - prob) * stp - ROUND_TRIP_COST_PCT, 4),
        "rules": RULES_HASH, "recorded_at": iso(now),
    }


def _traded(ledger_dir):
    """Real paper results by event: {event_id: {portfolio: net $}} for the strategy portfolios A-D."""
    out = collections.defaultdict(dict)
    for f in sorted(Path(ledger_dir).glob("*.jsonl")):
        for line in open(f, encoding="utf-8"):
            if '"type": "trade"' not in line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("portfolio") in ("A", "B", "C", "D") and r.get("event_id"):
                out[r["event_id"]][r["portfolio"]] = round(out[r["event_id"]].get(r["portfolio"], 0) + r.get("net_pnl", 0), 2)
    return out


# ------------------------------------------------------------------ evaluation
def _episodes(rows):
    """Independent episodes: same asset, forecasts made within 2 hours of the previous one share an episode."""
    ep, last = {}, {}
    for r in sorted(rows, key=lambda r: r["made"]):
        t = parse_time(r["made"]).timestamp()
        k = last.get(r["asset"])
        if not k or t - k[1] > 7200:
            k = (f"{r['asset']}:{r['id']}", t)
        last[r["asset"]] = (k[0], t)
        ep[r["id"]] = k[0]
    return ep


def _boot_diff(a, b, ep, rng, n=1000):
    """95% range of mean(a) - mean(b), resampling whole episodes."""
    ga, gb = collections.defaultdict(list), collections.defaultdict(list)
    for r in a:
        ga[ep[r["id"]]].append(r["trade"]["net_pct"])
    for r in b:
        gb[ep[r["id"]]].append(r["trade"]["net_pct"])
    ka, kb, out = list(ga), list(gb), []
    if not ka or not kb:
        return None
    for _ in range(n):
        xa = [v for k in rng.choices(ka, k=len(ka)) for v in ga[k]]
        xb = [v for k in rng.choices(kb, k=len(kb)) for v in gb[k]]
        out.append(statistics.mean(xa) - statistics.mean(xb))
    out.sort()
    return [round(out[int(.025 * n)], 3), round(out[int(.975 * n) - 1], 3)]


def _p_random(sub, pool, rng, n=2000):
    """Share of random subsets of the same size whose mean net is at least as good: is the gate better than chance?"""
    if not sub or len(sub) >= len(pool):
        return None
    obs, vals = statistics.mean(r["trade"]["net_pct"] for r in sub), [r["trade"]["net_pct"] for r in pool]
    return round((1 + sum(statistics.mean(rng.sample(vals, len(sub))) >= obs for _ in range(n))) / (n + 1), 4)


def _block(rows, ep):
    if not rows:
        return {"n": 0}
    net = [r["trade"]["net_pct"] for r in rows]
    return {"n": len(rows), "episodes": len({ep[r["id"]] for r in rows}), "mean_net_pct": round(statistics.mean(net), 3),
            "total_net_pct": round(sum(net), 2), "win_rate": round(sum(x > 0 for x in net) / len(net), 3),
            "right_beyond_noise": sum(r["trade"]["beyond_noise"] and r["trade"]["move_to_window_end_pct"] > 0 for r in rows),
            "wrong_beyond_noise": sum(r["trade"]["beyond_noise"] and r["trade"]["move_to_window_end_pct"] < 0 for r in rows)}


def evaluate(rows, seed=11):
    rng, ep = random.Random(seed), _episodes(rows)
    out = {"all": _block(rows, ep), "sets": []}
    if not rows:
        return out
    for k in range(1, 5):
        for combo in itertools.combinations(GATES, k):
            acc = [r for r in rows if all(r["gates"][g] for g in combo)]
            rej = [r for r in rows if not all(r["gates"][g] for g in combo)]
            out["sets"].append({"gates": list(combo), "accepted": _block(acc, ep), "rejected": _block(rej, ep),
                                "diff_ci95": _boot_diff(acc, rej, ep, rng), "p_vs_random": _p_random(acc, rows, rng)})
    ps = sorted((s["p_vs_random"], i) for i, s in enumerate(out["sets"]) if s["p_vs_random"] is not None)
    m, worst = len(ps), 0.0
    for j, (p, i) in enumerate(ps):                                  # Holm step-down, monotone
        worst = max(worst, min(1.0, (m - j) * p))
        out["sets"][i]["p_holm"] = round(worst, 4)
    return out


def _status(s, fresh):
    a = s["accepted"]
    if not fresh:
        return "history only (in-sample, cannot show an advantage)"
    if a.get("n", 0) < MIN_PASSED or a.get("episodes", 0) < MIN_EPISODES:
        return f"collecting ({a.get('n', 0)}/{MIN_PASSED} accepted, {a.get('episodes', 0)}/{MIN_EPISODES} episodes)"
    ok = (s.get("p_holm", 1) < 0.05 and a["mean_net_pct"] > 0 and s["diff_ci95"] and s["diff_ci95"][0] > 0)
    return "advantage shown on fresh data (needs your approval before any use)" if ok else "no advantage shown"


def _beliefs(rows):
    """Does MINT's own stated probability rank outcomes? Mean realised net by ex-ante value band."""
    bands = [(-9, -0.5), (-0.5, 0), (0, 0.5), (0.5, 9)]
    out = []
    for lo, hi in bands:
        x = [r["trade"]["net_pct"] for r in rows if lo <= r["ex_ante_ev_pct"] < hi]
        out.append({"ex_ante_ev_pct": f"{lo} to {hi}", "n": len(x), "mean_net_pct": round(statistics.mean(x), 3) if x else None})
    return out


def _quadrants(rows):
    """Decision vs outcome, for the all-gates rule: kept-and-won, kept-and-lost, skipped-would-have-won, skipped-would-have-lost."""
    q = collections.Counter((("kept" if r["passes_all"] else "skipped"), ("won" if r["trade"]["net_pct"] > 0 else "lost")) for r in rows)
    return {f"{a} / {b}": q[(a, b)] for a in ("kept", "skipped") for b in ("won", "lost")}


# ------------------------------------------------------------------ entry point
def run(events_path, docs_dir, journal_dir, ledger_dir, venue, calendar_path, now=None):
    now = now or utcnow()
    journal_dir, docs_dir = Path(journal_dir), Path(docs_dir)
    jpath = journal_dir / "opportunities.json"
    try:
        J = json.load(open(jpath, encoding="utf-8"))
    except (OSError, ValueError):
        J = {"inception": iso(now), "rules": RULES_HASH, "rules_version": RULES_VERSION, "items": {}, "unavailable": {}}
    J.setdefault("unavailable", {})
    events = _all_events(events_path)
    cal, done, changed, corrected = calendar_times(calendar_path), 0, False, False
    for e, p, f, made in _forecasts(events):                          # records written before the facts were fixed
        r = J["items"].get(e["id"])
        tries = J.setdefault("uncorrected", {})
        if not r or r.get("facts") == FACTS or parse_time(r["made"]) != made or tries.get(e["id"], 0) >= 3 or done >= MAX_PER_RUN:
            continue
        try:
            ok = correct_record(r, e, made, venue)
        except Exception:                                             # a network or data error: retried on later cycles
            ok = False
        if ok:
            corrected = True
            tries.pop(e["id"], None)
        else:                                                         # give up after 3 failed attempts, keep the old values
            done, changed = done + 1, True
            tries[e["id"]] = tries.get(e["id"], 0) + 1
    changed |= corrected
    for e, p, f, made in sorted(_forecasts(events), key=lambda x: x[3]):
        if e["id"] in J["items"] or done >= MAX_PER_RUN:
            continue
        if made.timestamp() + float(f.get("window_hours") or 4) * 3600 + 600 > now.timestamp():
            continue                                                  # window not over yet
        if J["unavailable"].get(e["id"], 0) >= 3:
            continue
        done += 1
        try:
            rec, err = build_record(e, p, f, made, venue, cal, now), None
        except Exception as ex:                                       # a network or data error: retried on later cycles
            rec, err = None, str(ex)[:160]
        if rec:
            J["items"][e["id"]] = rec
            J["unavailable"].pop(e["id"], None)
        else:                                                         # give up after 3 failed attempts
            J["unavailable"][e["id"]] = J["unavailable"].get(e["id"], 0) + 1
            if err:
                J.setdefault("errors", {})[e["id"]] = err
        changed = True
    traded = _traded(ledger_dir)
    for r in J["items"].values():
        tb = traded.get(r["id"], {})
        if r.get("traded_by") != tb:
            r["traded_by"], changed = tb, True
    if changed or not jpath.exists():
        journal_dir.mkdir(parents=True, exist_ok=True)
        write_json_atomic(jpath, J)
    out_path = docs_dir / "gates.json"
    if not changed and out_path.exists():
        return
    inc = parse_time(J["inception"])
    rows = list(J["items"].values())
    fresh = [r for r in rows if parse_time(r["made"]) >= inc]
    hist = [r for r in rows if parse_time(r["made"]) < inc]
    try:
        prev = json.load(open(out_path, encoding="utf-8"))
    except (OSError, ValueError):
        prev = {}
    same_hist = not corrected and (prev.get("history") or {}).get("all", {}).get("n") == len(hist) and prev.get("rules") == J["rules"]
    res = {"generated": iso(now), "inception": J["inception"], "rules": J["rules"], "rules_version": J["rules_version"],
           "cost_pct": ROUND_TRIP_COST_PCT, "note": "Read-only study. Every MINT forecast gets the same hypothetical trade; gates only label it. "
           "Nothing here changes a live rule.", "fresh": evaluate(fresh),
           "history": {"all": prev["history"]["all"], "sets": prev["history"]["sets"]} if same_hist and hist else evaluate(hist)}
    for key, isf in (("fresh", True), ("history", False)):
        for s in res[key]["sets"]:                                    # (history sets are reused once history stops growing)
            s["status"] = _status(s, isf)
        sub = fresh if isf else hist
        res[key]["single_gate_counts"] = {g: {"pass": sum(r["gates"][g] for r in sub), "fail": sum(not r["gates"][g] for r in sub)} for g in GATES}
        res[key]["belief_vs_outcome"] = _beliefs(sub)
        res[key]["decision_vs_outcome"] = _quadrants(sub)
        res[key]["real_trades"] = {"events_traded": sum(bool(r.get("traded_by")) for r in sub),
                                   "net_usd_passing_all_gates": round(sum(v for r in sub if r["passes_all"] for v in (r.get("traded_by") or {}).values()), 2),
                                   "net_usd_failing_a_gate": round(sum(v for r in sub if not r["passes_all"] for v in (r.get("traded_by") or {}).values()), 2)}
    docs_dir.mkdir(parents=True, exist_ok=True)
    write_json_atomic(out_path, res)
