"""FWD-V1: version 1 against today's rules on new days, paper only (FWD_V1_PREREG.md). Public prices in, log rows out. No account, key or order anywhere.

  live.py run       log the decision for the 6-hour slot that just passed; at 06:00 UTC also gold's decision and yesterday's result
  live.py launch    freeze the rules (once)
  live.py status    status under the stopping rules
"""
import datetime as dt, hashlib, json, math, os, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import tracker as K
UTC = dt.timezone.utc; H6 = dt.timedelta(hours=6); LAM = .5 ** (1 / 20); LOG = f"{HERE}/log"; DATA = f"{HERE}/data"
NEW, OLD = "version 1", "today's rules"
RULE = {(NEW, "btc"): dict(band=.2, cap=.85), (NEW, "gold"): dict(band=.2, cap=.85), (OLD, "btc"): dict(band=.1, cap=1.), (OLD, "gold"): dict(band=.1, cap=1.)}
SPEC = dict(btc=dict(target=.40, ppy=365, fee=.0005, slip=.0003), gold=dict(target=.12, ppy=252, fee=.0025, slip=.0007)); CARRY, UPKEEP = .75, .01


# ------------------------------------------------------------------ rules
def volatility(p):
    """One-day volatility, 20-day half-life."""
    v = None
    for a, b in zip(p, p[1:]): r = b / a - 1; v = r * r if v is None else LAM * v + (1 - LAM) * r * r
    return math.sqrt(v)


def signal(asset, p):
    if asset == "btc": return p[-1] / p[-31] - 1 > 0
    return sum(p[-50:]) / 50 > sum(p[-200:]) / 200


def calendar(closes):
    """Gold's last close on every calendar day. The tested rule averages over 50 and 200 calendar days, not sessions."""
    d, end = min(closes), max(closes); out = []
    while d <= end: out.append(closes.get(d, out[-1] if out else None)); d += dt.timedelta(days=1)
    return out


def decide(asset, model, p, held, eq, pk, cal=None):
    """p: this book's own daily closes up to now. cal: the same by calendar day, for gold's averages. eq, pk: the book's equity and peak on known prices."""
    r, s = RULE[model, asset], SPEC[asset]; on = signal(asset, cal or p); v = volatility(p[-300:]); w = min(on * min(s["target"] / (v * math.sqrt(s["ppy"])), 1) * (.5 if eq < .85 * pk else 1), r["cap"])
    new = w if abs(w - held) > r["band"] or (w == 0 and held > 0) else held; return on, v, w, new, abs(new - held) * (s["fee"] + s["slip"] + .02 * v)


# ------------------------------------------------------------------ free prices
def get(u):
    for i in range(5):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read())
        except Exception as e: err = e; time.sleep(2 * 2 ** i)
    raise RuntimeError(f"{u.split('?')[0]}: {err}")


