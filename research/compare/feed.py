#!/usr/bin/env python3
"""Builds feed/feed.json (format mint-feed/1, SCHEMA.md) from the logs of the paper tests. Read only: it decides nothing and changes no log.

  feed.py            build feed/feed.json from the running tests
  feed.py example    build feed/example.json from a made-up world (never a result)
If one test's log can't be read, that account keeps its last good figures and the fault is listed."""
import csv, io, json, math, os, sys
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f"{HERE}/forward")
import compare as C  # noqa: E402

F, X, UTC, ONE = C.F, C.X, timezone.utc, timedelta(days=1)
START, MONEY = C.START, C.MONEY
S0 = f"{START}T00:00:00Z"
BUY_COST = dict(btc=.0008, gold=.0032)                                        # buy-and-hold pays the running test's own fee and slippage once
BEST_BOOKS = {"btc 00": .125, "btc 06": .125, "btc 12": .125, "btc 18": .125, "gold": .5}
r2, r4 = lambda x: round(x + 0., 2), lambda x: round(x + 0., 4)  # noqa: E731

TEXT = dict(
    best_mint=dict(
        name="Best MINT", short="The original, kept as the benchmark", test="FWD-V1",
        about="Half Bitcoin, half gold. Each is bought only in an uptrend, and held smaller when prices swing more.",
        rules=["Bitcoin is bought when it stands above its price 30 days ago. Four equal parts decide at 00:00, 06:00, 12:00 and 18:00 UTC.",
               "Gold is bought when its 50-day average is above its 200-day average. It decides once a day.",
               "Each part is at most 85% invested, less when prices swing more, and half as much after falling 15% from its own peak.",
               "Money waiting for Bitcoin earns funding through a hedged position. Money waiting for gold earns the Treasury bill rate less 0.25%."],
        other_instruments=["The waiting Bitcoin money is modelled as coins paired with a Kraken Futures contract, which earns or pays the funding rate.", "Waiting gold money is modelled at the 13-week US Treasury bill rate."],
        at_10000=dict(ok="partly", text="$10,000 is about the smallest sensible size. The record leaves out about half a point a year of small costs."),
        past=dict(return_pct=25.0, fall_pct=12.6)),
    refined_mint=dict(
        name="Refined MINT", short="Same trades, cheaper and safer to run", test="FWD-REFINED",
        about="The same buy and sell decisions as Best MINT, held in a cheaper and safer way.",
        rules=["Every decision comes from Best MINT's own rules. Nothing about when to buy or sell is changed.",
               "37.5% of the account sits in Bitcoin coins. A contract against Bitcoin cancels the part the rules don't want.",
               "Coins are spread over two exchanges and two funds, so one failure can't take everything.",
               "Gold is held in a cheaper fund, and small drifts under 2 points are left alone to save costs."],
        other_instruments=["A Kraken Futures Bitcoin contract, long or short, with Bitcoin itself as security.", "Bitcoin funds for about a third of the coins.", "Spare cash earns the Treasury bill rate less 0.25%."],
        at_10000=dict(ok="no", text="It needs two exchanges, two other keepers and a broker. Fixed charges make it sensible from about $56,000."),
        past=dict(return_pct=26.6, fall_pct=11.9)),
    refined_growth=dict(
        name="Refined GROWTH", short="A calmer trend plus crash orders", test="FWD-COMPARE",
        about="Nine tenths trend, with Bitcoin held at half size below its 200-day average, and one tenth waiting to buy sudden crashes.",
        rules=["The same trend rules as Best MINT, at 90% of the size.",
               "Bitcoin's size is halved while it trades below its 200-day average.",
               "10% of the account waits as dollars for crash orders on other coins.",
               "Held in refined MINT's cheaper and safer form."],
        other_instruments=["Crash orders buy other large coins, not Bitcoin or gold, when they fall very suddenly, and sell them soon after.", "A Kraken Futures Bitcoin contract, long or short, with Bitcoin itself as security.", "Bitcoin funds for part of the coins. Spare cash earns the Treasury bill rate less 0.25%."],
        at_10000=dict(ok="no", text="It needs refined MINT's whole set-up plus crash orders. Fixed charges make it sensible from about $56,000."),
        past=dict(return_pct=24.3, fall_pct=8.5)),
    refined_core=dict(
        name="Refined CORE", short="The careful mix, without the insurance fund", test="FWD-COMPARE",
        about="60% trend in ordinary funds, with the rest in Treasury bills, a funding reserve and crash orders.",
        rules=["60% follows the trend, half Bitcoin and half gold, through funds that trade in New York.",
               "20% is a reserve that earns Bitcoin's funding when it pays more than Treasury bills. Otherwise it earns the bill rate.",
               "10% stays in Treasury bills and 10% waits for crash orders.",
               "Bitcoin decides once a day at 15:00 New York time and trades at that day's close."],
        other_instruments=["Bitcoin is held through the IBIT fund and gold through GLDM.", "The reserve pairs IBIT with BITI, a fund that rises when Bitcoin falls.", "Treasury bills, at the 13-week rate less 0.25%.", "Crash orders buy other large coins, not Bitcoin or gold.",
                           "The catastrophe insurance fund of the original CORE needs $25 million to enter, so it is left out and its tenth of the account stays in Treasury bills instead."],
        at_10000=dict(ok="partly", text="Every fund can be bought with $10,000, but crash orders need their own exchange accounts. Fixed charges make the whole mix sensible from about $50,000."),
        past=dict(return_pct=16.5, fall_pct=5.7)),
    full_trend=dict(
        name="Full trend", short="Full size, corrected brake, crash orders", test="FWD-COMPARE",
        about="Refined MINT at full size with Bitcoin halved below its 200-day average, a repaired brake, and crash orders from spare cash.",
        rules=["The full trend, in refined MINT's cheaper and safer form.",
               "Bitcoin's size is halved while it trades below its 200-day average.",
               "The brake halves a part that has fallen 15% from its peak. The original could stay stuck; the corrected one switches both ways at once.",
               "Up to 10% of the account waits for crash orders, but only from cash the trend doesn't need."],
        other_instruments=["Crash orders buy other large coins, not Bitcoin or gold, when they fall very suddenly, and sell them soon after.", "A Kraken Futures Bitcoin contract, long or short, with Bitcoin itself as security.", "Bitcoin funds for part of the coins. Spare cash earns the Treasury bill rate less 0.25%."],
        at_10000=dict(ok="no", text="Its spare cash is thin, about 3% of the account at the lowest. Fixed charges make it sensible from about $56,000."),
        past=dict(return_pct=27.4, fall_pct=9.6)))
