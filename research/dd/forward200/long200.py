"""FWD-LONG200: Best MINT with Bitcoin at half size below its 200-day average, against frozen Best MINT, on new days. Paper only (FWD_LONG200_PREREG.md).
Public prices in, log rows out. No account, key or order anywhere. v14/live.py and tracker.py are unchanged copies of FWD-V1's code: prices, sizes, costs, gold and records come from there.

  long200.py run              log the decisions of the 6-hour slot that just passed; at 06:00 UTC also gold's; from 06:00 UTC yesterday's result
  long200.py launch <slot>    freeze the rules (once)
  long200.py status           status under the stopping rules, and both accounts side by side
"""
import hashlib, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/v14"); import live as L
K, dt, UTC, H6 = L.K, L.dt, L.UTC, L.H6
NEW, OLD = "200-day rule", "Best MINT"; L.NEW, L.OLD = NEW, OLD; L.LOG, L.DATA = f"{HERE}/log", f"{HERE}/data"
L.RULE = {(m, a): dict(band=.2, cap=.85) for m in (NEW, OLD) for a in ("btc", "gold")}
DAYS, LOW, SHARE, MAX_DAYS = 200, .5, .969, 1095; BOOKS = [f"btc {h:02d}" for h in (0, 6, 12, 18)]


def rules_hash(): return hashlib.sha256(b"".join(open(f"{HERE}/{f}", "rb").read() for f in ("long200.py", "v14/live.py", "tracker.py", "FWD_LONG200_PREREG.md"))).hexdigest()[:16]
L.rules_hash = lambda: rules_hash()


def state(model, p): return LOW if model == NEW and p[-1] < math.fsum(p[-DAYS:]) / DAYS else 1.


def decide(model, p, held, eq, pk, before):
    """Best MINT's own decision for one book; for the challenger the wished size is halved below the average, before the .85 cap as MINT's brake is. A change of that state always trades. before: the state at the book's last decision."""
    m = state(model, p); r, s = L.RULE[model, "btc"], L.SPEC["btc"]; on = L.signal("btc", p); v = L.volatility(p[-300:]); w = min(on * min(s["target"] / (v * math.sqrt(s["ppy"])), 1) * m * (.5 if eq < .85 * pk else 1), r["cap"])
    new = w if abs(w - held) > r["band"] or (w == 0 and held > 0) or (m != before and on) else held; return on, v, w, new, abs(new - held) * (s["fee"] + s["slip"] + .02 * v), m


def btc_step(slot, bars):
    book = f"btc {slot:%H}"; p = [bars[t] for t in sorted(bars) if t.hour == slot.hour]; px = p[-1]; q2 = None
    if len(p) < 260: raise RuntimeError(f"only {len(p)} days of Bitcoin prices")
    for model in (NEW, OLD):
        o = L.last(L.rows(), model, book)
        if o and o["decision_utc"] == L.stamp(slot): continue
        held = float(o["held_weight"]) if o else 0.; eq = float(o["book_equity"]) * (1 + held * (px / float(o["price"]) - 1)) if o else 1.; pk = max(float(o["book_peak"]), eq) if o else 1.
        on, v, w, new, cost, m = decide(model, p, held, eq, pk, float(o["note"].split()[-1]) if o else 1.); d = new - held; q = actual = ""
        if d: q2 = q2 or L.quote(); q = q2[1] if d > 0 else q2[0]; actual = abs(d) * L.SPEC["btc"]["fee"] + d * (q / px - 1)
        K.decide(L.LOG, dict(decision_utc=L.stamp(slot), model=model, book=book, rules_hash=rules_hash(), newest_input_utc=L.stamp(slot), inputs_hash=hashlib.sha256(json.dumps(p).encode()).hexdigest()[:16], signal=int(on), price=px, target_weight=round(w, 6), held_weight=round(new, 6), volatility=round(v, 8), book_equity=round(eq, 10), book_peak=round(pk, 10), cost_modelled=round(cost, 10), cost_actual=round(actual, 10) if d else 0, action="buy" if d > 0 else "sell" if d < 0 else "none", reason=("trend up" if on else "no trend") + (", below 200-day average" if p[-1] < math.fsum(p[-DAYS:]) / DAYS else ", above 200-day average"), quote=q, fill_price=q, fees=round(abs(d) * L.SPEC["btc"]["fee"], 10), note=f"size factor {m:g}"))


