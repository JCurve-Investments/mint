"""Unified adaptive strategy (portfolio U): one weighted decision model over every variable, with its own $10,000
virtual account, trading independently on live Kraken Futures data. PAPER ONLY: no account, no keys, no orders.

It runs after the main engine each cycle and is fully separate from the frozen trial: it never writes the engine
state, the trial's ledger, the config or any portfolio A-G/E/F. Its own files:
  <ledger folder>/../unified/state.json      its account, open positions and the forecasts it has seen
  <ledger folder>/../unified/ledger.jsonl    every decision (including wait and avoid) and every closed trade
  <ledger folder>/../unified/learning.json   proposed weight changes and their validation on unseen data
  <page folder>/unified.json                 the page data

HOW IT DECIDES (per MINT forecast, alert or context, while the forecast is at most 30 minutes old)
  1. Facts at decision time, from live data: news age, share of the forecast move already done, forecast size vs a
     normal swing, MINT's probability, number of sources, trend in the trade's favour, alert vs context, relevant news,
     asset, side.
  2. Expected net % = intercept + sum(weight x standardised fact), weights from paper/unified_learn.py.
     Every decision stores the contribution of each fact, so its 'why' is visible.
  3. Expected net % above the margin -> BUY or SHORT in MINT's direction. Otherwise WAIT (re-checked every cycle while
     the forecast is fresh, as the price moves), then AVOID. A new forecast in the opposite direction that clears the
     margin EXITS an open position first. Stops, targets and the time exit close the rest.
  4. Exits: target = MINT's forecast move; stop = the larger of that and one normal swing over the window; time exit
     at the end of the forecast window. The same geometry the model is trained on.
  5. Size and safety: the trial's own risk settings (1% of equity at risk per trade, at most 50% of equity per
     position, at most 2 positions, no leverage, 3% daily loss stop).
  Execution uses the trial's broker unchanged: decision on the live book, a NEW book after the delay, book walking,
  slippage allowance, taker fees, real funding, stops checked on 1-minute candles (stop first).
"""

import json
import time
from datetime import timedelta
from pathlib import Path

from . import broker, gates, signals as sigmod, unified_learn as L
from .marketdata import build_snapshot, features as mkt_features
from .util import DataError, iso, parse_time, sid, utcnow, write_json_atomic

PID = "U"
START_CAPITAL = 10_000.0
MAX_AGE_MIN = 30
STATES = ("alerted", "context")
MAX_POINTS = 12_000


def _new_state(now):
    return {"portfolio": PID, "inception": iso(now), "cash": START_CAPITAL, "positions": {}, "seen": {},
            "closed_trades": 0, "wins": 0, "realized": 0.0, "fees": 0.0, "funding": 0.0, "slippage": 0.0,
            "day": None, "day_start_equity": START_CAPITAL, "halted_day": None, "peak": START_CAPITAL, "max_dd": 0.0,
            "reference": {}, "last_run": None}


def equity(st, mids):
    eq = st["cash"]
    for a, p in st["positions"].items():
        eq += p["side"] * (mids.get(a, p["entry_mid"]) - p["entry_price"]) * p["qty"] + p.get("funding_open", 0.0)
    return eq