ORDER = ("refined_mint", "refined_growth", "refined_core", "full_trend", "best_mint")
BOOK = dict(refined_growth=C.GROWTH, refined_core=C.CORE, full_trend=C.FULL)
PAST_NOTE = "Simulated on past prices with 3% yearly funding. The rules were designed on much of the same history, so expect less from new days."
WHERE = {"contract": "Kraken Futures contract", "coins at the exchanges": "Bitcoin coins at two exchanges", "coins in funds": "Bitcoin funds", "gold": "Gold fund, priced at the gold futures close", "IBIT": "IBIT at the New York close", "GLDM": "GLDM at the New York close",
         "BITI": "BITI at the New York close"}


# ------------------------------------------------------------------ decisions in one shape, and their reasons in plain English
def decisions(rows):
    """Rows of a running test (FWD-V1, FWD-LONG200) or of FWD-COMPARE, oldest first."""
    out, last = [], {}
    for r in rows:
        gold, own = r["book"] == "gold", "held_before" in r
        w = float(r["held_weight"])
        low = r["below_200"] == "1" if own else "below 200" in r["reason"]
        brake = r["brake"] == "1" if own else float(r["book_equity"]) < .85 * float(r["book_peak"])
        quote = r["quote"]
        t, logged = r["decision_utc"], r["logged_utc"].replace("+00:00", "Z")
        out.append(dict(t=t, logged=logged, book=r["book"], asset="gold" if gold else "bitcoin", signal=int(r["signal"]), price=float(r["price"]), vol=float(r["volatility"]) * math.sqrt(252 if gold else 365), low=low, brake=brake,
                        wished=float(r["wished"] if own else r["target_weight"]), before=float(r["held_before"]) if own else last.get(r["book"], 0.), after=w, quote=float(quote) if quote else None, reason=r["reason"], session=r["session"] if own else r["note"],
                        inputs=r["source_hash"] if own else r["inputs_hash"], hash=r["hash"], late=own and r["on_time"] == "0", cost=float(r.get("cost_actual") or 0)))
        last[r["book"]] = w
    return out


def why(d):
    if d["reason"] == "no new session":
        return "The gold market has not closed since the last decision, so nothing changes."
    p = lambda x: f"{100 * x:.0f}%"  # noqa: E731
    gold, on, a, b = d["asset"] == "gold", d["signal"], d["before"], d["after"]
    if gold:
        s = "Gold's 50-day average is " + ("above its 200-day average, so the trend is up." if on else "below its 200-day average, so there is no uptrend.")
    else:
        s = "Bitcoin is " + ("above its price 30 days ago, so the trend is up." if on else "below its price 30 days ago, so there is no uptrend.")
    if not on:
        return s + (" This part is sold and moves to cash." if a > 0 else " This part stays in cash.")
    s += f" Yearly price swings are about {p(d['vol'])}, so the right size is {p(d['wished'])} of this part."
    if d["low"]:
        s += " That already counts half, because Bitcoin is below its 200-day average."
    if d["brake"]:
        s += " The brake halves it, because this part is more than 15% below its own peak."
    if a == b:
        return s + f" It already holds {p(a)}, close enough that a trade isn't worth its cost."
    return s + (" It buys." if a == 0 else f" It held {p(a)}, so it buys more." if b > a else f" It held {p(a)}, so it sells some.")


CAUSE = {"daily reset": "Prices moved this holding away from its target share, so it is put back. This is upkeep, not a new view.",
         "back to its share": "Prices moved this holding more than 2 points away from its target share, so it is put back. This is upkeep, not a new view.",
         "coins back to their share": "The coins drifted from their share. Coins and contract are changed by the same amount, so the bet on Bitcoin's price stays the same.",
         "refill": "Coins are moved between the exchanges and the funds, so that the contract stays well secured. The bet on Bitcoin's price stays the same.",
         "closed by the exchange": "Bitcoin rose so fast that the exchange would have closed this contract by force, at the worst price of the hour.",
         "reopened after the refill": "The contract closed by the exchange is opened again, now that fresh security has arrived.",
         "reserve on": "Bitcoin's funding pays more than Treasury bills, so the reserve holds a Bitcoin fund and an opposite fund of the same size.",
         "reserve off": "Bitcoin's funding no longer pays more than Treasury bills, so the reserve goes back to cash."}


def record(d):
    return dict(signal=d["signal"], trend_price=None, price_seen=d["price"], volatility_pct=round(100 * d["vol"], 1), wished=d["wished"], held_before=d["before"], held_after=d["after"], below_200=d["low"], brake=d["brake"], book=d["book"], inputs_hash=d["inputs"], row_hash=d["hash"],
                reason=d["reason"])


def missed(d, quote_due=False):
    return "decision written down late" if d["late"] else "no live quote, so the modelled price was used" if quote_due and d["quote"] is None else None


