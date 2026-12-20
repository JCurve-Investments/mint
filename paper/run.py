"""
Entry point:  python -m paper.run            one paper-trading cycle (used by GitHub Actions after MINT)
              python -m paper.run --probe    check that every public market-data endpoint works; trades nothing

Exit code 0 = fine; 1 = the cycle failed (MINT itself is unaffected: the workflow step has continue-on-error).
"""

import json
import sys
import traceback

from . import btc_forward, challengers, dashboard, equity_log, forecast_quality, gates, signals as sigmod, store, unified, unified_review
from .engine import Engine
from .util import DOCS_DIR, REPO, ROOT, STATE_DIR, ConfigError, iso, require_mode, parse_time, read_json, utcnow, write_json_atomic

DASHBOARD_EVERY_MIN = 30
from .venue import KrakenFutures


def load_config():
    with open(ROOT / "config.json", encoding="utf-8") as f:
        cfg = json.load(f)
    if cfg.get("paper_only") is not True:
        raise SystemExit("config.json must say paper_only: true")
    require_mode(cfg)                                  # raises ConfigError: no default mode, ever
    return cfg


def paths(mode):
    """Validation runs keep their own state, ledger and page data, so the official experiment starts clean
    (original balances) while every validation record is kept."""
    if mode == "validation":
        base, docs = ROOT / "validation", DOCS_DIR / "validation"
    elif mode == "official":
        base, docs = ROOT, DOCS_DIR
    else:
        raise SystemExit(f"unknown mode {mode!r} (use 'validation' or 'official')")
    st = base / "state"
    return {"state": st / "state.json", "prev": st / "state.prev.json", "lock": st / "lock.json",
            "ledger": base / "ledger", "runlog": st / "runs.jsonl", "meta": st / "dashboard_meta.json",
            "docs": docs, "state_dir": st}


def make_engine(cfg, venue=None):
    p = paths(cfg["mode"])
    return Engine(cfg, venue or KrakenFutures(), state_path=p["state"], prev_path=p["prev"], lock_path=p["lock"],
                  ledger=store.Ledger(p["ledger"]), runlog_path=p["runlog"]), p


