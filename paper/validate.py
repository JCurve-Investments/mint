"""
Reliability checks for a paper-trading run (validation or official). Read-only.

    python -m paper.validate                 checks the mode in config.json
    python -m paper.validate --mode validation

Writes <state dir>/validation_report.json and .md and prints a PASS / FAIL line per check.
"""

import json
import statistics
import sys
from collections import Counter, defaultdict
from datetime import timedelta

from . import store
from .util import parse_time, read_json, write_json_atomic

TOL = 1e-6


def _lines(path):
    good, bad = [], 0
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                good.append(json.loads(line))
            except json.JSONDecodeError:
                bad += 1
    return good, bad


def check(cfg, p):
    res = []

    def add(name, ok, evidence):
        res.append({"check": name, "result": "PASS" if ok else "FAIL", "evidence": evidence})

    # 1 state integrity
    try:
        state, incident = store.load_state(p["state"], p["prev"])
        add("State file valid (checksum, schema)", state is not None and not incident,
            incident or f"seq {state['seq']}, last run {state['last_run']}" if state else "no state")
    except store.StateCorrupt as e:
        add("State file valid (checksum, schema)", False, str(e))
        return res
    if not state:
        return res
    pfs = state["portfolios"]

    # 2 ledger integrity
    ids, bad, recs = Counter(), 0, []
    for f in sorted(p["ledger"].glob("*.jsonl")):
        g, b = _lines(f)
        bad += b
        recs += g
        ids.update(r.get("id") for r in g)
    dups = [i for i, n in ids.items() if n > 1]
    add("Ledger: no duplicate ids, no corrupt lines", not dups and bad == 0,
        f"{len(recs)} records, {len(dups)} duplicate ids, {bad} unreadable lines")
    by_type = defaultdict(list)
    for r in recs:
        by_type[r.get("type")].append(r)

    # 3 workflow reliability (run log)
    runs, rbad = _lines(p["runlog"])
    times = sorted(parse_time(r["time"]) for r in runs)
    gaps = [(b - a).total_seconds() / 60 for a, b in zip(times, times[1:])]
    big = [g for g in gaps if g > 10]
    err_runs = sum(1 for r in runs if r.get("errors"))
    span_h = (times[-1] - times[0]).total_seconds() / 3600 if len(times) > 1 else 0
    add("Workflow: runs every ~5 min, few gaps", len(runs) > 0 and (len(big) <= max(2, 0.02 * len(runs))),
        f"{len(runs)} runs over {span_h:.1f} h; gaps >10 min: {len(big)} (max {max(gaps) if gaps else 0:.1f} min); "
        f"median gap {statistics.median(gaps) if gaps else 0:.1f} min")
    add("Workflow: runs without data errors", len(runs) > 0 and err_runs <= 0.05 * len(runs),
        f"{err_runs} of {len(runs)} runs had errors")
    durs = [r["seconds"] for r in runs if "seconds" in r]
    add("Workflow: run duration well inside the 2-minute step limit", bool(durs) and max(durs) < 90,
        f"median {statistics.median(durs) if durs else 0:.1f} s, max {max(durs) if durs else 0:.1f} s")

    # 4 data freshness
    lag_bad, lags = 0, []
    for r in runs:
        for a, f in (r.get("freshness") or {}).items():
            lag = f.get("last_closed_candle_lag_min")
            if lag is not None:
                lags.append(lag)
                lag_bad += lag > cfg["limits"]["max_candle_lag_minutes"]
    add("Data freshness: 1-minute candles current at decision time", bool(lags) and lag_bad == 0,
        f"{len(lags)} checks; max lag {max(lags) if lags else 0:.2f} min; {lag_bad} over the limit")

    # 5 execution timing (post-delay book, never decision prices)
    delay = cfg["execution"]["delay_seconds"]
    ex = [e for r in runs for e in (r.get("execution") or {}).values()]
    late = [e for e in ex if e["delay_seconds_after_decision"] < delay - 0.01]
    add("Execution uses a book fetched after the simulated delay", not late,
        f"{len(ex)} execution books; {len(late)} fetched earlier than the {delay:.0f} s delay; "
        f"delays {min((e['delay_seconds_after_decision'] for e in ex), default=0):.1f}–"
        f"{max((e['delay_seconds_after_decision'] for e in ex), default=0):.1f} s")
    opens = [d for d in by_type["decision"] if d.get("action") == "open"]
    wrong = [d for d in opens if parse_time(d["exec_time"]) < parse_time(d["time"]) + timedelta(seconds=delay - 0.01)]
    add("Every fill is timestamped after decision + delay", not wrong, f"{len(opens)} fills, {len(wrong)} too early")
    pend = [d for d in by_type["decision"] if d.get("action") == "pending"]
    add("No decision left unresolved (pending)", not pend, f"{len(pend)} pending decisions")

    # 6 portfolio accounting
    trades = by_type["trade"]
    tby = defaultdict(list)
    for t in trades:
        tby[t["portfolio"]].append(t)
    worst, viol = 0.0, []
    for pid, pf in pfs.items():
        expect = pf["start_capital"] + sum(t["net_pnl"] for t in tby[pid]) \
            - sum(x["entry_fee"] for x in pf["positions"].values()) + sum(x["funding"] for x in pf["positions"].values())
        diff = abs(pf["cash"] - expect)
        worst = max(worst, diff)
        if diff > 1e-5:
            viol.append(pid)
        if pf["closed_trades"] != len(tby[pid]):
            viol.append(pid + " (trade count)")
    add("Accounting: cash = start + closed net P&L - open fees + settled funding (every portfolio)", not viol,
        f"{len(pfs)} portfolios; largest difference ${worst:.8f}; violations {viol[:5]}")

    # 7 funding
    led_f = sum(f["amount"] for f in by_type["funding"])
    main = {pid for pid, pf in pfs.items() if not pf.get("control")}
    exp_f = sum(t["funding"] for t in trades if t["portfolio"] in main) + \
        sum(x["funding"] for pid in main for x in pfs[pid]["positions"].values())
    fr_bad = [f for f in by_type["funding"] if not (0 < f["fraction"] <= 1 + TOL)]
    after_exit = []
    exits = {t.get("decision_id"): parse_time(t["exit_time"]) for t in trades}
    pos_dec = {o["id"].replace("open-", ""): o for o in by_type["open"]}
    for f in by_type["funding"]:
        for t in trades:
            if t["portfolio"] == f["portfolio"] and parse_time(t["entry_time"]) <= parse_time(f["from"]) and \
                    f.get("position_id") and t["id"] and parse_time(f["to"]) > parse_time(t["exit_time"]) + timedelta(seconds=1) \
                    and _pos_id(t) == f["position_id"]:
                after_exit.append(f["id"])
    sign_bad = [f for f in by_type["funding"] if f["rate"] and (f["amount"] * f["rate"]) != 0 and
                _side_of(f, pfs, trades) * f["amount"] * f["rate"] > 0]
    add("Funding: ledger settlements match positions and trades", abs(led_f - exp_f) < 1e-5,
        f"ledger ${led_f:.6f} vs positions/trades ${exp_f:.6f}; {len(by_type['funding'])} settlements")
    add("Funding: pro-rata fractions valid, none after exit, correct direction",
        not fr_bad and not after_exit and not sign_bad,
        f"{len(fr_bad)} bad fractions, {len(after_exit)} after exit, {len(sign_bad)} wrong direction")
    _ = (exits, pos_dec)

    # 8 decision completeness
    trading = [pid for pid, pf in pfs.items() if pf["kind"] != "buy_hold"]
    sig_ok = [s for s in by_type["signal"] if s.get("eligible") and s.get("snapshot_id")]
    dec_by_ev = Counter(d["event_id"] for d in by_type["decision"] if d.get("stage") == "signal")
    missing = [s["event_id"] for s in sig_ok if dec_by_ev[s["event_id"]] != len(trading)]
    add("Every eligible signal has one decision per trading portfolio", not missing,
        f"{len(sig_ok)} eligible signals x {len(trading)} portfolios; {len(missing)} incomplete")
    no_reason = [d for d in by_type["decision"] if not d.get("reason")]
    add("Every decision (including no-trade) has a recorded reason", not no_reason,
        f"{len(by_type['decision'])} decisions, {len(no_reason)} without a reason")

    # 9 limits
    over = [d for d in opens if d.get("kind") != "buy_hold" and
            d["notional"] > d["equity_at_open"] * cfg["risk"]["max_position_fraction"] * (1 + 1e-6)]
    maxpos = max((len(pf["positions"]) for pf in pfs.values()), default=0)
    now = parse_time(state["last_run"])
    stale = [(pid, a) for pid, pf in pfs.items() for a, x in pf["positions"].items()
             if x["strategy"] != "buy_hold" and now - parse_time(x["expiry"]) > timedelta(minutes=15)]
    side_bad = [(pid, a) for pid, pf in pfs.items() for a, x in pf["positions"].items() if x["strategy"] != "buy_hold"
                and not ((x["side"] > 0 and x["stop"] < x["entry_price"] < x["target"]) or
                         (x["side"] < 0 and x["target"] < x["entry_price"] < x["stop"]))]
    add("Risk limits: position size, open positions, time exits on schedule, stop/target sides",
        not over and maxpos <= cfg["risk"]["max_open_positions"] and not stale and not side_bad,
        f"{len(over)} over-size fills; max open positions {maxpos}; {len(stale)} overdue time exits; "
        f"{len(side_bad)} stop/target on the wrong side")

    # 10 dashboard accuracy. The page data is rewritten AFTER this check in the same cycle, so data.json is compared
    # with the state AS OF ITS OWN TIME: equity against equity.json (logged from state every run) at data.json's
    # run time, closed-trade counts against trades that had closed by then; plus how far the page lags the state.
    data = read_json(p["docs"] / "data.json")
    if not data:
        add("Dashboard matches state and ledger", False, "no dashboard data file")
    else:
        m = data["evaluation"]["metrics"]; t_dash = parse_time(data["last_run"])
        eq = read_json(p["docs"] / "equity.json") or {}
        cols = eq.get("columns") or []
        row = next((r for r in reversed(eq.get("points") or []) if parse_time(r[0]) == t_dash), None)
        diffs, compared = [], 0
        if row:
            logged = dict(zip(cols[1:], row[1:]))
            for pid, v in logged.items():
                if pid in m and v is not None:
                    compared += 1
                    if abs(m[pid]["equity"] - v) > 0.011: diffs.append(pid)
        tdiff = [pid for pid in m if pid in pfs and
                 m[pid]["closed_trades"] != sum(parse_time(t["exit_time"]) <= t_dash for t in tby[pid])]
        stale_dash = (parse_time(state["last_run"]) - t_dash).total_seconds() / 60
        ok = row is not None and not diffs and not tdiff and stale_dash <= 35
        add("Dashboard matches state and ledger", ok,
            (f"equity checked for {compared} portfolios at the page's own run time, mismatches {diffs}"
             if row else "no equity log row at the page's run time")
            + f"; closed-trade counts as of that time: {len(m) - len(tdiff)} match, mismatches {tdiff}"
            + f"; page {stale_dash:.0f} min behind state (limit 35)")

    # 11 long and short P&L arithmetic
    math_bad = [t["id"] for t in trades if abs(t["gross_pnl"] - t["side"] * (t["exit_price"] - t["entry_price"]) * t["qty"]) > 1e-6
                or abs(t["net_pnl"] - (t["gross_pnl"] - t["fees"] + t["funding"])) > 1e-6]
    longs, shorts = sum(t["side"] > 0 for t in trades), sum(t["side"] < 0 for t in trades)
    add("Long and short trades: P&L arithmetic (gross = side x price move x qty; net = gross - fees + funding)",
        not math_bad, f"{longs} long and {shorts} short closed trades; {len(math_bad)} arithmetic errors")

    # 12 cross-source price check (Kraken mids vs MINT's own CoinGecko hourly history)
    dev = _cross_source(runs, p)
    if dev is None:
        add("Market data accuracy: Kraken vs MINT's independent price source", True,
            "UNVERIFIED: MINT price history not available to compare")
        res[-1]["result"] = "UNVERIFIED"
    else:
        worst_dev = max(dev.values(), key=lambda x: x["max_abs_pct"])
        add("Market data accuracy: Kraken vs MINT's independent price source (within 1.5%)",
            all(v["max_abs_pct"] <= 1.5 for v in dev.values()),
            "; ".join(f"{a}: {v['n']} comparisons, median {v['median_pct']:+.3f}%, max |{v['max_abs_pct']:.3f}|%"
                      for a, v in dev.items()) + " (gold perp tracks PAX Gold; small basis expected)")
        _ = worst_dev

    # 13 MINT unaffected (MINT's own run log: validation window vs the same length before it)
    mh = _mint_health(runs, p)
    if not mh:
        add("MINT unaffected: run frequency, success rate and duration vs the window before paper trading", True,
            "UNVERIFIED: MINT's run log not available or the run is shorter than 1 hour")
        res[-1]["result"] = "UNVERIFIED"
    else:
        add("MINT unaffected: run frequency, success rate and duration vs the window before paper trading",
            mh["ok"], mh["evidence"])

    # 14 scenario coverage: never PASS a scenario that did not happen
    res.extend(_scenarios(by_type, pfs, runs))
    return res