def a_check(i, d, share):
    return dict(id=f"{i}-{d['t']}-{d['book'].replace(' ', '')}", t=d["t"], logged=d["logged"], asset=d["asset"], market="Bitcoin" if d["asset"] == "bitcoin" else "Gold", where=None, side="none", units=0, price=d["price"], price_kind="close", value=0, cost=0, realised=None,
                before_pct=round(100 * share * d["before"], 2), after_pct=round(100 * share * d["after"], 2), kind="decision", cause="no trade", why=why(d), missed=missed(d), decision=record(d))


def checks_of(i, D, shares, since):
    return [a_check(i, d, shares(d)) for d in reversed(D) if d["before"] == d["after"] and d["reason"] != "no new session" and not d["reason"].startswith("start") and d["t"] >= since][:60]


# ------------------------------------------------------------------ Best MINT: its day's result by part
def gold_weight(G, days, j):
    """As in FWD-V1's gold_position: the newest decision on close j-2 or earlier, taken by the day of close j-1."""
    w = 0.
    if j >= 2:
        for d in G:
            if d["session"] <= days[j - 2] and d["t"][:10] <= days[j - 1]:
                w = d["after"]
    return w


def best_day(D, row, column, booked, closes, bars, first):
    """(bitcoin, gold, other, cost, funding, interest) as parts of the account, from the test's own day result."""
    day, total, cash = row["day"], float(row[column]), float(row["cash"])
    t0 = datetime.fromisoformat(day).replace(tzinfo=UTC)
    marks = [C.stamp(t0 + timedelta(hours=6 * i)) for i in range(5)]
    note = row["note"]
    fund = float(note.split("funding ")[1].split(" bp")[0]) / 1e4 if "funding " in note else 0.
    B, G = [d for d in D if d["asset"] == "bitcoin" and d["t"] < marks[4]], [d for d in D if d["asset"] == "gold"]
    move = carry = cost = 0.
    for h in ("00", "06", "12", "18"):
        q = [d for d in B if d["book"] == f"btc {h}"]
        for s, e in zip(marks, marks[1:]):
            o = next((d for d in reversed(q) if d["t"] <= s), None)
            w = o["after"] if o else 0.
            if o:
                move += .125 * w * (bars[e] - bars[s]) / o["price"]
            if s >= first:
                carry += .125 * (-(w - .75) * fund - .01 / 365) / 4
        cost += .125 * sum(d["cost"] for d in q if d["t"] >= marks[0])
    days, x = sorted(closes), 0.
    for j in range(1, len(days)):
        if booked < days[j] <= day:
            x += .5 * gold_weight(G, days, j) * (closes[days[j]] / closes[days[j - 1]] - 1)
    gc = .5 * sum(d["cost"] for d in G if d["t"][:10] == day)
    g = next((d for d in reversed(G) if d["t"] < marks[4]), None)
    interest = .5 * (1 - (g["after"] if g else 0.)) * cash
    btc = move - cost + carry
    if abs(btc + x - gc + interest - total) > 2e-5:
        raise C.Halt(f"STOP: Best MINT's day {day} can't be split into its parts: {btc + x - gc + interest:.8f} against {total:.8f}")
    return total - (x - gc) - interest, x - gc, interest, cost + gc, carry, interest


def best_account(tests, source_of, first_day, until=None):
    """Best MINT with $10,000 on first_day. tests: {name: dict(D, days, gold, bars, column, first)}."""
    v, P, cum, series, daily, trades = MONEY, [0., 0., 0.], dict(costs=0., funding=0., interest=0.), [], [], []
    avg = {}                                                                  # average price paid for what each part holds
    peak, day, last, D, T = MONEY, first_day, None, [], None
    start = f"{first_day}T00:00:00Z"
    while until is None or day < until:
        T = tests[source_of(str(day))]
        row = T["days"].get(str(day))
        if not row:
            break
        D = T["D"]
        before = T["days"].get(str(day - ONE))
        booked = before["note"].split("gold to ")[1][:10] if before else str(day - ONE)
        if day == first_day:
            avg = {b: next((d["price"] for d in reversed(D) if d["book"] == b and d["t"] < start), None) for b in BEST_BOOKS}
        for d in D:
            if d["t"][:10] == str(day) and d["after"] != d["before"]:
                b, a, w, fill = d["book"], d["before"], d["after"], d["quote"] or d["price"]
                k = BEST_BOOKS[b] * v
                won = None
                if w > a:
                    avg[b] = (a * (avg.get(b) or fill) + (w - a) * fill) / w
                else:
                    won = k * (a - w) * (1 - (avg.get(b) or fill) / fill)
                gold = d["asset"] == "gold"
                whole = lambda d, w: round(100 * (BEST_BOOKS[d["book"]] * w + sum(s * next((x["after"] for x in reversed(D) if x["book"] == o and x["t"] < d["t"]), 0.) for o, s in BEST_BOOKS.items() if o != d["book"] and (o == "gold") == (d["asset"] == "gold"))), 2)  # noqa: E731
                trades.append(dict(id=f"best_mint-{d['t']}-{b.replace(' ', '')}", t=d["t"], logged=d["logged"], asset=d["asset"], market="Gold" if gold else "Bitcoin", where="Gold futures price, filled at the next close" if gold else "Coinbase quote", side="buy" if w > a else "sell",
                                   units=round((w - a) * k / fill, 8), price=fill, price_kind="close" if gold else "quote", value=r2(abs(w - a) * k), cost=r4(d["cost"] * k), realised=None if won is None else r2(won), before_pct=whole(d, a),
                                   after_pct=whole(d, w), kind="decision", cause="decision", why=why(d), missed=None if gold else missed(d, True), decision=record(d)))
        b, g, o, cost, fund, interest = best_day(D, row, T["column"], booked, T["gold"], T["bars"], T["first"])
        for i, x in enumerate((b, g, o)):
            P[i] += v * x
        for k, x in (("costs", cost), ("funding", fund), ("interest", interest)):
            cum[k] += v * x
        daily.append([str(day), r4(v * cost), r4(v * fund), r4(v * interest), 0, row["note"].split("; ", 2)[2] if row["note"].count("; ") > 1 else ""])
        v = MONEY + sum(P)
        peak = max(peak, v)
        series.append([str(day), *map(r4, (v, *P)), r4(100 * (v / peak - 1))])
        last = day
        day += ONE
    units, unreal, held = dict(bitcoin=0., gold=0.), 0., dict(bitcoin=0., gold=0.)
    if last:
        end = C.stamp(datetime(last.year, last.month, last.day, tzinfo=UTC) + ONE)
        mark = dict(bitcoin=T["bars"][end], gold=T["gold"][max(x for x in T["gold"] if x <= str(last))])
        for b, s in BEST_BOOKS.items():
            shut = max(x for x in T["gold"] if x <= str(last))                # gold decided after the last close is not filled yet
            d = next((d for d in reversed(D) if d["book"] == b and d["t"] < end and (b != "gold" or d["session"] < shut and d["t"][:10] <= shut)), None)
            if d and d["after"]:
                n = d["after"] * s * v / d["price"]
                units[d["asset"]] += n
                held[d["asset"]] += n * mark[d["asset"]]
                unreal += n * (mark[d["asset"]] - (avg.get(b) or d["price"]))
    else:
        mark = dict(bitcoin=None, gold=None)
    bad = [r for r in T["days"].values() if r["void"] and r["day"] >= str(first_day)] if T else []
    return dict(value=v, parts=P, cum=cum, series=series, daily=daily, trades=trades[::-1], units=units, held=held, mark=mark, unreal=unreal, last=last, bad=bad)