class Unified:
    """pid/asset/name/docs_name: the same architecture runs the archived combined portfolio U (asset None) and the
    per-asset portfolios UB (Bitcoin) and UG (Gold), each with its own account, model, learning and files."""

    def __init__(self, cfg, venue, folder, docs, journal_path, model_path, events_path=None, sleep=time.sleep, clock=utcnow,
                 pid=PID, asset=None, name="Unified (weighted model)", docs_name="unified.json"):
        self.cfg, self.venue, self.sleep, self.clock, self.events_path = cfg, venue, sleep, clock, events_path
        self.pid, self.asset, self.name, self.docs_name = pid, asset, name, docs_name
        self.folder, self.docs = Path(folder), Path(docs)
        self.journal_path, self.model_path = Path(journal_path), Path(model_path)
        self.records, self.snaps, self.live, self.meta, self.warn = [], {}, {}, {}, []

    # ------------------------------------------------------------------ inputs
    def _load(self, now):
        try:
            st = json.load(open(self.folder / "state.json", encoding="utf-8"))
        except (OSError, ValueError):
            st = _new_state(now)
            st["portfolio"] = self.pid
        return st

    def _reference(self, st, now):
        cache = st.get("reference") or {}
        if not cache.get("time") or (now - parse_time(cache["time"])).total_seconds() > 86400:
            inst, per = self.venue.instruments(), {}
            for asset, sym in self.cfg["instruments"].items():
                if self.asset and asset != self.asset:
                    continue
                i = inst.get(sym)
                if not i or not i["tradeable"]:
                    raise DataError(f"{sym} is not listed or not tradeable")
                per[asset] = {"symbol": sym, "qty_step": i["qty_step"], "tick": i["tick"]}
            cache = st["reference"] = {"time": iso(now), "assets": per}
        fees = self.cfg["fees"]
        for asset, base in cache["assets"].items():
            self.meta[asset] = {**base, "taker": fees["taker"], "maker": fees["maker"], "fee_name": fees["tier"]}

    def _snapshot(self, asset, now, since):
        if asset in self.snaps:
            return True
        m = self.meta[asset]
        if "funding" not in m:
            m["funding"], m["funding_interval_h"] = self.venue.funding_history(m["symbol"])
        snap, lv = build_snapshot(self.venue, asset, m["symbol"], now, m, since)
        lv["funding"], lv["interval"] = m["funding"], m["funding_interval_h"]
        self.snaps[asset], self.live[asset] = snap, lv
        return True

    # ------------------------------------------------------------------ accounting (mirrors the trial's engine)
    def _settle(self, st, pos, upto, settle_all):
        lv, snap = self.live[pos["asset"]], self.snaps[pos["asset"]]
        pays, warns = broker.accrue_funding(pos, lv["funding"], lv["interval"], upto, lv["minute"], snap["mid"],
                                            snap.get("funding_rel_current"), settle_all)
        self.warn += warns
        for pay in pays:
            st["cash"] += pay["amount"]
            st["funding"] += pay["amount"]

    def _close(self, st, asset, price, when, reason, now):
        pos = st["positions"].pop(asset)
        t = broker.close_position(pos, price, when, reason, now)
        st["cash"] += t["gross_pnl"] - t["exit_fee"]
        st["fees"] += t["exit_fee"]
        st["slippage"] += t["exit_slip_cost"]
        st["realized"] += t["net_pnl"]
        st["closed_trades"] += 1
        st["wins"] += 1 if t["net_pnl"] > 0 else 0
        t.update(portfolio=self.pid, portfolio_kind="unified", control=False, model=pos.get("model"), expected_net_pct=pos.get("expected_net_pct"))
        self.records.append(t)

    def _size(self, st, side, stop_pct, asset, bid, ask, mids, now, book):
        r, meta = self.cfg["risk"], self.meta[asset]
        eq = equity(st, mids)
        if eq <= 0:
            return 0, "equity is zero"
        if st["halted_day"] == now.strftime("%Y-%m-%d"):
            return 0, f"daily loss stop hit ({r['daily_loss_stop']:.0%}); no new trades today"
        if asset in st["positions"]:
            return 0, "already holding this asset"
        if len(st["positions"]) >= r["max_open_positions"]:
            return 0, f"already {len(st['positions'])} open positions (limit {r['max_open_positions']})"
        price = ask if side > 0 else bid
        open_notional = sum(p["qty"] * mids.get(a, p["entry_mid"]) for a, p in st["positions"].items())
        fee_buffer = 1 - 2 * meta["taker"] - 0.002
        notional = min(eq * r["risk_per_trade"] / (stop_pct / 100), eq * r["max_position_fraction"],
                       (eq * r["max_gross_exposure"] - open_notional) * fee_buffer)
        if notional <= 0:
            return 0, "no exposure left within the limits"
        step = meta.get("qty_step")
        rnd = lambda q: max((int(q / step + 1e-9) * step) if step else q, 0.0)
        qty = rnd(notional / price)
        if qty > 0:
            est, _ = broker.market_fill(side, qty, book, self.cfg)
            if est and qty * est > notional:
                qty = rnd(notional / est * (1 - 1e-9))
        return (qty, None) if qty > 0 else (0, "size rounds down to zero at the exchange's quantity step")

    # ------------------------------------------------------------------ one cycle
    def run(self, now=None):
        now = now or self.clock()
        self.folder.mkdir(parents=True, exist_ok=True)
        st = self._load(now)
        inception = parse_time(st["inception"])
        model_file = json.load(open(self.model_path, encoding="utf-8"))
        try:
            journal = json.load(open(self.journal_path, encoding="utf-8"))
        except (OSError, ValueError):
            journal = {"items": {}}
        try:
            learn = json.load(open(self.folder / "learning.json", encoding="utf-8"))
        except (OSError, ValueError):
            learn = {}
        model, learn = L.step(journal, model_file, learn, inception, now, asset=self.asset)

        events = sigmod.load_events(self.events_path) if self.events_path else sigmod.load_events()
        cands = []
        for s in sigmod.signals(events, now):
            if self.asset and s["asset"] != self.asset:
                continue
            seen = st["seen"].get(s["event_id"])
            if s["state"] not in STATES or (seen and seen["status"] != "waiting") or s["age_min"] > MAX_AGE_MIN:
                if seen and seen["status"] == "waiting" and s["age_min"] > MAX_AGE_MIN:
                    seen["status"] = "avoided"
                    self._decision(st, s, "avoid", now, seen.get("last_eval") or {}, "expected value never cleared the margin while the forecast was fresh")
                continue
            cands.append(s)
        need = set(st["positions"]) | {s["asset"] for s in cands}
        mids = {}
        if need:
            self._reference(st, now)
            for asset in sorted(need):
                pos = st["positions"].get(asset)
                since = min([parse_time(pos["last_candle"])] if pos else [now - timedelta(hours=2)]
                            + [s["news_time"] for s in cands if s["asset"] == asset and s.get("news_time")])
                try:
                    self._snapshot(asset, now, since)
                except DataError as e:
                    self.warn.append(f"{asset}: market data unavailable: {e}")
            mids = {a: s["mid"] for a, s in self.snaps.items()}
        day = now.strftime("%Y-%m-%d")
        if st["day"] != day:
            st["day"], st["day_start_equity"] = day, equity(st, mids)

        # 1. open positions: resting stop/target, funding, time exit
        exits = []
        for asset in list(st["positions"]):
            if asset not in self.snaps:
                continue
            pos = st["positions"][asset]
            hit = broker.check_resting_exits(pos, self.live[asset]["minute"], now, self.cfg)
            if hit:
                price, when, reason, ref = hit
                pos["exit_ref"] = ref
                self._settle(st, pos, max(when, parse_time(pos["funding_settled_to"])), True)
                self._close(st, asset, price, when, reason, now)
                continue
            self._settle(st, pos, now, False)
            if now >= parse_time(pos["expiry"]):
                exits.append((asset, "time (forecast window ended)"))

        # 2. new forecasts: score, then trade / wait / avoid
        entries = []
        for s in sorted(cands, key=lambda s: s["made"]):
            a = s["asset"]
            if a not in self.snaps:
                continue
            snap, lv = self.snaps[a], self.live[a]
            f = mkt_features(s, snap, lv, self.cfg, 0.5 * equity(st, mids))
            side = 1 if s["direction"] == "up" else -1
            news_age = (now - s["news_time"]).total_seconds() / 60 if s.get("news_time") else 0.0
            facts = {"news_age_min": round(news_age, 1), "done_fraction": f["reaction_ratio"] or 0.0,
                     "forecast_vs_noise": f["magnitude_vs_vol"], "probability": s["probability"], "sources": s["sources"],
                     "trend_with_side": f["trend_score"], "alerted": s["state"] == "alerted",
                     "relevant": gates.relevance(s["title"], s["factor"])[0], "asset": a, "direction": s["direction"]}
            go, pred, contrib = L.decide(model, L.vector(facts))
            ev = {"facts": facts, "expected_net_pct": pred, "contributions": contrib, "model": model["version"],
                  "margin_pct": model.get("margin_pct", 0.0), "round_trip_cost_pct": f["round_trip_cost_pct"]}
            seen = st["seen"].setdefault(s["event_id"], {"first": iso(now), "status": "waiting"})
            seen["last_eval"] = ev
            held = st["positions"].get(a)
            queued = next((x for x in entries if x[0]["asset"] == a), None)
            if not go:
                if not seen.get("wait_logged"):
                    self._decision(st, s, "wait", now, ev, "expected value below the margin; re-checked while the forecast is fresh")
                    seen["wait_logged"] = True
                continue
            if queued:                                   # two forecasts for one asset in the same cycle: keep the better one
                if pred <= queued[2]["expected_net_pct"]:
                    seen["status"] = "skipped"
                    self._decision(st, s, "skip", now, ev, f"another {a} forecast this cycle has a higher expected value")
                    continue
                entries.remove(queued)
                queued[3]["status"] = "skipped"
                self._decision(st, queued[0], "skip", now, queued[2], f"another {a} forecast this cycle has a higher expected value")
            if held and held["side"] == side:
                seen["status"] = "skipped"
                self._decision(st, s, "hold", now, ev, "already holding this asset in the same direction")
                continue
            if held and not any(x[0] == a for x in exits):
                exits.append((a, "exit: new opposite forecast clears the margin"))
            stop_pct = max(f["magnitude_pct"], f["sigma_window_pct"] * self.cfg["exits"]["stop_vol_multiple"])
            intent = {"strategy": "unified", "side": side, "event_id": s["event_id"], "target_pct": f["magnitude_pct"],
                      "stop_pct": stop_pct, "expiry": s["made"] + timedelta(hours=s["window_hours"]),
                      "probability": s["probability"], "reason": f"{'buy' if side > 0 else 'short'}: expected {pred:+.2f}% after costs"}
            entries.append((s, intent, ev, seen))

        exits = [(a, why) for a, why in exits if not why.startswith("exit: new opposite")       # a flip needs its entry
                 or any(x[0]["asset"] == a and x[1]["side"] != st["positions"][a]["side"] for x in entries)]
        # 3. execution: a NEW book after the delay; exits first, then entries
        if exits or entries:
            self.sleep(float(self.cfg["execution"]["delay_seconds"]))
            books, t_exec = {}, {}
            for a in {x[0] for x in exits} | {e[0]["asset"] for e in entries}:
                try:
                    books[a] = self.venue.order_book(self.cfg["instruments"][a])
                    t_exec[a] = self.clock()
                except DataError as e:
                    self.warn.append(f"{a}: execution book unavailable: {e}")
            for a in books:
                b = books[a]
                mids[a] = (b["bids"][0][0] + b["asks"][0][0]) / 2
            for a, reason in exits:
                if a not in books or a not in st["positions"]:
                    continue
                pos = st["positions"][a]
                price, info = broker.market_fill(-pos["side"], pos["qty"], books[a], self.cfg)
                if price is None:
                    self.warn.append(f"{a}: exit postponed ({info})")
                    continue
                pos["exit_ref"], pos["exit_decision_mid"] = mids[a], self.snaps[a]["mid"]
                self._settle(st, pos, max(t_exec[a], parse_time(pos["funding_settled_to"])), True)
                self._close(st, a, price, t_exec[a], reason, now)
            for s, intent, ev, seen in entries:
                a = s["asset"]
                seen["status"] = "traded"
                if a not in books:
                    self._decision(st, s, "rejected", now, ev, "execution book unavailable")
                    continue
                b = books[a]
                qty, why = self._size(st, intent["side"], intent["stop_pct"], a, b["bids"][0][0], b["asks"][0][0], mids, now, b)
                if not qty:
                    self._decision(st, s, "rejected", now, ev, f"risk check: {why}")
                    continue
                rec = self._decision(st, s, "buy" if intent["side"] > 0 else "short", now, ev, intent["reason"])
                full = {**intent, "decision_id": rec["id"], "asset": a, "symbol": self.cfg["instruments"][a]}
                eq_before = equity(st, mids)
                pos, why = broker.open_position({"id": self.pid}, full, qty, b, t_exec[a], self.meta[a]["taker"], self.cfg,
                                                decision_mid=self.snaps[a]["mid"])
                if not pos:
                    rec.update(action="rejected", reason=f"fill: {why}")
                    continue
                fill = pos["entry_price"]
                pos["target"] = fill * (1 + intent["side"] * intent["target_pct"] / 100)
                pos["stop"] = fill * (1 - intent["side"] * intent["stop_pct"] / 100)
                pos["model"], pos["expected_net_pct"] = ev["model"], ev["expected_net_pct"]
                st["positions"][a] = pos
                st["cash"] -= pos["entry_fee"]
                st["fees"] += pos["entry_fee"]
                st["slippage"] += pos["entry_slip_cost"]
                rec.update(position_id=pos["id"], qty=qty, fill=fill, stop=pos["stop"], target=pos["target"],
                           expiry=pos["expiry"], notional=qty * fill, equity_at_open=eq_before)

        # 4. mark, persist, publish
        eq = equity(st, mids)
        st["peak"] = max(st["peak"], eq)
        st["max_dd"] = max(st["max_dd"], (st["peak"] - eq) / st["peak"] if st["peak"] else 0.0)
        if eq < st["day_start_equity"] * (1 - self.cfg["risk"]["daily_loss_stop"]):
            st["halted_day"] = day
        st["last_run"] = iso(now)
        for k in [k for k, v in st["seen"].items() if v["status"] != "waiting" and parse_time(v["first"]) < now - timedelta(days=14)]:
            st["seen"][k] = {"first": st["seen"][k]["first"], "status": st["seen"][k]["status"]}   # keep the id, drop the detail
        if self.records:
            with open(self.folder / "ledger.jsonl", "a", encoding="utf-8") as fh:
                for r in self.records:
                    fh.write(json.dumps(r, sort_keys=True) + "\n")
        write_json_atomic(self.folder / "state.json", st)
        write_json_atomic(self.folder / "learning.json", learn)
        self._publish(st, eq, model, learn, now)
        return {"equity": eq, "records": len(self.records), "warnings": self.warn}

    def _decision(self, st, s, action, now, ev, reason):
        rec = {"type": "decision", "id": sid("udec" if self.pid == PID else f"{self.pid.lower()}dec", s["event_id"], action, iso(now)), "portfolio": self.pid, "time": iso(now),
               "event_id": s["event_id"], "asset": s["asset"], "direction": s["direction"], "title": s["title"],
               "state": s["state"], "forecast_pct": s["mid_pct"], "window_hours": s["window_hours"], "action": action,
               "reason": reason, **{k: ev.get(k) for k in ("expected_net_pct", "contributions", "facts", "model", "margin_pct", "round_trip_cost_pct")}}
        self.records.append(rec)
        return rec

    def _publish(self, st, eq, model, learn, now):
        path = self.docs / self.docs_name
        try:
            old = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            old = {}
        pts = (old.get("equity") or [])[-MAX_POINTS:]
        if not pts or pts[-1][0] != iso(now):
            pts.append([iso(now), round(eq, 2)])
        trades, decisions = [], []
        try:
            for line in open(self.folder / "ledger.jsonl", encoding="utf-8"):
                r = json.loads(line)
                (trades if r["type"] == "trade" else decisions).append(r)
        except OSError:
            pass
        mids = {a: s["mid"] for a, s in self.snaps.items()}
        out = {"portfolio": self.pid, "asset": self.asset, "name": self.name, "generated": iso(now), "inception": st["inception"],
               "start_capital": START_CAPITAL, "equity_now": round(eq, 2), "return_pct": round((eq / START_CAPITAL - 1) * 100, 3),
               "closed_trades": st["closed_trades"], "wins": st["wins"], "realized": round(st["realized"], 2),
               "fees": round(st["fees"], 2), "funding": round(st["funding"], 2), "slippage": round(st["slippage"], 2),
               "max_drawdown_pct": round(st["max_dd"] * 100, 3),
               "open_positions": [{**{k: p.get(k) for k in ("asset", "side", "qty", "entry_time", "entry_price", "stop", "target",
                                                           "expiry", "event_id", "reason", "expected_net_pct", "model", "entry_fee")},
                                   "unrealized": round(p["side"] * (mids.get(a, p["entry_mid"]) - p["entry_price"]) * p["qty"], 2)}
                                  for a, p in st["positions"].items()],
               "trades": trades[-300:], "decisions": decisions[-300:],
               "model": {k: model.get(k) for k in ("version", "asset", "features", "weights", "intercept", "fitted_weights", "ci95",
                                                   "intercept_ci95", "intercept_rule", "margin_pct", "trained_on", "ridge_alpha", "sharing")},
               "learning": [{k: c.get(k) for k in ("id", "checkpoint", "status", "proposed_at", "decided_at", "validation")}
                            | {"weights": (c.get("model") or {}).get("weights")} for c in learn.get("candidates", [])],
               "equity": pts, "warnings": self.warn[-10:]}
        self.docs.mkdir(parents=True, exist_ok=True)
        write_json_atomic(path, out)


