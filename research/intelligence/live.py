"""The adaptive shadow and the forecast record on new days. Paper only: public prices in, log rows out, no account, key or order.

  live.py run            once a day, about 06:45 UTC, after Best MINT's own 06:04 run
  live.py launch DAY     freeze the rules; DAY is the first scored day (needs AP's yes)
  live.py card           rewrite live/scorecard.json from what is stored

ISOLATION. It reads Best MINT's log (FWD-V1) from GitHub and writes only inside its own live/ folder. The frozen twin IS that log.
ORDER. (1) take in finished rows, (2) teach the learner, (3) write down forecasts and sizes for windows that start later. A size for UTC day D
is logged on day D-1; a gold size for the session after S is logged on S before New York closes. What was not logged in time counts as size 1.
LOCKED MONTHS. Outcomes from 1 July 2025 to the launch teach nothing: prices of that time only warm up averages and swings.
"""
import csv, datetime as dt, hashlib, io, json, math, os, sys, time, urllib.request
from zoneinfo import ZoneInfo
import numpy as np
import core as C, forecast as F, learner as L, mistakes as X, stream as S, walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.environ.get("INTEL_LIVE", f"{HERE}/live")
UTC, DAY, H6 = dt.timezone.utc, dt.timedelta(days=1), dt.timedelta(hours=6)
FWD = "https://raw.githubusercontent.com/JCurve-Investments/mint/claude/project-thread-1hg7pr/research/ideal/forward/v14/"
NEWS = "https://raw.githubusercontent.com/JCurve-Investments/mint/main/data/seen_events.json"
FROZEN = ("core.py", "forecast.py", "learner.py", "walk.py", "stream.py", "mistakes.py", "score.py", "live.py", "STANDARD.md", "standards.json", "data/btc_past.json", "data/gold_past.json")
PPY = {"btc": 365, "gold": 252}
LOCK = "2025-06-30"


# ------------------------------------------------------------------ small tools
def raw(url, tries=5):
    for i in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        except Exception as e: err = e; time.sleep(2 * 2 ** i)
    raise RuntimeError(f"{url.split('?')[0]}: {err}")


def rows_of(name):
    p = f"{LIVE}/{name}.jsonl"
    return [json.loads(x) for x in open(p)] if os.path.exists(p) else []


def digest(r): return hashlib.sha256(json.dumps({k: v for k, v in r.items() if k != "hash"}, sort_keys=True).encode()).hexdigest()[:16]


def add(name, r):
    old = rows_of(name); r = r | dict(prev=old[-1]["hash"] if old else "0" * 16); r["hash"] = digest(r)
    with open(f"{LIVE}/{name}.jsonl", "a") as f: f.write(json.dumps(r) + "\n")
    return r


def broken():
    P = []
    for n in ("inputs", "sizes", "forecasts", "daily", "lessons", "faults"):
        prev = "0" * 16
        for i, r in enumerate(rows_of(n), 1):
            if r["prev"] != prev or r["hash"] != digest(r): P.append(f"{n} line {i} altered, removed or moved"); break
            prev = r["hash"]
    return P


def fingerprint():
    h = hashlib.sha256()
    for f in FROZEN: h.update(open(f"{HERE}/{f}", "rb").read())
    return h.hexdigest()[:16]


