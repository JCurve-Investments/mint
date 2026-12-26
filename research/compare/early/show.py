#!/usr/bin/env python3
"""Turns the records of early.py into runs_<period>.json, which feed.py puts into the pages' data file. It decides nothing and changes no record.
  show.py early | official"""
import json, os, sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import early as E  # noqa: E402

C, F, X, UTC, ONE = E.C, E.F, E.X, timezone.utc, timedelta(days=1)
MONEY, VIEWS, LEDGERS, MINT, BEST = E.MONEY, E.VIEWS, E.LEDGERS, E.MINT, E.BEST
D_ = None                                         # feed.py, read after the period is set


def best_view(tests, source_of, per, view):
    """feed.py's own list of days and trades for Best MINT, with the shares of the view."""
    share = {"combined": (.125, .5), "bitcoin": (.25, 0.), "gold": (0., 1.)}[view]
    books = {b: share[b == "gold"] for b in D_.BEST_BOOKS}
    since = C.stamp(per.t0)

    def day(D, row, column, booked, closes, bars, first):
        z = E.best_parts(D, row, float(row["cash"]), booked, closes, bars, since)
        kb, kg = 4 * share[0], share[1]
        if since <= f"{row['day']}T00:00:00Z" and abs(.5 * (z["move"] - z["btc_cost"] + z["carry"] + z["gold"] - z["gold_cost"] + z["interest"]) - float(row[column])) > 2e-5:
            raise C.Halt(f"STOP: Best MINT's day {row['day']} can't be split into its parts")
        return kb * (z["move"] - z["btc_cost"] + z["carry"]), kg * (z["gold"] - z["gold_cost"]), kg * z["interest"], kb * z["btc_cost"] + kg * z["gold_cost"], kb * z["carry"], kg * z["interest"]

    keep = D_.best_day, D_.BEST_BOOKS
    D_.best_day, D_.BEST_BOOKS = day, books
    try:
        z = D_.best_account(tests, source_of, per.t0.date(), per.t1.date() if per.t1 else None)
    finally:
        D_.best_day, D_.BEST_BOOKS = keep
    z["trades"] = [t for t in z["trades"] if t["t"] >= since and (view == "combined" or t["asset"] == view)]
    return z


# ------------------------------------------------------------------ the running day, only for an estimate on the pages; never saved as a row
PRICES = {}


def today_prices(now):
    """Today's prices up to the last full hour, later hours standing still. Asked for once a run, also when the source fails."""
    if "said" in PRICES:
        raise C.Late(PRICES["said"])
    if not PRICES:
        try:
            PRICES.update(fetch(now))
        except (C.Late, KeyError, IndexError, TypeError, ValueError) as e:
            PRICES["said"] = f"no price for the estimate: {type(e).__name__} {e}"
            raise C.Late(PRICES["said"]) from e
    return PRICES