# per-asset portfolios (since the split): id, asset, name, folder, page file, model file
SPLIT = (("UB", "Bitcoin", "Unified Model · Bitcoin", "unified_btc", "unified_btc.json", "unified_btc_model.json"),
         ("UG", "Gold", "Unified Model · Gold", "unified_gold", "unified_gold.json", "unified_gold_model.json"))


def run(cfg, venue, ledger_dir, docs_dir, repo):
    """Entry point from paper/run.py (wrapped there: a failure must never stop the trial's cycle). Runs UB and UG, each
    in its own try so one cannot stop the other; the combined portfolio U is archived and no longer trades."""
    base, out = Path(ledger_dir).parent, {}
    for pid, asset, name, folder, page, model in SPLIT:
        try:
            out[pid] = Unified(cfg, venue, base / folder, docs_dir, base / "gates" / "opportunities.json",
                               Path(repo) / "paper" / model, pid=pid, asset=asset, name=name, docs_name=page).run()
        except Exception as e:                       # noqa: BLE001 - reported, never fatal
            print(f"unified {pid}:", type(e).__name__, str(e)[:200])
    archive_combined(base / "unified", docs_dir)
    return out


ARCHIVED_AT = "2026-12-20"


def archive_combined(folder, docs_dir):
    """The combined portfolio U stopped trading at the split. Its state, ledger and learning stay untouched; its page
    file is marked archived once (history kept)."""
    path = Path(docs_dir) / "unified.json"
    try:
        d = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return
    if d.get("archived"):
        return
    d["archived"] = {"date": ARCHIVED_AT, "open_positions_at_archive": len(d.get("open_positions") or []),
                     "why": "Split into two independent portfolios, Bitcoin (UB) and Gold (UG), each with its own $10,000. "
                            "History kept as it was; this portfolio makes no new decisions."}
    write_json_atomic(path, d)