def btc_prices(slot, days=300):
    """Coinbase price at each 6-hour mark up to slot."""
    out = {}; end = slot
    while end > slot - dt.timedelta(days=days):
        a = end - 299 * H6
        for x in get(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=21600&start={a:%Y-%m-%dT%H:%M:%SZ}&end={end - H6:%Y-%m-%dT%H:%M:%SZ}"):
            t = dt.datetime.fromtimestamp(x[0], UTC) + H6
            if t <= slot: out[t] = float(x[4])
        end = a
    if slot not in out: raise RuntimeError(f"no Bitcoin price for {slot} yet")
    return out


def quote():
    q = get("https://api.exchange.coinbase.com/products/BTC-USD/ticker"); return float(q["bid"]), float(q["ask"])


def yahoo(sym, rng):
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d")["chart"]["result"][0]; return [(dt.datetime.fromtimestamp(t + r["meta"]["gmtoffset"], UTC).date(), c) for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c]


def gold_closes(slot):
    """Finished gold sessions: the bar's date is before the slot's date (a session ends by 22:00 UTC)."""
    out = {}
    for d, c in yahoo("GC=F", "2y"):
        if d < slot.date(): out[d] = c
    return out


def funding(day):
    """Funding a long perpetual position paid over the UTC day (Kraken Futures, hourly)."""
    r = [x["relativeFundingRate"] for x in get("https://futures.kraken.com/derivatives/api/v3/historical-funding-rates?symbol=PF_XBTUSD")["rates"] if x["timestamp"][:10] == str(day)]
    return (sum(r) / len(r) * 24, len(r)) if len(r) >= 18 else (None, len(r))


# ------------------------------------------------------------------ own price record: the first value seen stays
def record(name, new):
    f = f"{DATA}/{name}.json"; old = json.load(open(f)) if os.path.exists(f) else {}; moved = {k: (old[k], v) for k, v in new.items() if k in old and abs(v / old[k] - 1) > .002}
    json.dump(dict(sorted((new | old).items())), open(f, "w"), indent=0); return dict(sorted((new | old).items())), moved


# ------------------------------------------------------------------ one run
def rules_hash(): return hashlib.sha256(b"".join(open(f, "rb").read() for f in (os.path.abspath(__file__), f"{HERE}/../tracker.py", f"{HERE}/FWD_V1_PREREG.md"))).hexdigest()[:16]
stamp = lambda t: t.isoformat(timespec="seconds").replace("+00:00", "Z")
def rows(): return K.read(f"{LOG}/decisions.csv")
def last(R, model, book): return next((r for r in reversed(R) if (r["model"], r["book"]) == (model, book)), None)


def btc_step(slot, bars):
    """Every Bitcoin book whose hour this is."""
    for model, book in [(NEW, f"btc {slot:%H}")] + ([(OLD, "btc 00")] if slot.hour == 0 else []):
        R = rows(); o = last(R, model, book)
        if o and o["decision_utc"] == stamp(slot): continue
        p = [bars[t] for t in sorted(bars) if t.hour == slot.hour]; px = p[-1]; held = float(o["held_weight"]) if o else 0.; eq = float(o["book_equity"]) * (1 + held * (px / float(o["price"]) - 1)) if o else 1.; pk = max(float(o["book_peak"]), eq) if o else 1.
        if len(p) < 200: raise RuntimeError(f"only {len(p)} days of Bitcoin prices")
        on, v, w, new, cost = decide("btc", model, p, held, eq, pk); d = new - held; q = actual = ""
        if d: b, a = quote(); q = a if d > 0 else b; actual = abs(d) * SPEC["btc"]["fee"] + d * (q / px - 1)
        K.decide(LOG, dict(decision_utc=stamp(slot), model=model, book=book, rules_hash=rules_hash(), newest_input_utc=stamp(slot), inputs_hash=hashlib.sha256(json.dumps(p).encode()).hexdigest()[:16], signal=int(on), price=px, target_weight=round(w, 6), held_weight=round(new, 6), volatility=round(v, 8), book_equity=round(eq, 10), book_peak=round(pk, 10), cost_modelled=round(cost, 10), cost_actual=round(actual, 10) if d else 0, action="buy" if d > 0 else "sell" if d < 0 else "none", reason="trend up" if on else "no trend", quote=q, fill_price=q, fees=round(abs(d) * SPEC["btc"]["fee"], 10)))


def gold_position(R, model, days, j):
    """Weight held from close j-1 to close j: the newest decision taken on close j-2 or earlier and logged before close j-1, where it fills."""
    if j < 2: return 0.
    w = 0.
    for r in R:
        if (r["model"], r["book"]) == (model, "gold") and r["note"] <= str(days[j - 2]) and K.when(r["decision_utc"]).date() <= days[j - 1]: w = float(r["held_weight"])
    return w


def gold_step(slot, closes):
    """Gold decides on its newest finished session; note = that session's date."""
    days = sorted(closes); p = [closes[d] for d in days]
    if len(p) < 260: raise RuntimeError(f"only {len(p)} gold sessions")
    for model in (NEW, OLD):
        R = rows(); o = last(R, model, "gold")
        if o and o["decision_utc"] == stamp(slot): continue
        first = next((r["note"] for r in R if (r["model"], r["book"]) == (model, "gold")), str(days[-1])); eq = pk = 1.
        for j in range(1, len(days)):
            if str(days[j]) > first: eq *= 1 + gold_position(R, model, days, j) * (p[j] / p[j - 1] - 1); pk = max(pk, eq)
        held = float(o["held_weight"]) if o else 0.; fresh = not o or o["note"] < str(days[-1]); on, v, w, new, cost = decide("gold", model, p, held, eq, pk, calendar(closes))
        if not fresh: new, cost = held, 0.                                              # no new session: nothing to decide
        d = new - held; K.decide(LOG, dict(decision_utc=stamp(slot), model=model, book="gold", rules_hash=rules_hash(), newest_input_utc=stamp(dt.datetime.combine(days[-1], dt.time(22), UTC)), inputs_hash=hashlib.sha256(json.dumps(p).encode()).hexdigest()[:16], signal=int(on), price=p[-1], target_weight=round(w, 6), held_weight=round(new, 6), volatility=round(v, 8), book_equity=round(eq, 10), book_peak=round(pk, 10), cost_modelled=round(cost, 10), cost_actual=round(cost, 10), action="buy" if d > 0 else "sell" if d < 0 else "none", reason=("trend up" if on else "no trend") if fresh else "no new session", note=str(days[-1])))


def result(day, bars, closes, fund, bill, R, first, booked):
    """Both accounts over one UTC day, half Bitcoin and half gold. bars: Bitcoin at 6-hour marks. fund, bill: rates for the day.
    booked: last gold session already counted, so a close the source publishes late is counted late instead of lost."""
    marks = [dt.datetime(day.year, day.month, day.day, tzinfo=UTC) + i * H6 for i in range(5)]; live = sum(m >= first for m in marks[:4]) / 4; T = {}; W = {}
    days = sorted(closes); cost = [0., 0.]; trades = 0; part = {}
    for model, books in ((NEW, [f"btc {h:02d}" for h in (0, 6, 12, 18)]), (OLD, ["btc 00"])):
        g = extra = 0.; hold = []
        for b in books:
            q = [r for r in R if (r["model"], r["book"]) == (model, b) and K.when(r["decision_utc"]) < marks[4]]
            for s, e in zip(marks, marks[1:]):
                o = next((r for r in reversed(q) if K.when(r["decision_utc"]) <= s), None); w = float(o["held_weight"]) if o else 0.; hold.append(w); g += w * (bars[e] - bars[s]) / float(o["price"]) / len(books) if o else 0.
                if s >= first: extra += (-(w - CARRY) * fund - UPKEEP / 365 if model == NEW else (1 - w) * bill) / 4 / len(books)
            for r in q:
                if K.when(r["decision_utc"]) >= marks[0]: g -= float(r["cost_actual"]) / len(books); cost[0] += .5 * float(r["cost_modelled"]) / len(books); cost[1] += .5 * float(r["cost_actual"]) / len(books); trades += r["action"] != "none"
        x = w = 0.
        for j in range(1, len(days)):
            if booked < str(days[j]) <= str(day): w = gold_position(R, model, days, j); x += w * (closes[days[j]] / closes[days[j - 1]] - 1)
        now = [r for r in R if (r["model"], r["book"]) == (model, "gold") and K.when(r["decision_utc"]).date() == day]
        for r in now: x -= float(r["cost_actual"])
        o = next((r for r in reversed(R) if (r["model"], r["book"]) == (model, "gold") and K.when(r["decision_utc"]) < marks[4]), None); hg = float(o["held_weight"]) if o else 0.; y = (1 - hg) * bill * live
        T[model] = .5 * (g + extra) + .5 * (x + y); part[model] = .5 * extra + .5 * y; W[model] = (sum(hold) / len(hold), hg)
    a = last([r for r in R if K.when(r["decision_utc"]) <= marks[0]], OLD, "btc 00"); return dict(day=str(day), champion=round(T[OLD], 10), candidate=round(T[NEW], 10), cash=round(bill * live, 10), cost_modelled=round(cost[0], 10), cost_actual=round(cost[1], 10), trades=trades, forecast_sd=a["volatility"] if a else "", btc_move=round(bars[marks[4]] / bars[marks[0]] - 1, 8), positions_differ=int(any(abs(u - v) > 1e-6 for u, v in zip(W[NEW], W[OLD]))), carry_and_interest_gap=round(part[NEW] - part[OLD], 10))


def daily_step(slot, bars, closes, c):
    D = K.read(f"{LOG}/daily.csv"); first = K.when(c["first_slot"]); day = dt.date.fromisoformat(D[-1]["day"]) + dt.timedelta(days=1) if D else first.date(); booked = D[-1]["note"].split("gold to ")[1][:10] if D else str(first.date() - dt.timedelta(days=1))
    while day < slot.date():
        f, n = funding(day); b = [x for x in yahoo("%5EIRX", "3mo") if x[0] <= day]; bill = max(b[-1][1] / 100 - .0025, 0) / 365; R = rows()
        t = dt.datetime(day.year, day.month, day.day, 6, tzinfo=UTC); gold = t < first or any(r["book"] == "gold" and r["decision_utc"] == stamp(t) for r in R)
        r = result(day, bars, closes, f or 0., bill, R, first, booked); booked = max([booked] + [str(d) for d in closes if d <= day])
        K.day(LOG, r | dict(note=f"gold to {booked}; " + (f"funding {f * 1e4:.2f} bp from {n} hours" if f is not None else "no funding data") + ("" if gold else "; gold decision missed"), void="" if f is not None and gold else 1)); day += dt.timedelta(days=1)


def run():
    c = K.config(LOG)
    if c["rules_hash"] != rules_hash(): raise SystemExit("RULES CHANGED")
    if K.verify(LOG): raise SystemExit("RECORDS ALTERED: " + "; ".join(K.verify(LOG)[:3]))
    now = dt.datetime.now(UTC); slot = now.replace(hour=now.hour // 6 * 6, minute=0, second=0, microsecond=0); late = (now - slot).total_seconds() / 60; first = K.when(c["first_slot"])
    if slot < first: raise SystemExit(f"NOT STARTED: first decision is at {c['first_slot']}")
    bars = btc_prices(slot); keep, moved = record("btc_6h", {stamp(t): p for t, p in bars.items() if t >= first - H6 * 4}); bars |= {K.when(k): v for k, v in keep.items()}
    if late <= K.LATE_MIN: btc_step(slot, bars)
    else: print(f"MISSED: {late:.0f} minutes after {stamp(slot)}, no decision logged")
    if slot.hour >= 6:                                                                    # results can be caught up later in the day; decisions can't
        closes = gold_closes(slot); k, m = record("gold", {str(d): v for d, v in closes.items() if d >= first.date() - dt.timedelta(days=7)}); closes |= {dt.date.fromisoformat(d): v for d, v in k.items()}; moved |= m
        if slot.hour == 6 and late <= K.LATE_MIN: gold_step(slot, closes)
        daily_step(slot, bars, closes, c)
    if moved: print("PRICE REVISED BY SOURCE (first value kept):", moved)
    s = K.evaluate(LOG); json.dump(s, open(f"{HERE}/status.json", "w"), indent=1); n = [r for r in rows() if r["decision_utc"] == stamp(slot)]
    for r in n: print(f"{r['model']}, {r['book']}: {r['action']}, holds {float(r['held_weight']):.0%} ({r['reason']})")
    print("STATUS", json.dumps(s))


def launch(first):
    share = json.load(open(f"{HERE}/share.json"))["champion_share"]; os.makedirs(DATA, exist_ok=True); K.init(LOG, dict(candidate=NEW, champion=OLD, rules_hash=rules_hash(), start=first[:10], first_slot=first, slots_per_day=4, champion_share=share)); print("launched", rules_hash(), first, share)


if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else ""
    if k == "run": run()
    elif k == "launch": launch(sys.argv[2])
    elif k == "status": print(json.dumps(K.evaluate(LOG), indent=1))
    else: raise SystemExit(__doc__)