def fetch(now):
    d, h = now.date(), now.hour
    a = F.stamp(d)
    f = lambda t: datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
    c = {x[0] + 3600: x for x in F.web(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600&start={f(a - 7200)}&end={f(a + 3600 * h)}")}
    m = {x["time"] // 1000 + 3600: x for x in F.web(f"https://futures.kraken.com/api/charts/v1/mark/PF_XBTUSD/1h?from={a - 3600}&to={a + 3600 * h}").get("candles", [])}
    p, q, hi, lo = [], [], [], []
    for k in range(h + 1):
        if a + 3600 * k not in c or a + 3600 * k not in m:
            raise C.Late("a price of today is not there yet")
        p.append(float(c[a + 3600 * k][4]))
        q.append(float(m[a + 3600 * k]["close"]))
        if k:
            hi.append(max(float(m[a + 3600 * k]["high"]), q[-2], q[-1]))
            lo.append(min(float(m[a + 3600 * k]["low"]), q[-2], q[-1]))
    rate = [float(x["relativeFundingRate"]) for x in F.web("https://futures.kraken.com/derivatives/api/v3/historical-funding-rates?symbol=PF_XBTUSD")["rates"] if x["timestamp"][:10] == str(d)]
    n = 24 - h
    p, q = p + [p[-1]] * n, q + [q[-1]] * n
    return dict(price=p, contract=q, high=hi + [q[-1]] * n, low=lo + [q[-1]] * n, funding=sum(rate) / len(rate) * 8760 if rate else 0.)


def running_day(now, decisions, last):
    d = now.date()
    L = [F.size_at(dict(decisions=decisions), f"{d}T{s:02d}:00:00Z") for s in (0, 6, 12, 18)]
    return today_prices(now) | dict(day=str(d), bill=last["bill"], best_mint=0., size=[x[0] for x in L], vol=[x[1] for x in L], gap=[x[2] for x in L], gold=[], crash=0., notes=[])


# ------------------------------------------------------------------ one account for the pages
IDS = {MINT: "refined_mint", C.GROWTH: "refined_growth", C.CORE: "refined_core", C.FULL: "full_trend", BEST: "best_mint"}
PART = {MINT: "50%", C.GROWTH: "45%", C.FULL: "50%", C.CORE: "30%", BEST: "50%"}
NOTE = {
    "bitcoin": {BEST: "All $10,000 follow Best MINT's Bitcoin rule. Money the rule keeps out of Bitcoin earns funding, as in the combined account.",
                MINT: "All $10,000 follow Best MINT's Bitcoin decisions in the cheaper, safer form: coins with a contract against them, so waiting money earns funding.",
                C.GROWTH: "All $10,000 follow GROWTH's Bitcoin rule, at half size below the 200-day average. Crash orders are left out.",
                C.FULL: "All $10,000 follow full trend's Bitcoin rule with the corrected brake. Crash orders are left out.",
                C.CORE: "All $10,000 follow CORE's Bitcoin rule through the IBIT fund. The funding reserve, the extra Treasury bills and the crash orders are left out."},
    "gold": {BEST: "All $10,000 follow Best MINT's gold rule. Money the rule keeps out of gold earns Treasury bill interest.",
             MINT: "All $10,000 follow the same gold decisions as Best MINT, in a cheaper gold fund. Waiting money earns Treasury bill interest.",
             C.GROWTH: "All $10,000 follow GROWTH's gold rule, which is the same as refined MINT's. Crash orders are left out.",
             C.FULL: "All $10,000 follow full trend's gold rule with the corrected brake. Crash orders are left out.",
             C.CORE: "All $10,000 follow CORE's gold rule through the GLDM fund, bought at the New York close. The reserve, the extra Treasury bills and the crash orders are left out."}}
OWN = " This is a separate paper account with its own orders, not a share of the combined one. In the combined account this part is {}."


def book(per, name, view, a, latest):
    s = a["series"]
    tag = lambda t: t | dict(id=f"{per.name}-{view}-{t['id']}")  # noqa: E731
    past = PAST.get(view, {}).get(IDS[name])
    return dict(status="ended" if per.t1 and s and s[-1][0] >= str(per.t1.date() - ONE) else "running", start=C.stamp(per.t0), end=C.stamp(per.t1) if per.t1 else None, start_money=MONEY, first_day=str(per.t0.date()), last_day=a["last_day"],
                **{k: a[k] for k in ("value", "profit", "return_pct", "realised", "unrealised", "costs", "funding", "interest", "crash_income", "max_drawdown_pct", "drawdown_pct", "holdings", "exposure_pct", "live", "days_with_remark")},
                series=s if view == "combined" else [[r[0], r[1], r[5]] for r in s], trades=[tag(t) for t in a["trades"]], checks=[tag(t) for t in a["checks"]], latest=latest,
                note="The same rules, shares and reserves as the official account, started early." if view == "combined" else NOTE[view][name] + OWN.format(PART[name]), past=past)


PAST = json.load(open(f"{HERE}/past.json")) if os.path.exists(f"{HERE}/past.json") else {}


def pages(per, now, ref, trend, core, log, rows_of):
    got = D_.real()
    v1, l2, gp = got["FWD-V1"](), got["FWD-LONG200"](), got["gold price"]
    tests = {"FWD-V1": v1, "FWD-LONG200": l2["best"]}
    inside = lambda D: [d for d in D if not per.t1 or d["t"] < C.stamp(per.t1)]  # noqa: E731
    same = [d for d in D_.same_rule(dict([("FWD-V1", v1), ("FWD-LONG200", l2)]), ref)] if ref else v1["D"]
    raw = dict(zip((MINT, C.GROWTH), (F.paper_test(F.V1)["decisions"], F.paper_test(C.L200)["decisions"])))
    own = {n: D_.decisions([r for r in log if r["account"] == n]) for n in (C.FULL, C.CORE)}
    raw[C.FULL] = C.own_book(log)["decisions"]
    D = {MINT: same, C.GROWTH: l2["D"], C.FULL: own[C.FULL], C.CORE: sorted([d for d in l2["D"] if d["asset"] == "gold"] + own[C.CORE], key=lambda d: d["t"])}
    since, live = C.stamp(per.t0), now >= per.t0 and (not per.t1 or now < per.t1)
    share = {"combined": {C.GROWTH: lambda b: .9 * D_.BEST_BOOKS[b], C.CORE: lambda b: .3}, "bitcoin": {C.CORE: lambda b: 1.}, "gold": {}}
    quote, out, gone = None, {}, []
    if live:
        try:
            quote = float(F.web("https://api.exchange.coinbase.com/products/BTC-USD/ticker")["price"])
        except (C.Late, KeyError, TypeError, ValueError) as e:
            gone.append(f"no price for the estimate: {e}")

    def estimate(name, view, a, saved):
        """The value at the last full hour (trend accounts) or at the newest price (the others)."""
        if not live or quote is None:
            return None
        try:
            if name in (BEST, C.CORE):
                x = a["live"]
                return dict(t=C.stamp(now), value=round(a["value"] + (x["btc_units"] * (quote - x["btc_mark"]) if x else 0.), 2), estimate=True)
            if saved and saved[-1]["day"] != str(now.date() - ONE) or not saved and now.date() != per.t0.date():
                return None                                                   # yesterday is not finished yet
            h = now.hour
            day = running_day(now, raw[name], saved[-1] if saved else dict(bill=BILL()))
            if not saved:
                g = max(k for k in l2["gold"] if k < day["day"])
                day["gold_before"] = [g, l2["gold"][g], F.gold_at(dict(decisions=raw[name]), g)]
            r = list(E.trend_rows(per, name, view, [*saved, day], 24 * len(saved) + h))[-1][0]
            return dict(t=f"{now.date()}T{h:02d}:00:00Z", value=round(float(r["equity"]), 2), estimate=True)
        except (C.Late, KeyError, IndexError, TypeError, ValueError) as e:
            gone.append(f"{name}, {view}: no estimate, {type(e).__name__} {e}")
            return None

    for name in (*LEDGERS, BEST):
        out[IDS[name]] = {}
        for view in VIEWS:
            if view not in per.views:
                out[IDS[name]][view] = None
                continue
            a = D_.shell(IDS[name], "running", str(per.t0.date()))
            f = share[view].get(name, lambda b: D_.BEST_BOOKS[b] if view == "combined" else 1. if b == "gold" else .25)
            if name == BEST:
                z = best_view(tests, lambda d: ref[d]["source"] if d in ref else "FWD-V1", per, view)
                D_.fill_best(a, z, gp)
                saved = None
            else:
                R, T = rows_of(name, view)
                D_.fill_ledger(a, R, T, D_.finder(inside(D[name])), gp)
                saved = E.mint_days(per, ref) if name == MINT else C.as_days(trend, name) if name != C.CORE else None
            a["checks"] = D_.checks_of(IDS[name], [d for d in inside(same if name == BEST else D[name]) if view == "combined" or d["asset"] == view], lambda d, f=f: f(d["book"]), since)
            out[IDS[name]][view] = book(per, name, view, a, estimate(name, view, a, saved))
    return out, gone


def BILL():
    b = F.yahoo("%5EIRX")
    return max(b[max(b)] / 100 - .0025, 0.) / 365


def saved_rows(per):
    """rows and trades of an account as text, from the files."""
    def f(name, view):
        keep, C.LOG = C.LOG, per.log
        try:
            if view == "combined" and name != MINT:
                p = "core" if name == C.CORE else "trend"
                return [r for r in C.read_csv(f"{p}_daily", C.DAILY) if r["account"] == name], [t for t in C.read_csv(f"{p}_trades", C.TRADES) if t["account"] == name]
            n = E.files(name if view == "combined" else f"{name} | {view}")
            return C.read_csv(f"{n}_daily", C.DAILY), C.read_csv(f"{n}_trades", C.TRADES)
        finally:
            C.LOG = keep
    return f


def build(per):
    now = C.utcnow()
    f = f"{HERE}/runs_{per.name}.json"
    old = json.load(open(f)) if os.path.exists(f) else None
    if old and per.t1 and all(b["status"] == "ended" for a in old["accounts"].values() for b in a.values() if b):
        print(f"{per.name}: ended, nothing to do")
        return
    if now < per.t0:
        out = {i: {v: book(per, n, v, D_.shell(i, "waiting", str(per.t0.date())), None) | dict(status="waiting") if v in per.views else None for v in VIEWS} for n, i in IDS.items()}
        gone = []
    else:
        ref = {r["day"]: r for r in F.read_inputs()} if per.early else C.refined_days()
        trend, core, log = E.saved_inputs(per)
        out, gone = pages(per, now, ref, trend, core, log, saved_rows(per))
    new = dict(id=per.name, start=C.stamp(per.t0), end=C.stamp(per.t1) if per.t1 else None, built=C.stamp(now), accounts=out)
    with open(f + ".new", "w") as x:
        json.dump(new, x, separators=(",", ":"), allow_nan=False, ensure_ascii=False)
    os.replace(f + ".new", f)
    print(f"runs_{per.name}.json written" + "".join(f"\nno estimate: {x}" for x in gone))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("early", "official"):
        raise SystemExit(__doc__)
    P = E.Period(sys.argv[1])
    P.set_up()
    import feed as D_
    try:
        build(P)
    except (C.Late, X.Late) as e:
        print(f"waits: {e}")
    except Exception as e:
        raise SystemExit(f"STOP: the figures for the pages could not be built, {type(e).__name__}: {e}") from e