# ------------------------------------------------------------------ the other accounts: rows and trades of FWD-REFINED's and FWD-COMPARE's ledgers
def ledger_account(i, rows, trades, find, splits=()):
    """rows, trades: as compare.py writes them (text). find(trade): the decision behind it."""
    series, daily, P, peak, old = [], [], [0., 0., 0.], MONEY, dict.fromkeys(("cost", "fees", "funding", "interest", "crash"), 0.)
    equity = {}
    for r in rows:
        P = [p + float(r[k]) for p, k in zip(P, ("bitcoin", "gold", "other"))]
        v = float(r["equity"])
        peak = max(peak, v)
        now = {k: float(r[k]) for k in old}
        series.append([r["day"], r4(v), *map(r4, P), r4(100 * (v / peak - 1))])
        daily.append([r["day"], r4(now["cost"] + now["fees"] - old["cost"] - old["fees"]), *(r4(now[k] - old[k]) for k in ("funding", "interest", "crash")), r["note"]])
        old, equity[r["day"]] = now, v
    out, have, last, groups = [], {}, {}, {}
    for t in trades:
        groups.setdefault((t["t"], t["asset"], t["cause"] in CAUSE), []).append(t)
    for (when, asset, upkeep), L in groups.items():
        E = equity.get(str(date.fromisoformat(when[:10]) - ONE), MONEY)
        pos = have.setdefault(asset, {})
        coin = asset == "bitcoin" and not any(t["leg"] in C.FUNDS for t in L)   # legs of one coin share a price; funds keep their own
        size = lambda pos=pos, E=E, px=float(L[0]["price"]), coin=coin: round(100 * sum(n * (px if coin else p) for n, p in pos.values()) / E, 2)  # noqa: E731
        a, was = size(), any(abs(n) > 1e-9 for n, _ in pos.values())
        for t in L:
            sign = -1 if t["leg"] == "BITI" else 1
            n = pos.get(t["leg"], (0., 0.))[0] * math.prod(k for d, y, k in splits if y == t["leg"] and last.get((asset, y), "") < d <= when[:10])
            last[asset, t["leg"]] = when[:10]
            pos[t["leg"]] = (n + sign * float(t["units"]), float(t["price"]))
        b = size()
        if L[0]["cause"] == "reserve off" or L[0]["cause"] == "reserve on" and not was:   # opening and closing the reserve is a decision, keeping it level is upkeep
            upkeep = False
        for t in L:
            d, u = find(t), float(t["units"])
            text = CAUSE.get(t["cause"]) or ("The comparison starts here, and the account takes over what its rules already hold. " + ("Coins are bought, and a contract cancels the part the rules don't want. " if asset == "bitcoin" else "") if t["cause"] == "start" else "") + (why(d) if d else "")
            leg = {"contract": "Bitcoin contract", "coins at the exchanges": "Bitcoin coins", "coins in funds": "Bitcoin fund", "gold": "Gold fund"}.get(t["leg"], t["leg"])
            out.append(dict(id=f"{i}-{t['n']}", t=when, logged=d["logged"] if d and t["cause"] == "decision" else None, asset=asset, market=leg, where=WHERE.get(t["leg"], t["leg"]), side=t["side"], units=float(t["units"]), price=float(t["price"]), price_kind=t["price_kind"], value=r2(float(t["value"])),
                            cost=r4(float(t["cost"])), realised=r2(float(t["realised"])) if t["realised"] else None, before_pct=a, after_pct=b, kind="upkeep" if upkeep else "decision", cause=t["cause"], why=text.strip(),
                            missed=missed(d, t["leg"] == "contract") if d and t["cause"] == "decision" else None, decision=record(d) if d and not upkeep else None))
    return series, daily, P, out[::-1]



