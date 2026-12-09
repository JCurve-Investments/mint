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
    add("Workflow: run duration well inside the 4-minute step limit", bool(durs) and max(durs) < 180,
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

    # 10 dashboard accuracy
    data = read_json(p["docs"] / "data.json")
    if not data:
        add("Dashboard matches state and ledger", False, "no dashboard data file")
    else:
        m = data["evaluation"]["metrics"]
        diffs = [pid for pid in m if pid in pfs and abs(m[pid]["equity"] - round(pfs[pid]["equity"], 2)) > 0.011]
        tdiff = [pid for pid in m if pid in pfs and m[pid]["closed_trades"] != len(tby[pid])]
        stale_dash = (parse_time(state["last_run"]) - parse_time(data["last_run"])).total_seconds() / 60
        add("Dashboard matches state and ledger", not diffs and not tdiff and stale_dash <= 35,
            f"equity mismatches {diffs}; trade-count mismatches {tdiff}; dashboard {stale_dash:.0f} min behind state")
    return res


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
    passed = sum(r["result"] == "PASS" for r in res)
    lines = [f"# Paper trading reliability report ({mode})", "", f"{passed} of {len(res)} checks passed.", "",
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
        print(f"{r['result']:4}  {r['check']}  —  {r['evidence']}")
    return 0 if all(r["result"] == "PASS" for r in res) else 1


if __name__ == "__main__":
    sys.exit(main())