def _cross_source(runs, p):
    repo = p["state_dir"].parents[2] if p["state_dir"].parent.name == "validation" else p["state_dir"].parents[1]
    files = {"Bitcoin": repo / "data" / "price_history_bitcoin.json", "Gold": repo / "data" / "price_history_gold.json"}
    hist = {}
    for a, f in files.items():
        d = read_json(f)
        if d and d.get("points"):
            hist[a] = sorted((x[0], x[1]) for x in d["points"] if x[1])
    if not hist:
        return None
    out = {}
    for a, pts in hist.items():
        devs = []
        for r in runs:
            m = (r.get("market") or {}).get(a)
            if not m:
                continue
            t = parse_time(r["time"]).timestamp() * 1000
            near = min(pts, key=lambda x: abs(x[0] - t))
            if abs(near[0] - t) <= 5 * 60 * 1000:      # hourly reference: compare only runs within 5 min of a point
                devs.append((m["mid"] / near[1] - 1) * 100)
        if devs:
            out[a] = {"n": len(devs), "median_pct": statistics.median(devs), "max_abs_pct": max(abs(x) for x in devs)}
    return out or None


def _mint_health(runs, p):
    repo = p["state_dir"].parents[2] if p["state_dir"].parent.name == "validation" else p["state_dir"].parents[1]
    log = read_json(repo / "data" / "run_log.json")
    if not log or not runs:
        return None
    start = min(parse_time(r["time"]) for r in runs)
    end = max(parse_time(r["time"]) for r in runs)
    span = end - start
    if span < timedelta(hours=1):
        return None
    before = [r for r in log if start - span <= parse_time(r["start"]) < start]
    during = [r for r in log if start <= parse_time(r["start"]) <= end]
    if not before or not during:
        return {"ok": True, "evidence": "UNVERIFIED: not enough MINT runs before/after to compare"}

    def stats(xs):
        return len(xs), sum(1 for x in xs if x.get("ok")) / len(xs), statistics.median(x.get("seconds", 0) for x in xs)
    nb, okb, db = stats(before)
    nd, okd, dd = stats(during)
    ok = nd >= 0.9 * nb and okd >= okb - 0.05 and dd <= db * 1.5 + 5
    return {"ok": ok, "evidence": f"before: {nb} runs, {okb:.1%} ok, median {db:.0f} s; during: {nd} runs, "
                                  f"{okd:.1%} ok, median {dd:.0f} s (paper trading runs after MINT's save step)"}