def shell(i, status, first_day=str(START)):
    x = TEXT[i]
    return dict(id=i, role="benchmark" if i == "best_mint" else "candidate", **{k: x[k] for k in ("name", "short", "test")}, status=status, first_day=first_day, last_day=None, about=x["about"], rules=x["rules"], other_instruments=x["other_instruments"], at_10000=x["at_10000"],
                value=MONEY, profit=0., return_pct=0., day_profit=0., realised=0., unrealised=0., costs=0., funding=0., interest=0., crash_income=0., max_drawdown_pct=0., drawdown_pct=0., ahead_of_best_mint=None, ahead_of_bills=None, by_asset=dict(bitcoin=0., gold=0., other=0.),
                series=[], daily=[], holdings=[dict(asset="cash", name="Cash, waiting for the start", units=None, price=None, value=MONEY, share_pct=100., exposure=0.)] if first_day == str(START) else [], exposure_pct=dict(bitcoin=0., gold=0.), live=None, trades=[], checks=[],
                past=dict(x["past"], period="January 2020 to June 2025", note=PAST_NOTE), days_with_remark=0, days=0)


def fill(a, series, daily, P, realised, unreal, sums, trades, holdings, exposure, live, remarks):
    v = MONEY + sum(P)
    a |= dict(last_day=series[-1][0], value=r2(v), profit=r2(v - MONEY), return_pct=r4(100 * (v / MONEY - 1)), day_profit=r2(v - (series[-2][1] if len(series) > 1 else MONEY)), realised=r2(realised), unrealised=r2(unreal), costs=r2(sums["costs"]), funding=r2(sums["funding"]), interest=r2(sums["interest"]),
              crash_income=r2(sums.get("crash", 0.)), max_drawdown_pct=min(s[5] for s in series), drawdown_pct=series[-1][5], by_asset={k: r2(x) for k, x in zip(("bitcoin", "gold", "other"), P)}, series=series, daily=daily, trades=trades,
              holdings=[h | dict(value=r2(h["value"]), share_pct=round(100 * h["value"] / v, 2), exposure=r2(h["exposure"])) for h in holdings if abs(h["value"]) >= .005 or abs(h["exposure"]) >= .005], exposure_pct={k: round(100 * x / v, 2) for k, x in exposure.items()}, live=live, days=len(series), days_with_remark=remarks)
    return a


def hold(asset, name, value, units=None, price=None, exposure=None):
    return dict(asset=asset, name=name, units=units, price=price, value=value, exposure=value if exposure is None else exposure)


def fill_best(a, z, gold_price):
    if not z["series"]:
        return a
    u, h, v = z["units"], z["held"], z["value"]
    H = [hold("bitcoin", "Bitcoin", h["bitcoin"], u["bitcoin"], z["mark"]["bitcoin"]), hold("gold", "Gold", h["gold"], u["gold"], z["mark"]["gold"]), hold("cash", "Waiting money, earning funding or Treasury bill interest", v - sum(h.values()), exposure=0.)]
    live = dict(btc_units=u["bitcoin"], btc_mark=z["mark"]["bitcoin"], gold_value=r2(h["gold"]), gold_mark=gold_price(str(z["last"])), at=C.stamp(datetime(z["last"].year, z["last"].month, z["last"].day, tzinfo=UTC) + ONE))
    return fill(a, z["series"], z["daily"], z["parts"], v - MONEY - z["unreal"], z["unreal"], z["cum"], z["trades"], H, h, live, len(z["bad"]))


def fill_ledger(a, rows, trades, find, gold_price, splits=()):
    if not rows:
        return a
    series, daily, P, T = ledger_account(a["id"], rows, trades, find, splits)
    r = rows[-1]
    z, core = json.loads(r["places"]), a["id"] == "refined_core"
    v, bp, gp = float(r["equity"]), float(r["btc_mark"]), float(r["gold_mark"])
    btc = float(r["btc_units"]) * bp
    if core:
        H = [hold("bitcoin", "Bitcoin fund (IBIT)", z["coins_in_funds"]), hold("reserve", "Fund against Bitcoin (BITI)", z["short_fund"], exposure=-z["short_fund"]), hold("gold", "Gold fund (GLDM)", z["gold"], float(r["gold_units"]), gp),
             hold("cash", "Cash and Treasury bills", z["cash"], exposure=0.), hold("crash", "Waiting for crash orders", z["crash_dollars"], exposure=0.)]
    else:
        H = [hold("bitcoin", "Bitcoin coins at two exchanges", z["coins_at_exchanges"], z["coins_at_exchanges"] / bp, bp), hold("bitcoin", "Bitcoin funds", z["coins_in_funds"], z["coins_in_funds"] / bp, bp),
             hold("bitcoin", "Bitcoin contract " + ("against the price" if z["contract"] < 0 else "with the price"), 0., z["contract"] / bp, bp, exposure=z["contract"]), hold("cash", "Dollars at the exchanges", z["dollars_at_exchanges"], exposure=0.),
             hold("gold", "Gold fund", z["gold"], float(r["gold_units"]), gp), hold("cash", "Cash earning the Treasury bill rate", z["cash"], exposure=0.), hold("crash", "Waiting for crash orders", z.get("crash_dollars", 0.), exposure=0.)]
    d = date.fromisoformat(r["day"])
    at = datetime(d.year, d.month, d.day, 16, tzinfo=X.NY).astimezone(UTC) if core else datetime(d.year, d.month, d.day, tzinfo=UTC) + ONE
    live = dict(btc_units=float(r["btc_units"]), btc_mark=bp, gold_value=r2(z["gold"]), gold_mark=gold_price(r["day"]), at=C.stamp(at))
    sums = dict(costs=float(r["cost"]) + float(r["fees"]), funding=float(r["funding"]), interest=float(r["interest"]), crash=float(r["crash"]))
    fill(a, series, daily, P, float(r["realised"]), float(r["unrealised"]), sums, T, H, dict(bitcoin=btc, gold=z["gold"]), live, sum(C.counted(x["note"]) for x in rows))
    top, limit, under, a["alarms"] = MONEY, C.ALARM.get(BOOK.get(a["id"]), 25.), False, []
    for x in rows:
        v = float(x["equity"])
        top = max(top, v)
        fall = 100 * (1 - v / top)
        if fall >= limit and not under:
            a["alarms"].append((x["day"], f"The account stood {fall:.1f}% under its best close. The alarm limit is {limit:.0f}%"))
        under = fall >= limit
        if x["closed_by_exchange"] not in ("", "0"):
            a["alarms"].append((x["day"], "An exchange would have closed the Bitcoin contract by force"))
        if float(x["free_cash"]) < 0:
            a["alarms"].append((x["day"], "The account had no free cash left"))
    return a