# ------------------------------------------------------------------ sources
def btc_new(now):
    """Coinbase price at 6-hour marks since the past file ends."""
    out, a = {}, dt.datetime(2025, 6, 28, tzinfo=UTC)
    while a < now:
        e = a + 299 * H6
        for x in json.loads(raw(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=21600&start={a:%Y-%m-%dT%H:%M:%SZ}&end={e - H6:%Y-%m-%dT%H:%M:%SZ}")):
            t = dt.datetime.fromtimestamp(x[0], UTC) + H6
            if t <= now and x[4] > 0: out[f"{t:%Y-%m-%dT%H:%M:%SZ}"] = float(x[4])
        a = e
    return out


def gold_new(now):
    """Finished New York sessions, dated in New York (Yahoo's own offset moves summer days by one)."""
    a = json.loads(raw(f"https://query1.finance.yahoo.com/v8/finance/chart/GC=F?period1=1750000000&period2={int(now.timestamp())}&interval=1d"))["chart"]["result"][0]
    out = {}
    for t, c in zip(a["timestamp"], a["indicators"]["quote"][0]["close"]):
        d = dt.datetime.fromtimestamp(t, ZoneInfo("America/New_York")).date()
        if c and c > 0 and dt.datetime(d.year, d.month, d.day, 22, tzinfo=UTC) <= now: out[str(d)] = float(c)
    return out


def best_mint():
    get = lambda p: raw(FWD + p).decode()      # noqa: E731
    return dict(decisions=[r for r in csv.DictReader(io.StringIO(get("log/decisions.csv"))) if r["model"] == "version 1"], daily=list(csv.DictReader(io.StringIO(get("log/daily.csv")))),
                btc=json.loads(get("data/btc_6h.json")), gold=json.loads(get("data/gold.json")))


# ------------------------------------------------------------------ finished rows of the frozen twin
def frozen_btc(B, day):
    """Gain on the price after costs, and weight, of Best MINT's Bitcoin half over one UTC day: the same sum as its own log."""
    d = dt.date.fromisoformat(day); m = [dt.datetime(d.year, d.month, d.day, tzinfo=UTC) + i * H6 for i in range(5)]
    px = {X.when(k): v for k, v in B["btc"].items()}; g = w = 0.
    for h in (0, 6, 12, 18):
        q = [r for r in B["decisions"] if r["book"] == f"btc {h:02d}"]
        for s, e in zip(m, m[1:]):
            o = next((r for r in reversed(q) if X.when(r["decision_utc"]) <= s), None)
            if o: x = float(o["held_weight"]); w += x / 16; g += x * (px[e] - px[s]) / float(o["price"]) / 4 if x else 0.
        g -= sum(float(r["cost_actual"] or 0) for r in q if m[0] <= X.when(r["decision_utc"]) < m[4]) / 4
    return g, w


def frozen_gold(B, before, session):
    """The same for gold from the close of session `before` to the close of `session`: the size decided on a finished session older than `before`, logged by its date."""
    days = sorted(B["gold"]); w = c = 0.
    j = days.index(session)
    for r in B["decisions"]:
        if r["book"] != "gold": continue
        if j >= 2 and r["note"] <= days[j - 2] and r["decision_utc"][:10] <= before: w = float(r["held_weight"])
        if before < r["decision_utc"][:10] <= session: c += float(r["cost_actual"] or 0)
    return w * (B["gold"][session] / B["gold"][before] - 1) - c, w


def funding(note):
    try: return float(note.split("funding ")[1].split(" bp")[0]) / 1e4
    except (IndexError, ValueError): return 0.


# ------------------------------------------------------------------ the learners
def seeds(launch):
    """Everything learned from the past up to 30 June 2025, rebuilt from the frozen price files on every run."""
    A = S.past(f"{HERE}/data/btc_past.json", f"{HERE}/data/gold_past.json"); out = {}
    for a in A:
        _, _, s = W.walk(A[a], PPY[a]); _, _, z = W.walk(W.placebo_rows(A[a]), PPY[a])
        for q in (s, z): q["was"] = 0.; q["past_events"] = len(q["journal"])
        out[a] = dict(adaptive=s, placebo=z)
    return out


def taught(launch):
    """The learners after every finished new row, in order."""
    T = seeds(launch)
    for r in rows_of("inputs"):
        a = r["asset"]; base = {k: r[k] for k in ("date", "gain", "weight", "finance", "unit_cost")}
        L.learn(T[a]["adaptive"], **base, cond=r["cond"], prev_cond=r["prev_cond"]); L.learn(T[a]["placebo"], **base, cond=r["placebo"], prev_cond=r["prev_placebo"])
    return T


def situations(asset, days, p):
    """Situations at the newest close, and the meaningless ones of 400 rows earlier for the learner without information."""
    c = C.conditions(asset, days, p); n = len(p) - 1; k = n - W.PLACEBO_SHIFT
    return {x: bool(c[x][n]) for x in c}, {x: bool(c[x][k]) for x in c} | dict(always=bool(n // 50 % 2 == 0))


def size_row(asset, date): return next((r for r in rows_of("sizes") if r["asset"] == asset and r["for"] == date), None)
def on_time(r): return r is not None and r["logged"] < r["must_be_before"]
ONE = dict(adaptive=1., placebo=1., fixed=1.)


def take_in(cfg, B, p_btc, p_gold):
    """Adds one input row per asset for every row Best MINT has finished, and one daily row for the accounts."""
    have = {(r["asset"], r["date"]) for r in rows_of("inputs")}; done = {r["day"] for r in rows_of("daily")}
    for i, D in enumerate(B["daily"]):
        day = D["day"]
        if day < cfg["first"] or day in done: continue
        if i and dt.date.fromisoformat(day) - dt.date.fromisoformat(B["daily"][i - 1]["day"]) != DAY: raise RuntimeError(f"Best MINT's log jumps before {day}")
        f, bill = funding(D["note"]), float(D["cash"]); diff = dict.fromkeys(ONE, 0.); fault = []
        g, w = frozen_btc(B, day); part = [("btc", day, day, g, w, f, 1)]
        upto = lambda r: r["note"].split("gold to ")[1][:10]      # noqa: E731
        a, b = upto(B["daily"][i - 1]) if i else "", upto(D); G = sorted(B["gold"]); gold = 0.
        for j in range(1, len(G)):
            if a < G[j] <= b:
                x, y = frozen_gold(B, G[j - 1], G[j]); n = (dt.date.fromisoformat(G[j]) - dt.date.fromisoformat(G[j - 1])).days
                gold += x; part.append(("gold", G[j], G[j - 1], x, y, bill * n, n))
        # our recount of Best MINT's own day must meet its log
        hg = next((float(r["held_weight"]) for r in reversed(B["decisions"]) if r["book"] == "gold" and r["decision_utc"][:10] <= day), 0.)
        count = .5 * (g - (w - .75) * f - .01 / 365) + .5 * (gold + (1 - hg) * bill)
        if abs(count - float(D["candidate"])) > 3e-6: fault.append(f"our recount differs from Best MINT's log by {count - float(D['candidate']):.1e}")
        for asset, date, key, gain, weight, fin, _ in part:
            if (asset, date) in have: continue
            r = size_row(asset, key); ok = on_time(r)
            if not ok: fault.append(f"no size logged in time for {asset} {key}; size 1 used")
            m = r["size"] if ok else ONE; c = r or dict(cond=dict.fromkeys(L.CONDS, False), placebo=dict.fromkeys(L.CONDS, False))
            last = next((q for q in reversed(rows_of("inputs")) if q["asset"] == asset), None)
            px = p_btc if asset == "btc" else p_gold; v = float(C.volatility(px[-300:])[-1]); u = C.SPEC[asset]["fee"] + C.SPEC[asset]["slip"] + .02 * v
            lm, lw = (last["size"], last["weight"]) if last else (ONE, 0.)
            e = {k: L.shadow_gain(m[k], lm[k], gain, weight, lw, fin, u) for k in ONE}
            add("inputs", dict(asset=asset, date=date, gain=gain, weight=weight, finance=fin, unit_cost=u, size=m, cond=c["cond"], prev_cond=last["cond"] if last else c["cond"],
                               placebo=c["placebo"], prev_placebo=last["placebo"] if last else c["placebo"], gap=e))
            for k in ONE: diff[k] += e[k] / 2
        base = float(D["candidate"])
        add("daily", dict(day=day, frozen=base, adaptive=base + diff["adaptive"], placebo=base + diff["placebo"], fixed=base + diff["fixed"], cash=bill, remark="; ".join(fault) or ("Best MINT marked this day void" if D["void"] else "")))


def fixed_size(asset):
    """Average size of the shadow so far, weighted by what was held; changes only when a trade begins."""
    R = [r for r in rows_of("inputs") if r["asset"] == asset]
    if not R: return 1.
    if R[-1]["weight"] > 0: return R[-1]["size"]["fixed"]
    a = sum(r["size"]["adaptive"] * r["weight"] for r in R); b = sum(r["weight"] for r in R); return a / b if b else 1.


# ------------------------------------------------------------------ prices with the locked months marked
def series(now, b_new, g_new):
    b = json.load(open(f"{HERE}/data/btc_past.json")) | b_new; g = json.load(open(f"{HERE}/data/gold_past.json")) | g_new
    d, grid = S.btc_books({k: v for k, v in b.items() if k <= f"{now:%Y-%m-%dT%H:%M:%SZ}"}); gd = sorted(g)
    return {"btc": (d, grid[0]), "gold": (gd, np.array([g[k] for k in gd], float))}


def teach_mask(days, first): return np.array([x <= LOCK or x >= first for x in days])


def clean(x): return None if x is None or not np.isfinite(x) else round(float(x), 6)


def write_forecasts(cfg, now, P):
    have = {(r["asset"], r["made_at"]) for r in rows_of("forecasts")}
    for a, (days, p) in P.items():
        t = len(p) - 1
        if (a, days[t]) in have: continue
        A = F.all_of(a, days, p, teach_mask(days, cfg["first"])); out = {}
        for n in ("direction", "risk", "continuation", "false_start", "expected_profit"):
            R = A[n]; k = np.flatnonzero(np.asarray(R["t"]) == t)
            if len(k): i = int(k[-1]); out[n] = dict(mint=clean(R["mint"][i]), base=clean(R["base"][i]), speaks=bool(F.silence(R)[i]))
        out["magnitude"] = dict(mint=[clean(x) for x in A["magnitude"]["mint"][t]], base=[clean(x) for x in A["magnitude"]["base"][t]])
        start = dt.datetime.fromisoformat(days[t]).replace(tzinfo=UTC) + DAY if a == "btc" else dt.datetime(now.year, now.month, now.day, 18, tzinfo=UTC)
        add("forecasts", dict(asset=a, made_at=days[t], close=float(p[t]), logged=now.isoformat(timespec="seconds"), window_starts_after=start.isoformat(), in_time=now < start, state=C.market_state(p)[-1],
                              trend_on=bool(C.trend(a, days, p)[0][t]), says=out))


def stopped():
    """The shadow's own risk failure (STANDARD.md): 2 points lost against its twin, or a worst fall 3 points deeper. From then on it only copies the twin."""
    D = rows_of("daily"); a = np.cumprod([1.] + [1 + r["adaptive"] for r in D]); f = np.cumprod([1.] + [1 + r["frozen"] for r in D])
    fall = lambda e: 1 - e / np.maximum.accumulate(e)      # noqa: E731
    return bool((a / f - 1 <= -.02).any() or (np.maximum.accumulate(fall(a)) - np.maximum.accumulate(fall(f)) >= .03).any())


def write_sizes(now, P, T):
    halt = stopped()
    for a, (days, p) in P.items():
        date = str(now.date() + DAY) if a == "btc" else str(now.date())
        if a == "gold" and (now.weekday() > 4 or now.hour >= 18): continue
        if size_row(a, date): continue
        c, z = situations(a, days, p)
        limit = dt.datetime.combine(now.date(), dt.time(18 if a == "gold" else 23, 59 if a == "btc" else 0), UTC)
        add("sizes", {"asset": a, "for": date, "logged": now.isoformat(timespec="seconds"), "must_be_before": limit.isoformat(timespec="seconds"), "newest_close": days[-1], "cond": c, "placebo": z, "health": L.word(T[a]["adaptive"]),
                      "chance_dead": round(T[a]["adaptive"]["dead"], 3), "stopped": halt, "size": dict(adaptive=1. if halt else L.size(T[a]["adaptive"], c), placebo=L.size(T[a]["placebo"], z), fixed=fixed_size(a))})


def write_lessons(T):
    have = {(r["asset"], r["who"], r["date"], r["lesson"], r["event"]) for r in rows_of("lessons")}
    for a in T:
        for who, s in T[a].items():
            for e in s["journal"][s["past_events"]:]:
                if (a, who, e["date"], e["lesson"], e["event"]) not in have: add("lessons", dict(asset=a, who=who) | e)


def write_faults(B, first):
    have = {(r["book"], r["start"]) for r in rows_of("faults")}
    for b in ("btc 00", "btc 06", "btc 12", "btc 18", "gold"):
        for r in X.trades([x for x in B["decisions"] if x["book"] == b], {}):
            if (r["book"], r["start"]) not in have and r["end"][:10] >= first: add("faults", r)


def config():
    p = f"{LIVE}/config.json"; return json.load(open(p)) if os.path.exists(p) else None


def run(now=None):
    cfg = config()
    if not cfg: raise SystemExit("NOT LAUNCHED")
    if cfg["rules"] != fingerprint(): raise SystemExit("RULES CHANGED")
    if broken(): raise SystemExit("RECORDS ALTERED: " + "; ".join(broken()))
    now = now or dt.datetime.now(UTC); B = best_mint(); P = series(now, btc_new(now), gold_new(now))
    newest = {"btc": str(now.date()), "gold": None}
    if P["btc"][0][-1] != newest["btc"]: raise SystemExit("NO BITCOIN PRICE FOR TODAY")
    own = {k: v for k, v in B["btc"].items() if k.endswith("T00:00:00Z") and k[:10] in P["btc"][0]}
    odd = [k for k, v in own.items() if abs(P["btc"][1][P["btc"][0].index(k[:10])] / v - 1) > .005]
    if odd: print("TELL: our Bitcoin price differs from Best MINT's at", odd[-3:])
    take_in(cfg, B, P["btc"][1], P["gold"][1]); T = taught(cfg["first"]); write_lessons(T); write_faults(B, cfg["first"])
    if str(now.date() + DAY) >= cfg["first"]: write_sizes(now, P, T)
    if str(now.date()) >= cfg["first"]: write_forecasts(cfg, now, P)
    card(P, T); D = rows_of("daily")
    print(f"days {len(D)}, newest {D[-1]['day'] if D else 'none'}, remarks {sum(bool(r['remark']) for r in D)}; lessons in force:", {a: T[a]["adaptive"]["active"] for a in T}, "health:", {a: L.word(T[a]["adaptive"]) for a in T})
    if D and D[-1]["remark"]: print("TELL:", D[-1]["remark"])


def card(P=None, T=None):
    import score
    json.dump(score.card(config(), P, T), open(f"{LIVE}/scorecard.json", "w"), indent=1)


def launch(first):
    if config(): raise SystemExit("already launched")
    if dt.date.fromisoformat(first) <= dt.datetime.now(UTC).date(): raise SystemExit("the first day must be in the future")
    os.makedirs(LIVE, exist_ok=True); json.dump(dict(first=first, rules=fingerprint(), launched=dt.datetime.now(UTC).isoformat(timespec="seconds")), open(f"{LIVE}/config.json", "w"), indent=1); print("launched", first, fingerprint())


if __name__ == "__main__":
    k = sys.argv[1:] or [""]
    if k[0] == "run": run()
    elif k[0] == "launch": launch(k[1])
    elif k[0] == "card": card()
    else: raise SystemExit(__doc__)