def _scenarios(by_type, pfs, runs):
    """Scenarios the validation must see. One that never happened is UNVERIFIED, never PASS."""
    trades, opens = by_type["trade"], [d for d in by_type["decision"] if d.get("action") == "open"]
    dec = by_type["decision"]
    main_ids = {pid for pid, pf in pfs.items() if not pf.get("control")}
    reasons = Counter(t["exit_reason"].split(" ")[0] for t in trades)
    fund = by_type["funding"]
    items = [
        ("Long position opened and closed", sum(t["side"] > 0 for t in trades)),
        ("Short position opened and closed", sum(t["side"] < 0 for t in trades)),
        ("Exit by stop-loss", reasons.get("stop", 0)),
        ("Exit by take-profit target", reasons.get("target", 0)),
        ("Exit by time (forecast window ended)", reasons.get("time", 0)),
        ("Stop filled through a price gap", sum("gapped" in t["exit_reason"] for t in trades)),
        ("Funding settled on a long", sum(1 for f in fund if _sign(f) > 0)),
        ("Funding settled on a short", sum(1 for f in fund if _sign(f) < 0)),
        ("Partial funding period settled on close", sum(1 for f in fund if f["fraction"] < 0.999)),
        ("Confirm strategy entered after a watch", sum(1 for d in opens if d.get("stage") == "watch-confirm")),
        ("Fade strategy entered", sum(1 for d in opens if d.get("strategy") == "fade")),
        ("Adaptive portfolio chose 'ride'", sum(1 for d in dec if d["portfolio"] == "D" and d.get("chosen") == "ride")),
        ("Adaptive portfolio chose 'confirm'", sum(1 for d in dec if d["portfolio"] == "D" and d.get("chosen") == "confirm")),
        ("Adaptive portfolio chose 'fade'", sum(1 for d in dec if d["portfolio"] == "D" and d.get("chosen") == "fade")),
        ("Adaptive portfolio chose 'no trade'", sum(1 for d in dec if d["portfolio"] == "D" and d.get("stage") == "signal"
                                                 and not d.get("chosen"))),
        ("Order rejected by a risk limit", sum(1 for d in dec if d.get("action") == "rejected")),
        ("Daily loss stop triggered", sum(1 for pf in pfs.values() if pf.get("halted_day"))),
        ("Signal rejected below the probability floor", sum(1 for s in by_type["signal"]
                                                             if "probability" in (s.get("reason") or ""))),
        ("API failure handled (run with a data error)", sum(1 for r in runs if r.get("errors"))),
        ("Missed GitHub run (gap over 10 minutes)", sum(1 for a, b in zip(runs, runs[1:])
                                                        if (parse_time(b["time"]) - parse_time(a["time"])) > timedelta(minutes=10))),
        ("State restored from backup", sum(1 for r in by_type["run"] if any("restored" in w for w in r["health"]["warnings"]))),
    ]
    for pid in sorted(main_ids):
        items.append((f"Portfolio {pid} made at least one decision",
                      sum(1 for d in dec if d["portfolio"] == pid) + (1 if pid == "G" and pfs["G"]["positions"] else 0)))
    out = []
    for name, n in items:
        out.append({"check": "Scenario: " + name, "result": "VERIFIED" if n else "UNVERIFIED",
                    "evidence": f"occurred {n} time(s)" if n else "did not occur during this run; not tested live"})
    return out