def finder(D):
    """The decision behind a trade of a trend account: the book's own at that time, else the newest that counts there."""
    def f(t):
        if t["asset"] == "gold":
            s = t["t"][:10]
            return next((d for d in reversed(D) if d["asset"] == "gold" and d["session"] < s and d["t"] < t["t"] and d["t"][:10] <= s and d["reason"] != "no new session"), None)
        if t["asset"] != "bitcoin":
            return None
        return next((d for d in reversed(D) if d["asset"] == "bitcoin" and d["t"] <= t["t"] and (not t["book"] or d["book"] == t["book"])), None)
    return f


def same_rule(got, inputs):
    """Best MINT's decisions: FWD-V1's, and after its last day FWD-LONG200's copy of the same rule."""
    moved = min((d for d, r in inputs.items() if r["source"] != "FWD-V1"), default=None)
    v1 = got["FWD-V1"]["D"]
    return v1 if not moved else [d for d in v1 if d["t"][:10] < moved] + [d for d in got["FWD-LONG200"]["best"]["D"] if d["t"][:10] >= moved]


# ------------------------------------------------------------------ everything together
def build(W, now, old=None):
    """W: functions that read each log. A log that can't be read keeps the account's old figures."""
    was = {a["id"]: a for a in (old or {}).get("accounts", [])}
    faults, sources, acc, got = [], [], {}, {}
    now_s, running = C.stamp(now), now.date() >= START

    def read(name, branch, path, starts):
        try:
            got[name] = W[name]()
            sources.append(dict(test=name, branch=branch, path=path, last_day=None, ok=True, note=None if running or not starts else f"Starts on {starts}"))
        except (Exception, SystemExit) as e:                                  # said on the page, the others go on
            sources.append(dict(test=name, branch=branch, path=path, last_day=None, ok=False, note="Its record can't be read right now"))
            faults.append(dict(t=now_s, account=None, text=f"The record of {name} could not be read, so its last good figures stay on show. Technical note: {str(e)[:160]}"))

    read("FWD-V1", F.V1["branch"], F.V1["dir"], "")
    read("FWD-LONG200", F.L2["branch"], F.L2["dir"], "")
    read("FWD-REFINED", C.REF["branch"], C.REF["dir"], "1 January 2027")
    read("FWD-COMPARE", "claude/project-thread-vwnqja", "research/compare/forward", "1 January 2027")
    gp = W["gold price"]

    def account(i, make):
        try:
            acc[i] = make()
        except (Exception, SystemExit) as e:
            acc[i] = was.get(i) or shell(i, "waiting")
            if not isinstance(e, KeyError) or str(e).strip("'") not in ("FWD-V1", "FWD-LONG200", "FWD-REFINED", "FWD-COMPARE"):
                faults.append(dict(t=now_s, account=i, text=f"{TEXT[i]['name']} could not be brought up to date, so its last good figures stay on show. Technical note: {type(e).__name__}: {str(e)[:160]}"))

    def best():
        v1 = got["FWD-V1"]
        ref = got.get("FWD-REFINED", {}).get("inputs", {})
        tests = {"FWD-V1": v1, "FWD-LONG200": got.get("FWD-LONG200", {}).get("best")}
        a = shell("best_mint", "running", str(START))
        first = date.fromisoformat(v1["first"][:10])
        b = best_account(tests, lambda d: "FWD-V1", first, START)
        a["before"] = dict(first_day=str(first), last_day=str(b["last"]) if b["last"] else None, value=r2(b["value"]), series=b["series"], daily=b["daily"], trades=b["trades"])
        D = same_rule(got, ref)
        fill_best(a, best_account(tests, lambda d: ref[d]["source"] if d in ref else "FWD-V1", START), gp)
        a["checks"] = checks_of("best_mint", D, lambda d: BEST_BOOKS[d["book"]], v1["first"])
        for r in v1["days"].values():
            if r["void"]:
                faults.append(dict(t=f"{r['day']}T00:00:00Z", account="best_mint", text="The day counts as faulty in the test's own record: " + (r["note"] or "no note")))
        return a

    def refined():
        z = got["FWD-REFINED"]
        D = same_rule(got, z["inputs"])
        a = shell("refined_mint", "running" if running and z["rows"] else "waiting")
        if z["rows"]:
            days = [r | dict(crash=0.) for _, r in sorted(z["inputs"].items())]
            R, T = [], []
            for x, y in C.trend_walk("refined MINT", days, C.Trend(MONEY, 1., 0., repaired=False)):
                R.append(x)
                T += [dict(t, n=len(T) + k, units=f"{t['units']:.10f}", price=repr(t["price"]), value=repr(t["value"]), cost=repr(t["cost"]), realised=repr(t["realised"]) if "realised" in t else "") for k, t in enumerate(y, 1)]
            own = [r for r in z["rows"] if r["book"] == "refined"]
            if len(own) != len(R) or any(abs(float(p["equity"]) - float(q["equity"])) > 1e-4 for p, q in zip(own, R)):
                raise C.Halt("STOP: the ledger does not repeat FWD-REFINED's own rows")
            fill_ledger(a, R, T, finder(D), gp)
        a["checks"] = checks_of("refined_mint", D, lambda d: BEST_BOOKS[d["book"]], S0)
        return a

    def ours(i):
        def make():
            z = got["FWD-COMPARE"]
            rows = [r for r in z["trend_daily"] + z["core_daily"] if r["account"] == BOOK[i]]
            trades = [t for t in z["trend_trades"] + z["core_trades"] if t["account"] == BOOK[i]]
            a = shell(i, "needs_approval" if not z["frozen"] else "running" if running and rows else "waiting")
            L2 = got["FWD-LONG200"]["D"]
            mine = decisions([r for r in z["decisions"] if r["account"] == BOOK[i]])
            D = dict(refined_growth=L2, full_trend=mine, refined_core=[d for d in L2 if d["asset"] == "gold"] + mine)[i]
            D = sorted(D, key=lambda d: d["t"])
            share = dict(refined_growth=lambda d: .9 * BEST_BOOKS[d["book"]], full_trend=lambda d: BEST_BOOKS[d["book"]], refined_core=lambda d: .3)[i]
            fill_ledger(a, rows, trades, finder(D), gp, z.get("splits", ()) if i == "refined_core" else ())
            a["checks"] = checks_of(i, D, share, S0) if z["frozen"] else []
            return a
        return make

    account("best_mint", best)
    account("refined_mint", refined)
    for i in ("refined_growth", "refined_core", "full_trend"):
        account(i, ours(i))

    # yardsticks, from the inputs FWD-REFINED saved
    Y = {k: [] for k in ("bills", "bitcoin", "gold", "half")}
    ref = [r for _, r in sorted(got.get("FWD-REFINED", {}).get("inputs", {}).items())]
    if ref:
        b, p0, g0, g = MONEY, ref[0]["price"][0], ref[0]["gold_before"][1], ref[0]["gold_before"][1]
        for r in ref:
            b *= 1 + r["bill"]
            g = r["gold"][-1][1] if r["gold"] else g
            x, y = MONEY * (1 - BUY_COST["btc"]) * r["price"][24] / p0, MONEY * (1 - BUY_COST["gold"]) * g / g0
            for k, v in zip(Y, (b, x, y, (x + y) / 2)):
                Y[k].append([r["day"], r2(v)])
        yard = [dict(id=k, name=n, series=Y[k]) for k, n in zip(Y, ("Treasury bills", "Hold Bitcoin", "Hold gold", "Hold half Bitcoin, half gold"))]
    else:
        yard = (old or {}).get("yardsticks") or [dict(id=k, name=n, series=[]) for k, n in zip(Y, ("Treasury bills", "Hold Bitcoin", "Hold gold", "Hold half Bitcoin, half gold"))]
    value = {s[0]: s[1] for s in acc["best_mint"]["series"]}
    bills = dict(map(tuple, yard[0]["series"]))
    for a in acc.values():
        d = a["last_day"]
        a["ahead_of_best_mint"] = r2(a["value"] - value[d]) if a["role"] == "candidate" and d in value else None
        a["ahead_of_bills"] = r2(a["value"] - bills[d]) if d in bills else None
        for d, text in a.pop("alarms", []):
            faults.append(dict(t=f"{d}T00:00:00Z", account=a["id"], text="ALARM: " + text))
        for x in a["daily"]:
            if x[5] and C.counted(x[5]) and a["id"] != "best_mint":
                faults.append(dict(t=f"{x[0]}T00:00:00Z", account=a["id"], text=x[5]))
    last = {"FWD-V1": max(got["FWD-V1"]["days"], default=None) if "FWD-V1" in got else None, "FWD-REFINED": ref[-1]["day"] if ref else None, "FWD-LONG200": max(got["FWD-LONG200"]["days"], default=None) if "FWD-LONG200" in got else None,
            "FWD-COMPARE": min((acc[i]["last_day"] or "" for i in BOOK), default="") or None}
    for s in sources:
        s["last_day"] = last[s["test"]]
        if s["test"] == "FWD-V1" and s["last_day"] and s["last_day"] >= F.V1_END:
            s["note"] = "Finished as planned; Best MINT goes on in FWD-LONG200's copy of the same rule"
            continue
        old_ = s["last_day"] and (now.date() - date.fromisoformat(s["last_day"])).days > 3 or running and (now.date() - START).days > 3 and not s["last_day"]
        if s["ok"] and old_:
            s |= dict(ok=False, note="Its newest day is over three days old")
            faults.append(dict(t=now_s, account=None, text=f"{s['test']} has written no new day since {s['last_day'] or 'the start'}."))
    said = got.get("FWD-COMPARE", {}).get("last_run", "")
    if "STOP" in said:
        faults.append(dict(t=now_s, account=None, text="The comparison's program stopped itself, so its three accounts stand still until this is looked at. Technical note: " + said[said.index("STOP"):][:200].strip()))
        next(s for s in sources if s["test"] == "FWD-COMPARE").update(ok=False, note="Its program stopped itself")
    if "FWD-COMPARE" in got and not got["FWD-COMPARE"]["frozen"]:
        next(s for s in sources if s["test"] == "FWD-COMPARE")["note"] = "Written and checked, waiting for approval to start"
    faults.sort(key=lambda f: f["t"], reverse=True)
    return dict(schema="mint-feed/1", generated=now_s, example=False, phase="running" if running and any(a["series"] for a in acc.values()) else "before_start", start=S0, start_money=MONEY, accounts=[acc[i] for i in ORDER], yardsticks=yard, faults=faults[:200], sources=sources)