def result(day, bars, closes, fund, bill, R, first, booked):
    """Both accounts over one UTC day, half Bitcoin (four books and the hedged funding book) and half gold, exactly as FWD-V1 counts version 1."""
    marks = [dt.datetime(day.year, day.month, day.day, tzinfo=UTC) + i * H6 for i in range(5)]; live = sum(m >= first for m in marks[:4]) / 4; T, W, part = {}, {}, {}; days = sorted(closes); cost = [0., 0.]; trades = 0
    for model in (NEW, OLD):
        g = extra = 0.; hold = []
        for b in BOOKS:
            q = [r for r in R if (r["model"], r["book"]) == (model, b) and K.when(r["decision_utc"]) < marks[4]]
            for s, e in zip(marks, marks[1:]):
                o = next((r for r in reversed(q) if K.when(r["decision_utc"]) <= s), None); w = float(o["held_weight"]) if o else 0.; hold.append(w); g += w * (bars[e] - bars[s]) / float(o["price"]) / 4 if o else 0.
                if s >= first: extra += (-(w - L.CARRY) * fund - L.UPKEEP / 365) / 16
            for r in q:
                if K.when(r["decision_utc"]) >= marks[0]: g -= float(r["cost_actual"]) / 4; cost[0] += .125 * float(r["cost_modelled"]); cost[1] += .125 * float(r["cost_actual"]); trades += r["action"] != "none"
        x = 0.
        for j in range(1, len(days)):
            if booked < str(days[j]) <= str(day): x += L.gold_position(R, model, days, j) * (closes[days[j]] / closes[days[j - 1]] - 1)
        for r in R:
            if (r["model"], r["book"]) == (model, "gold") and K.when(r["decision_utc"]).date() == day: x -= float(r["cost_actual"])
        o = next((r for r in reversed(R) if (r["model"], r["book"]) == (model, "gold") and K.when(r["decision_utc"]) < marks[4]), None); hg = float(o["held_weight"]) if o else 0.; y = (1 - hg) * bill * live
        T[model] = .5 * (g + extra) + .5 * (x + y); part[model] = .5 * extra + .5 * y; W[model] = (*hold, hg)
    a = L.last([r for r in R if K.when(r["decision_utc"]) <= marks[0]], OLD, "btc 00"); return dict(day=str(day), champion=round(T[OLD], 10), candidate=round(T[NEW], 10), cash=round(bill * live, 10), cost_modelled=round(cost[0], 10), cost_actual=round(cost[1], 10), trades=trades, forecast_sd=a["volatility"] if a else "", btc_move=round(bars[marks[4]] / bars[marks[0]] - 1, 8), positions_differ=int(any(abs(u - v) > 1e-6 for u, v in zip(W[NEW], W[OLD]))), carry_and_interest_gap=round(part[NEW] - part[OLD], 10))
L.result = result


def side_by_side():
    D = K.read(f"{L.LOG}/daily.csv"); o = {}
    for k, m in (("candidate", NEW), ("champion", OLD)): x = [float(r[k]) for r in D]; o[m] = dict(money_from_10000=round(10000 * math.prod(1 + v for v in x), 2), worst_fall_pct=round(100 * K.fall(x), 2) if x else 0.)
    return o | dict(days=len(D), days_with_different_positions=sum(r["positions_differ"] == "1" for r in D))


def run():
    c = K.config(L.LOG)
    if c["rules_hash"] != rules_hash(): raise SystemExit("RULES CHANGED")
    if K.verify(L.LOG): raise SystemExit("RECORDS ALTERED: " + "; ".join(K.verify(L.LOG)[:3]))
    now = dt.datetime.now(UTC); slot = now.replace(hour=now.hour // 6 * 6, minute=0, second=0, microsecond=0); late = (now - slot).total_seconds() / 60; first = K.when(c["first_slot"])
    if slot < first: raise SystemExit(f"NOT STARTED: first decision is at {c['first_slot']}")
    bars = L.btc_prices(slot); keep, moved = L.record("btc_6h", {L.stamp(t): p for t, p in bars.items() if t >= first - H6 * 4}); bars |= {K.when(k): v for k, v in keep.items()}
    if late <= K.LATE_MIN: btc_step(slot, bars)
    else: print(f"MISSED: {late:.0f} minutes after {L.stamp(slot)}, no decision logged")
    if slot.hour >= 6:
        closes = L.gold_closes(slot); k, m = L.record("gold", {str(d): v for d, v in closes.items() if d >= first.date() - dt.timedelta(days=7)}); closes |= {dt.date.fromisoformat(d): v for d, v in k.items()}; moved |= m
        if slot.hour == 6 and late <= K.LATE_MIN: L.gold_step(slot, closes)
        L.daily_step(slot, bars, closes, c)
    if moved: print("PRICE REVISED BY SOURCE (first value kept):", moved)
    s = K.evaluate(L.LOG) | dict(accounts=side_by_side()); json.dump(s, open(f"{HERE}/status.json", "w"), indent=1)
    for r in [r for r in L.rows() if r["decision_utc"] == L.stamp(slot)]: print(f"{r['model']}, {r['book']}: {r['action']}, holds {float(r['held_weight']):.0%} ({r['reason']})")
    print("STATUS", json.dumps(s))


def launch(first):
    os.makedirs(L.DATA, exist_ok=True); K.init(L.LOG, dict(candidate=NEW, champion=OLD, rules_hash=rules_hash(), start=first[:10], first_slot=first, slots_per_day=4, champion_share=SHARE, max_days=MAX_DAYS)); print("launched", rules_hash(), first)


if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else ""
    if k == "run": run()
    elif k == "launch": launch(sys.argv[2])
    elif k == "status": print(json.dumps(K.evaluate(L.LOG) | dict(accounts=side_by_side()), indent=1))
    else: raise SystemExit(__doc__)
