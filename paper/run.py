"""
Entry point:  python -m paper.run            one paper-trading cycle (used by GitHub Actions after MINT)
              python -m paper.run --probe    check that every public market-data endpoint works; trades nothing

Exit code 0 = fine; 1 = the cycle failed (MINT itself is unaffected: the workflow step has continue-on-error).
"""

import json
import sys
import traceback

from . import dashboard, signals as sigmod, store
from .engine import Engine
from .util import ROOT, STATE_DIR, iso, parse_time, read_json, utcnow, write_json_atomic

DASHBOARD_EVERY_MIN = 30
from .venue import KrakenFutures


def load_config():
    with open(ROOT / "config.json", encoding="utf-8") as f:
        cfg = json.load(f)
    if cfg.get("paper_only") is not True:
        raise SystemExit("config.json must say paper_only: true")
    return cfg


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
    check("fee_schedules", v.fee_schedules)
    for asset, sym in cfg["instruments"].items():
        check(f"{asset}.ticker", lambda s=sym: v.ticker(s))
        check(f"{asset}.order_book_top", lambda s=sym: {k: x[:3] for k, x in v.order_book(s).items() if k != "server_time"})
        check(f"{asset}.funding", lambda s=sym: (lambda r: {"interval_h": r[1], "last": [iso(r[0][-1][0]), r[0][-1][1]],
                                                            "count": len(r[0])})(v.funding_history(s)))
        check(f"{asset}.candles_1m", lambda s=sym: len(v.candles(s, "1m", now - timedelta(hours=2), now)))
        check(f"{asset}.candles_1h", lambda s=sym: len(v.candles(s, "1h", now - timedelta(days=8), now)))
    out["all_ok"] = all(c["ok"] for c in out["checks"].values())
    write_json_atomic(STATE_DIR / "probe.json", out)
    print(json.dumps(out, indent=1, default=str)[:6000])
    return out


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    cfg = load_config()
    if "--probe" in argv:
        return 0 if probe(cfg)["all_ok"] else 1
    try:
        res = Engine(cfg, KrakenFutures()).run()
        if "skipped" in res:
            print("paper trading:", res["skipped"])
            return 0
        state = res["state"]
        meta = STATE_DIR / "dashboard_meta.json"
        last = (read_json(meta) or {}).get("written")
        due = not last or (utcnow() - parse_time(last)).total_seconds() >= DASHBOARD_EVERY_MIN * 60
        if res["ledger_records"] or due:        # rewrite the page data only when something happened, or every 30 min
            dashboard.write(state, store.read_ledger(), sigmod.load_events(), cfg)
            write_json_atomic(meta, {"written": iso(utcnow())})
        h = res["health"]
        print(f"paper trading run {h['run_id']}: assets {h['assets']}; ledger +{res['ledger_records']}; "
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