# ------------------------------------------------------------------ the early period and the one-market accounts (early/)
PERIODS = [dict(id="early", name="Early run", start="2026-12-26T18:00:00Z", end="2027-01-01T00:00:00Z", note="All five portfolios started early, beside the official test. Its results are never joined to the official ones."),
           dict(id="official", name="Official run", start=S0, end=None, note="The registered comparison. Bitcoin alone and gold alone start again at $10,000 with it.")]


def add_runs(feed, runs, said="", now=None):
    """runs: {period: content of early/runs_<period>.json}."""
    feed["periods"] = PERIODS
    for a in feed["accounts"]:
        a["runs"] = {p["id"]: ((runs.get(p["id"]) or {}).get("accounts", {}).get(a["id"]) or dict(combined=None, bitcoin=None, gold=None)) for p in PERIODS}
    if "STOP" in said:
        feed["faults"].insert(0, dict(t=feed["generated"], account=None, text="The early run or the one-market accounts stopped themselves, so their last good figures stay on show. Technical note: " + said[said.index("STOP"):][:200].strip()))
    return feed


def saved_runs():
    get = lambda f: open(f).read() if os.path.exists(f) else ""  # noqa: E731
    return {p["id"]: json.loads(get(f"{HERE}/early/runs_{p['id']}.json") or "{}") for p in PERIODS}, get(f"{HERE}/feed/last_early.txt")