def probe(cfg):
    """Fetch every endpoint once and report what came back (no state is changed)."""
    from datetime import timedelta
    v, now, out = KrakenFutures(), utcnow(), {"time": iso(utcnow()), "checks": {}}

    def check(name, fn):
        try:
            r = fn()
            out["checks"][name] = {"ok": True, "sample": r if not isinstance(r, (list, dict)) or len(str(r)) < 600
                                   else str(r)[:600]}
        except Exception as e:                                   # report, never raise
            out["checks"][name] = {"ok": False, "error": f"{type(e).__name__}: {e}"}

    check("instruments", lambda: {s: v.instruments().get(s) for s in cfg["instruments"].values()})
    out["fees"] = {"source": "published tier from config (Kraken fee-schedule API deprecated 2026-06-22)",
                   **cfg["fees"]}
    for asset, sym in cfg["instruments"].items():
        check(f"{asset}.ticker", lambda s=sym: v.ticker(s))
        check(f"{asset}.ticker_raw_keys", lambda s=sym: sorted(next(t for t in v.get(
            "https://futures.kraken.com/derivatives/api/v3/tickers")["tickers"] if str(t.get("symbol", "")).upper() == s)))
        check(f"{asset}.order_book_top", lambda s=sym: {k: x[:3] for k, x in v.order_book(s).items() if k != "server_time"})
        check(f"{asset}.funding", lambda s=sym: (lambda r: {"interval_h": r[1], "last": [iso(r[0][-1][0]), r[0][-1][1]],
                                                            "count": len(r[0])})(v.funding_history(s)))
        check(f"{asset}.funding_consistency", lambda s=sym: (lambda r, tk: {
            "timestamps_on_period_boundaries": all(t.minute == 0 and t.second == 0 for t, _ in r[0][-48:]),
            "latest_historical_rel": r[0][-1][1], "ticker_rel_now": tk.get("funding_rel_current"),
            "same_sign_or_small": (tk.get("funding_rel_current") is None) or
            (r[0][-1][1] * tk["funding_rel_current"] >= 0) or abs(tk["funding_rel_current"]) < 5e-5})(
            v.funding_history(s), v.ticker(s)))
        check(f"{asset}.candles_1m", lambda s=sym: len(v.candles(s, "1m", now - timedelta(hours=2), now)))
        check(f"{asset}.candles_1h", lambda s=sym: len(v.candles(s, "1h", now - timedelta(days=8), now)))
    out["all_ok"] = all(c["ok"] for c in out["checks"].values())
    write_json_atomic(STATE_DIR / "probe.json", out)
    print(json.dumps(out, indent=1, default=str)[:6000])
    return out


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    try:
        cfg = load_config()
    except ConfigError as e:                           # stop paper trading, leave a visible record, touch nothing else
        msg = str(e)
        print("PAPER TRADING CONFIGURATION ERROR:", msg, file=sys.stderr)
        try:
            write_json_atomic(ROOT / "config_error.json", {"time": iso(utcnow()), "error": msg})
        except Exception:
            pass
        return 1
    stale = ROOT / "config_error.json"
    if stale.exists():
        stale.unlink()                                 # config is valid again: clear the old error record
    if cfg.get("enabled") is False and "--probe" not in argv:
        print("paper trading is disabled in paper/config.json (enabled: false)")
        return 0
    if "--probe" in argv:
        return 0 if probe(cfg)["all_ok"] else 1
    try:
        eng, p = make_engine(cfg)
        res = eng.run()
        if "skipped" in res:
            print("paper trading:", res["skipped"])
            return 0
        state = res["state"]
        try:
            equity_log.append(state, p["docs"])        # one chart point per run; a chart must never stop a cycle
        except Exception:
            pass
        try:
            challengers.run(p["ledger"], p["docs"], KrakenFutures())     # read-only side experiment; must never stop a cycle
        except Exception:
            pass
        try:
            forecast_quality.run(REPO / "data" / "seen_events.json", p["docs"], p["ledger"].parent / "challengers")
        except Exception:
            pass                                                          # read-only report; must never stop a cycle
        try:
            gates.run(REPO / "data" / "seen_events.json", p["docs"], p["ledger"].parent / "gates", p["ledger"], KrakenFutures(),
                      REPO / "backup_calendar.json")                      # read-only gate study; must never stop a cycle
        except Exception:
            pass
        try:
            unified.run(cfg, KrakenFutures(), p["ledger"], p["docs"], REPO)   # portfolios UB and UG (U archived); never touch the trial
        except Exception as e:
            print("unified strategy:", type(e).__name__, str(e)[:200])
        try:
            unified_review.run(p["ledger"], p["docs"], REPO)                  # read-only review of UB and UG, hourly; must never stop a cycle
        except Exception as e:
            print("unified review:", type(e).__name__, str(e)[:200])
        try:
            btc_forward.run(cfg, KrakenFutures(), p["ledger"], p["docs"])         # BTC forward portfolios BC/BM/BV; never touch the trial
        except Exception as e:
            print("btc forward:", type(e).__name__, str(e)[:200])
        meta = p["meta"]
        last = (read_json(meta) or {}).get("written")
        due = not last or (utcnow() - parse_time(last)).total_seconds() >= DASHBOARD_EVERY_MIN * 60
        if res["ledger_records"] or due:        # rewrite the page data only when something happened, or every 30 min
            try:
                from . import validate
                rel = {"time": iso(utcnow()), "checks": validate.check(cfg, p)}
            except Exception as e:                     # the reliability panel must never stop the run
                rel = {"time": iso(utcnow()), "error": f"{type(e).__name__}: {e}", "checks": []}
            dashboard.write(state, store.read_ledger(p["ledger"]), sigmod.load_events(), cfg, folder=p["docs"],
                            reliability=rel)
            write_json_atomic(meta, {"written": iso(utcnow())})
        h = res["health"]
        clock = state["start"] if state.get("started_ok") else "NOT YET (waiting for good data on both assets)"
        print(f"paper trading [{cfg['mode']}] clock started {clock}; run {h['run_id']}: assets {h['assets']}; ledger +{res['ledger_records']}; "
              f"errors {len(h['errors'])}, warnings {len(h['warnings'])}")
        for e in h["errors"] + h["warnings"]:
            print("  -", e)
        return 0
    except store.LockBusy as e:
        print("paper trading skipped:", e)
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