def _sign(f):
    # funding amount sign vs rate sign tells the side: long pays positive rate (amount < 0)
    if not f.get("rate"):
        return 0
    return 1 if (f["amount"] < 0) == (f["rate"] > 0) else -1


def _pos_id(t):
    from .util import sid
    return sid("pos", t["portfolio"], t["decision_id"])


def _side_of(f, pfs, trades):
    for pf in pfs.values():
        for x in pf["positions"].values():
            if x["id"] == f.get("position_id"):
                return x["side"]
    for t in trades:
        if _pos_id(t) == f.get("position_id"):
            return t["side"]
    return 0


def report(res, mode):
    checks = [r for r in res if not r["check"].startswith("Scenario:")]
    scen = [r for r in res if r["check"].startswith("Scenario:")]
    passed = sum(r["result"] == "PASS" for r in checks)
    unv = sum(r["result"] == "UNVERIFIED" for r in res)
    lines = [f"# Paper trading reliability report ({mode})", "",
             f"{passed} of {len(checks)} reliability checks passed; {len(scen) - sum(r['result'] == 'UNVERIFIED' for r in scen)} "
             f"of {len(scen)} scenarios verified; {unv} item(s) UNVERIFIED (did not occur, so not tested).", "",
             "| Check | Result | Evidence |", "|---|---|---|"]
    lines += [f"| {r['check']} | {r['result']} | {r['evidence']} |" for r in res]
    return "\n".join(lines)


def main(argv=None):
    from .run import load_config, paths
    argv = argv if argv is not None else sys.argv[1:]
    cfg = load_config()
    mode = argv[argv.index("--mode") + 1] if "--mode" in argv else cfg["mode"]
    p = paths(mode)
    res = check(cfg, p)
    write_json_atomic(p["state_dir"] / "validation_report.json", {"mode": mode, "checks": res})
    (p["state_dir"] / "validation_report.md").write_text(report(res, mode), encoding="utf-8")
    for r in res:
        print(f"{r['result']:10}  {r['check']}  —  {r['evidence']}")
    return 0 if not any(r["result"] == "FAIL" for r in res) else 1


if __name__ == "__main__":
    sys.exit(main())