def lasting(feed):
    """Without the time of the build and the estimates, which change every time."""
    f = json.loads(json.dumps(feed)) | dict(generated="")
    for a in f["accounts"]:
        for r in a.get("runs", {}).values():
            for b in r.values():
                if b:
                    b["latest"] = None
    return f


# ------------------------------------------------------------------ the real logs
def paper(T, names):
    out = {}
    for key, model, column in names:
        z = F.paper_test(T | dict(model=model, column=column))
        ref = "refs/refined/" + T["branch"].split("-")[-1]
        show = lambda f, ref=ref: json.loads(F.git("show", f"{ref}:{T['dir']}/{f}"))  # noqa: E731
        out[key] = dict(D=decisions(z["decisions"]), days=z["days"], gold=z["gold"], bars=show("data/btc_6h.json"), column=column, first=show("log/config.json")["first_slot"])
    return out


def ref_rows():
    show = C.branch(C.REF)
    return dict(inputs=C.refined_days(), rows=list(csv.DictReader(io.StringIO(show("log/daily.csv", False)))))


def own():
    z = {n: C.read_csv(n, c) for n, c in (("decisions", C.DEC), ("trend_daily", C.DAILY), ("core_daily", C.DAILY), ("trend_trades", C.TRADES), ("core_trades", C.TRADES))}
    f = f"{HERE}/feed/last_run.txt"
    z["splits"] = [(d["day"], y, v[2]) for d in C.read_days("core_inputs") for y, v in d["px"].items() if v[2] != 1]
    return z | dict(frozen=os.path.exists(f"{C.LOG}/frozen.json"), last_run=open(f).read() if os.path.exists(f) else "")


def main_gold():
    """Gold in MINT's own price file on main at the end of a day's session, so that a page can compare it with the newest price of the same file."""
    try:
        F.git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", "+refs/heads/main:refs/compare/main")
        R = [(r["time"][:19] + "Z", r["Gold"]) for r in json.loads(F.git("show", "refs/compare/main:data/prices.json")) if r.get("Gold")]
    except (F.Late, ValueError, KeyError):
        R = []

    def f(day):
        d = date.fromisoformat(day)
        while not X.nyse(d):
            d -= ONE
        c = C.stamp(datetime(d.year, d.month, d.day, 17, tzinfo=X.NY).astimezone(UTC))
        near = [p for t, p in R if t <= c]
        return near[-1] if near and R[0][0] < c else None
    return f


def real():
    def long200():
        z = paper(F.L2, (("rule", "200-day rule", "candidate"), ("best", "Best MINT", "champion")))
        return z["rule"] | dict(best=z["best"])
    return {"FWD-V1": lambda: paper(F.V1, (("x", F.V1["model"], F.V1["column"]),))["x"], "FWD-LONG200": long200, "FWD-REFINED": ref_rows, "FWD-COMPARE": own, "gold price": main_gold()}


def write(feed, name):
    f = f"{HERE}/feed/{name}.json"
    os.makedirs(os.path.dirname(f), exist_ok=True)
    if name == "feed" and os.path.exists(f):                                  # nothing new: the file and its estimates are renewed once an hour only
        old = json.load(open(f))
        if lasting(old) == lasting(feed) and C.when(feed["generated"]) - C.when(old["generated"]) < timedelta(hours=1):
            print("feed.json: nothing new")
            return
    with open(f + ".new", "w") as x:
        json.dump(feed, x, separators=(",", ":"), allow_nan=False, ensure_ascii=False)
    os.replace(f + ".new", f)
    print(f"{name}.json: {feed['phase']}, " + ", ".join(f"{a['id']} {a['status']} {a['last_day'] or '-'} {a['value']:.2f}" for a in feed["accounts"]) + "".join(f"\nFAULT: {x['text']}" for x in feed["faults"][:10]))


if __name__ == "__main__":
    if sys.argv[1:] == ["example"]:
        import example
        write(example.feed(), "example")
    elif len(sys.argv) == 1:
        f = f"{HERE}/feed/feed.json"
        write(add_runs(build(real(), datetime.now(UTC), json.load(open(f)) if os.path.exists(f) else None), *saved_runs()), "feed")
    else:
        raise SystemExit(__doc__)
