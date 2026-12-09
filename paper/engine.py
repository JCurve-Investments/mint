"""
One paper-trading cycle. Called once per MINT run (after MINT has finished), and safe to call twice.

Order of work in a cycle:
  1. lock, load state (restore from backup if corrupted)
  2. reference data (quantity steps daily; funding history every run; fees from the published tier in config)
     and DECISION-time snapshots (book, candles), with freshness checks
  3. open positions: stop/target checks on 1-minute candles (funding settled up to the exit time), continuous
     funding accrual for positions still open, time exits queued for execution
  4. open watches (confirm / fade): queue an entry, keep waiting, or give up
  5. new MINT signals: eligibility, features, one recorded decision per portfolio (including "no trade")
  6. EXECUTION: wait the configured delay, fetch a NEW order book, fill queued exits then entries against it
  7. mark every portfolio to market, daily loss stop, save state atomically, flush the ledger, append the run log
"""

import copy
import json
import math
import time
from datetime import timedelta

from . import broker, selector, signals as sigmod, store
from .marketdata import build_snapshot, features
from .strategies import REGISTRY
from .util import DataError, iso, require_mode, parse_time, sid, utcnow


def new_portfolio(spec, cfg):
    cap = float(cfg["start_capital"])
    return {**spec, "cash": cap, "start_capital": cap, "positions": {}, "watches": {}, "decided": [],
            "closed_trades": 0, "wins": 0, "realized": 0.0, "fees": 0.0, "funding": 0.0, "slippage": 0.0,
            "day": None, "day_start_equity": cap, "halted_day": None, "equity": cap, "peak": cap, "max_dd": 0.0,
            "equity_history": []}


def new_state(cfg, now):
    pfs = {}
    for spec in cfg["portfolios"]:
        pfs[spec["id"]] = new_portfolio(dict(spec), cfg)
    c = cfg["controls"]
    for i in range(1, c["random_selector_runs"] + 1):
        pid = f"E{i:02d}"
        pfs[pid] = new_portfolio({"id": pid, "name": f"Random selector #{i}", "kind": "random_selector",
                                  "run": i, "control": True}, cfg)
    for i in range(1, c["random_entry_runs"] + 1):
        pid = f"F{i:02d}"
        pfs[pid] = new_portfolio({"id": pid, "name": f"Random entry #{i}", "kind": "random_entry",
                                  "run": i, "control": True}, cfg)
    return {"schema": store.SCHEMA, "seq": 0, "created": iso(now), "start": iso(now), "last_run": None,
            "mode": require_mode(cfg), "config_version": cfg["version"], "portfolios": pfs,
            "signals": {}, "reference": {}, "health": {}}


def equity_of(pf, mids):
    eq = pf["cash"]
    for a, p in pf["positions"].items():
        m = mids.get(a, p["entry_mid"])
        eq += p["side"] * (m - p["entry_price"]) * p["qty"] + p.get("funding_open", 0.0)
    return eq


def is_main(pf):
    return not pf.get("control")


class Engine:
    def __init__(self, cfg, venue, events_loader=sigmod.load_events, state_path=store.STATE, prev_path=store.PREV,
                 lock_path=store.LOCK, ledger=None, runlog_path=None, sleep=time.sleep, clock=utcnow):
        self.cfg, self.venue, self.events_loader = cfg, venue, events_loader
        self.state_path, self.prev_path, self.lock_path = state_path, prev_path, lock_path
        self.ledger = ledger or store.Ledger()
        self.runlog_path = runlog_path or state_path.parent / "runs.jsonl"
        self.sleep, self.clock = sleep, clock

    # ------------------------------------------------------------------------------------------------------
    def run(self, now=None):
        now = now or self.clock()
        run_id = sid("run", iso(now), n=10)
        store.acquire_lock(run_id, now, self.cfg["limits"]["lock_stale_minutes"], self.lock_path)
        try:
            return self._run(now, run_id)
        finally:
            store.release_lock(run_id, self.lock_path)

    def _run(self, now, run_id):
        cfg = self.cfg
        mode = require_mode(cfg)                      # no default: a missing or invalid mode stops the run
        t_start = time.monotonic()
        state, incident = store.load_state(self.state_path, self.prev_path)
        first = state is None
        if first:
            state = new_state(cfg, now)
        if state.get("mode") != mode:
            raise store.StateCorrupt(f"state belongs to mode '{state.get('mode')}', config says '{mode}'")
        loaded_seq = state.get("seq", 0)
        if state.get("last_run") and parse_time(state["last_run"]) >= now:
            return {"skipped": "a run at or after this time was already processed"}
        self.health = {"run_id": run_id, "time": iso(now), "errors": [], "warnings": [], "assets": {}, "freshness": {}}
        if incident:
            self.health["warnings"].append(incident)
        self.records, self.pending_entries, self.pending_exits = [], [], []
        self.exec_info = {}
        self.ref = self._reference(state, now)
        self.snaps, self.live = self._snapshots(state, now)
        if not state.get("started_ok") and len(self.snaps) == len(cfg["instruments"]):
            state["start"], state["started_ok"] = iso(now), True     # the evaluation clock starts with good data
        mids = {a: s["mid"] for a, s in self.snaps.items()}

        for pf in state["portfolios"].values():
            self._roll_day(pf, mids, now)
            self._manage_positions(pf, now)
        if not state["portfolios"]["G"]["positions"] and not state.get("buy_hold_opened"):
            self._queue_buy_hold(state["portfolios"]["G"], now)
        for pf in state["portfolios"].values():
            self._watches(pf, now)
        new_sig = self._new_signals(state, now)
        fills = self._execute(state, now)
        if state["portfolios"]["G"]["positions"]:
            state["buy_hold_opened"] = True

        mids = {a: s["mid"] for a, s in self.snaps.items()}
        mids.update({a: e["mid"] for a, e in self.exec_info.items() if e.get("mid")})
        for pf in state["portfolios"].values():
            self._mark(pf, mids, now)
        for rec in self.records:
            self.ledger.add(rec, now)
        state["last_run"] = iso(now)
        state["health"] = self.health
        state["reference"] = self.ref.get("cache", state.get("reference", {}))
        if self.health["errors"] or self.health["warnings"]:      # quiet runs are not in the ledger (see run log)
            self.ledger.add({"type": "run", "id": f"run-{run_id}", "time": iso(now), "health": self.health}, now)
        store.save_state(state, loaded_seq, self.state_path, self.prev_path)
        written = self.ledger.flush()
        self._run_log(now, run_id, t_start, new_sig, fills, written)
        return {"run_id": run_id, "ledger_records": written, "health": self.health, "state": state}

    def _run_log(self, now, run_id, t_start, new_sig, fills, written):
        rec = {"run_id": run_id, "time": iso(now), "seconds": round(time.monotonic() - t_start, 2),
               "assets": self.health["assets"], "freshness": self.health["freshness"],
               "market": {a: {"mid": sn["mid"], "spread_bps": sn["spread_bps"], "mark": sn.get("mark"),
                              "funding_rel_current": sn.get("funding_rel_current")} for a, sn in self.snaps.items()},
               "execution": self.exec_info, "new_signals": new_sig, "fills": fills, "ledger_records": written,
               "errors": len(self.health["errors"]), "warnings": len(self.health["warnings"])}
        self.runlog_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.runlog_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, default=str) + "\n")

    # ------------------------------------------------------------------------------------------------------
    def _reference(self, state, now):
        """Quantity steps (daily), fees (published tier from config), funding history (every run)."""
        cfg, cache = self.cfg, copy.deepcopy(state.get("reference") or {})
        fees = cfg["fees"]
        age_ok = cache.get("time") and (now - parse_time(cache["time"])).total_seconds() / 3600 \
            < cfg["limits"]["reference_data_max_age_hours"]
        if not age_ok:
            try:
                inst = self.venue.instruments()
                per = {}
                for asset, sym in cfg["instruments"].items():
                    i = inst.get(sym)
                    if not i or not i["tradeable"]:
                        raise DataError(f"{sym} is not listed or not tradeable")
                    per[asset] = {"symbol": sym, "qty_step": i["qty_step"], "tick": i["tick"]}
                cache = {"time": iso(now), "assets": per}
            except DataError as e:
                if cache.get("assets"):
                    self.health["warnings"].append(f"instrument refresh failed, using cache from {cache['time']}: {e}")
                else:
                    self.health["errors"].append(f"no instrument data: {e}")
        for a in (cache.get("assets") or {}).values():
            a.update({"taker": fees["taker"], "maker": fees["maker"], "fee_name": fees["tier"],
                      "fee_source": f"published tier, {fees['source']} (as of {fees['as_of']})"})
        meta = {}
        for asset, sym in cfg["instruments"].items():
            base = (cache.get("assets") or {}).get(asset)
            if not base:
                continue
            try:
                rates, interval = self.venue.funding_history(sym)
                meta[asset] = {**base, "funding": rates, "funding_interval_h": interval}
            except DataError as e:
                self.health["errors"].append(f"{asset}: funding unavailable: {e}")
        return {"cache": cache, "meta": meta}

    def _snapshots(self, state, now):
        snaps, live = {}, {}
        lim = self.cfg["limits"]
        for asset, sym in self.cfg["instruments"].items():
            meta = self.ref["meta"].get(asset)
            if not meta:
                self.health["assets"][asset] = "no reference data: no new trades, exits deferred"
                continue
            since = now - timedelta(hours=6)
            for pf in state["portfolios"].values():
                p = pf["positions"].get(asset)
                if p:
                    since = min(since, parse_time(p["last_candle"]))
            try:
                snap, lv = build_snapshot(self.venue, asset, sym, now, meta, since)
                lag = (now - (lv["minute"][-1][0] + timedelta(minutes=1))).total_seconds() / 60 if lv["minute"] else None
                self.health["freshness"][asset] = {"last_closed_candle_lag_min": round(lag, 2) if lag is not None else None,
                                                   "hourly_candles": len(lv["hourly"]), "minute_candles": len(lv["minute"])}
                if lag is None or lag > lim["max_candle_lag_minutes"]:
                    raise DataError(f"1-minute candles are stale (last closed {lag} min ago)")
                lv["funding"] = meta["funding"]
                lv["interval"] = meta["funding_interval_h"]
                snaps[asset], live[asset] = snap, lv
                self.health["assets"][asset] = "ok"
                if (now - since) > timedelta(hours=48):
                    self.health["warnings"].append(f"{asset}: positions not checked for over 48 h; "
                                                   "candles only cover the last 48 h")
            except DataError as e:
                self.health["assets"][asset] = f"data error: {e}"
                self.health["errors"].append(f"{asset}: {e}")
        return snaps, live

    # ------------------------------------------------------------------------------------------------------
    def _roll_day(self, pf, mids, now):
        day = now.strftime("%Y-%m-%d")
        if pf["day"] != day:
            pf["day"] = day
            pf["day_start_equity"] = equity_of(pf, mids)

    def _settle(self, pf, pos, upto, settle_all):
        asset = pos["asset"]
        snap, lv = self.snaps.get(asset), self.live.get(asset)
        pays, warns = broker.accrue_funding(pos, lv["funding"], lv["interval"], upto, lv["minute"],
                                            snap["mid"], snap.get("funding_rel_current"), settle_all)
        for w in warns:
            self.health["warnings"].append(f"{pf['id']} {asset}: {w}")
        for pay in pays:
            pf["cash"] += pay["amount"]
            pf["funding"] += pay["amount"]
            if is_main(pf):                             # controls: funding is kept on the position and trade
                self.records.append({"type": "funding", "id": sid("fund", pos["id"], pay["period_start"], pay["to"]),
                                     "portfolio": pf["id"], "position_id": pos["id"], "asset": asset, **pay})

    def _manage_positions(self, pf, now):
        for asset in list(pf["positions"]):
            pos = pf["positions"][asset]
            if not self.snaps.get(asset):
                continue
            if pos.get("strategy") != "buy_hold":
                hit = broker.check_resting_exits(pos, self.live[asset]["minute"], now, self.cfg)
                if hit:
                    price, when, reason, ref = hit
                    pos["exit_ref"] = ref
                    upto = max(when, parse_time(pos["funding_settled_to"]))
                    self._settle(pf, pos, upto, settle_all=True)        # funding stops at the exit time
                    self._close(pf, asset, price, when, reason, now)
                    continue
            else:
                pos["last_candle"] = iso(now.replace(second=0, microsecond=0) - timedelta(minutes=1))
            self._settle(pf, pos, now, settle_all=False)
            if pos.get("strategy") != "buy_hold" and now >= parse_time(pos["expiry"]):
                self.pending_exits.append((pf, asset, "time (forecast window ended)"))

    def _close(self, pf, asset, price, when, reason, now):
        pos = pf["positions"].pop(asset)
        t = broker.close_position(pos, price, when, reason, now)
        pf["cash"] += t["gross_pnl"] - t["exit_fee"]
        pf["fees"] += t["exit_fee"]
        pf["slippage"] += t["exit_slip_cost"]
        pf["realized"] += t["net_pnl"]
        pf["closed_trades"] += 1
        pf["wins"] += 1 if t["net_pnl"] > 0 else 0
        t["control"] = bool(pf.get("control"))
        t["portfolio_kind"] = pf["kind"]
        self.records.append(t)

    def _queue_buy_hold(self, pf, now):
        if pf["positions"] or len(self.snaps) < len(self.cfg["instruments"]):
            return
        for asset, snap in self.snaps.items():
            rec = {"type": "decision", "id": sid("dec", pf["id"], "buy_hold", asset), "portfolio": pf["id"],
                   "kind": "buy_hold", "control": False, "event_id": None, "stage": "benchmark", "time": iso(now),
                   "asset": asset, "action": "pending", "strategy": "buy_hold", "reason": "buy and hold benchmark"}
            intent = {"kind": "intent", "strategy": "buy_hold", "side": 1, "event_id": None, "target_pct": None,
                      "stop_pct": None, "expiry": now + timedelta(days=3650), "probability": None,
                      "reason": "buy and hold benchmark", "notional_fraction": 1 / len(self.cfg["instruments"])}
            self.pending_entries.append((pf, intent, snap, rec))
            self.records.append(rec)

    # ------------------------------------------------------------------------------------------------------
    def _round_qty(self, qty, step):
        if step:
            qty = math.floor(qty / step + 1e-9) * step
        return max(qty, 0.0)

    def _risk_size(self, pf, intent, asset, bid, ask, mids, now, book=None):
        """(qty, None) or (0, reason) at EXECUTION prices. Never exceeds equity, exposure or position limits."""
        r = self.cfg["risk"]
        meta = self.ref["meta"][asset]
        eq = equity_of(pf, mids)
        if eq <= 0:
            return 0, "portfolio equity is zero"
        if asset in pf["positions"]:
            return 0, "already holding this asset"
        price = ask if intent["side"] > 0 else bid
        fee_buffer = 1 - 2 * meta["taker"] - 0.002
        open_notional = sum(p["qty"] * mids.get(a, p["entry_mid"]) for a, p in pf["positions"].items())
        if intent["strategy"] == "buy_hold":
            notional = min(eq * intent["notional_fraction"], eq * r["max_gross_exposure"] - open_notional) * fee_buffer
        else:
            if pf["halted_day"] == now.strftime("%Y-%m-%d"):
                return 0, f"daily loss stop hit ({r['daily_loss_stop']:.0%}); no new trades today"
            if len(pf["positions"]) >= r["max_open_positions"]:
                return 0, f"already {len(pf['positions'])} open positions (limit {r['max_open_positions']})"
            stop_dist = price * intent["stop_pct"] / 100
            if stop_dist <= 0:
                return 0, "invalid stop distance"
            qty_risk = eq * r["risk_per_trade"] / stop_dist
            notional = min(qty_risk * price, eq * r["max_position_fraction"],
                           (eq * r["max_gross_exposure"] - open_notional) * fee_buffer)
        if notional <= 0:
            return 0, "no exposure left within the limits"
        qty = self._round_qty(notional / price, meta.get("qty_step"))
        if book and qty > 0:                         # caps apply to the real fill (book walk + slippage), not the touch
            est, _ = broker.market_fill(intent["side"], qty, book, self.cfg)
            if est and qty * est > notional:
                qty = self._round_qty(notional / est * (1 - 1e-9), meta.get("qty_step"))
        if qty <= 0:
            return 0, "size rounds down to zero at the exchange's quantity step"
        return qty, None

    def _record_decision(self, pf, event_id, stage, now, **kw):
        return {"type": "decision", "id": sid("dec", pf["id"], event_id, stage), "portfolio": pf["id"],
                "kind": pf["kind"], "control": bool(pf.get("control")), "event_id": event_id, "stage": stage,
                "time": iso(now), **kw}

    def _apply_result(self, pf, res, ev_id, snap, now, rec):
        if res["kind"] == "intent":
            rec.update(action="pending", strategy=res["strategy"], reason=res["reason"],
                       decision_mid=snap["mid"])
            self.pending_entries.append((pf, res, snap, rec))
        elif res["kind"] == "watch":
            pf["watches"][ev_id] = {**res, "decision_id": rec["id"], "opened": iso(now)}
            rec.update(action="watch", strategy=res["strategy"], reason=res["reason"])
        else:
            rec.update(action="none", reason=res["reason"])
        self.records.append(rec)

    def _watches(self, pf, now):
        for ev_id in list(pf["watches"]):
            w = pf["watches"][ev_id]
            snap = self.snaps.get(w["sig"]["asset"])
            if not snap:
                continue
            res = REGISTRY[w["strategy"]].on_watch(w, snap, now, self.cfg)
            if res is None:
                continue
            pf["watches"].pop(ev_id)
            rec = self._record_decision(pf, ev_id, "watch-" + w["strategy"], now, strategy=w["strategy"],
                                        snapshot_id=snap["id"], asset=w["sig"]["asset"],
                                        probability=w["sig"].get("probability"))
            self._apply_result(pf, res, ev_id, snap, now, rec)

    def _new_signals(self, state, now):
        cfg = self.cfg
        try:
            events = self.events_loader()
        except (OSError, ValueError) as e:
            self.health["errors"].append(f"could not read MINT events: {e}")
            return 0
        n = 0
        for sig in sigmod.signals(events, now):
            ev_id = sig["event_id"]
            rec_state = state["signals"].get(ev_id)
            if rec_state and rec_state["status"] != "pending":
                continue
            if sig["age_min"] > 24 * 60:
                continue                                    # long before this engine ran: not a live signal
            ok, why = sigmod.eligibility(sig, cfg)
            if not ok and sig["state"] not in cfg["eligibility"]["states"] \
                    and sig["age_min"] <= cfg["eligibility"]["max_signal_age_minutes"]:
                state["signals"][ev_id] = {"status": "pending", "since": iso(now), "reason": why}
                continue                                    # may still become an alert: wait
            n += 1
            base = {"type": "signal", "id": sid("sig", ev_id), "event_id": ev_id, "time": iso(now),
                    "asset": sig["asset"], "direction": sig["direction"], "probability": sig["probability"],
                    "mid_pct": sig["mid_pct"], "window_hours": sig["window_hours"], "made": iso(sig["made"]),
                    "sources": sig["sources"], "factor": sig["factor"], "title": sig["title"],
                    "mint_state": sig["state"], "age_min": sig["age_min"]}
            if not ok:
                state["signals"][ev_id] = {"status": "ineligible", "time": iso(now), "reason": why}
                self.records.append({**base, "eligible": False, "reason": why,
                                     "decision": "no trade (all portfolios): " + why})
                continue
            snap = self.snaps.get(sig["asset"])
            if not snap:
                why = "market data unavailable at decision time"
                state["signals"][ev_id] = {"status": "decided", "time": iso(now), "reason": why}
                self.records.append({**base, "eligible": True, "reason": why,
                                     "decision": "no trade (all portfolios): " + why})
                continue
            feats = features(sig, snap, self.live[sig["asset"]], cfg, cfg["start_capital"] * 0.25)
            self.records.append({"type": "snapshot", "id": snap["id"], **snap})
            self.records.append({**base, "eligible": True, "features": feats, "snapshot_id": snap["id"]})
            state["signals"][ev_id] = {"status": "decided", "time": iso(now)}
            for pf in state["portfolios"].values():
                if pf["kind"] == "buy_hold" or ev_id in pf["decided"]:
                    continue
                res, chosen, why_sel = selector.decide(pf, sig, feats, snap, cfg)
                rec = self._record_decision(pf, ev_id, "signal", now, chosen=chosen, selector_reason=why_sel,
                                            snapshot_id=snap["id"], probability=sig["probability"],
                                            asset=sig["asset"])
                if is_main(pf):
                    rec["features"] = feats
                self._apply_result(pf, res, ev_id, snap, now, rec)
                pf["decided"] = (pf["decided"] + [ev_id])[-100:]     # extra guard; state["signals"] is the main one
        cutoff = now - timedelta(days=3)
        state["signals"] = {k: v for k, v in state["signals"].items()
                            if parse_time(v.get("time") or v.get("since")) > cutoff}
        return n

    # ------------------------------------------------------------------------------------------------------
    def _execute(self, state, now):
        """Phase 2: wait the execution delay, fetch a NEW book per asset, fill exits first, then entries."""
        if not self.pending_entries and not self.pending_exits:
            return 0
        assets = {a for _, a, _ in self.pending_exits} | {s["asset"] for _, _, s, _ in self.pending_entries}
        self.sleep(float(self.cfg["execution"]["delay_seconds"]))
        books = {}
        for asset in sorted(assets):
            try:
                book = self.venue.order_book(self.cfg["instruments"][asset])
                t_exec = self.clock()
                bid, ask = book["bids"][0][0], book["asks"][0][0]
                books[asset] = book
                self.exec_info[asset] = {"time": iso(t_exec), "delay_seconds_after_decision": round(
                    (t_exec - now).total_seconds(), 3), "bid": bid, "ask": ask, "mid": (bid + ask) / 2,
                    "decision_mid": self.snaps[asset]["mid"]}
            except DataError as e:
                self.health["errors"].append(f"{asset}: execution book unavailable: {e}")
        mids = {a: s["mid"] for a, s in self.snaps.items()}
        mids.update({a: e["mid"] for a, e in self.exec_info.items()})
        fills = 0
        for pf, asset, reason in self.pending_exits:
            if asset not in books or asset not in pf["positions"]:
                self.health["warnings"].append(f"{pf['id']} {asset}: time exit postponed (no execution book)")
                continue
            pos = pf["positions"][asset]
            price, info = broker.market_fill(-pos["side"], pos["qty"], books[asset], self.cfg)
            if price is None:
                self.health["warnings"].append(f"{pf['id']} {asset}: time exit postponed ({info})")
                continue
            t_exec = parse_time(self.exec_info[asset]["time"])
            pos["exit_ref"] = self.exec_info[asset]["mid"]
            pos["exit_decision_mid"] = self.snaps[asset]["mid"]
            self._settle(pf, pos, max(t_exec, parse_time(pos["funding_settled_to"])), settle_all=True)
            self._close(pf, asset, price, t_exec, reason, now)
            fills += 1
        for pf, intent, snap, rec in self.pending_entries:
            asset = snap["asset"]
            if asset not in books:
                rec.update(action="rejected", reason="execution book unavailable")
                continue
            ex = self.exec_info[asset]
            qty, why = self._risk_size(pf, intent, asset, ex["bid"], ex["ask"], mids, now, books[asset])
            if not qty:
                rec.update(action="rejected", reason=f"risk check: {why}")
                continue
            meta = self.ref["meta"][asset]
            full = {**intent, "decision_id": rec["id"], "asset": asset, "symbol": snap["symbol"]}
            eq_before = equity_of(pf, mids)
            pos, why = broker.open_position(pf, full, qty, books[asset], parse_time(ex["time"]), meta["taker"],
                                            self.cfg, decision_mid=snap["mid"])
            if not pos:
                rec.update(action="rejected", reason=f"fill: {why}")
                continue
            side, fill = pos["side"], pos["entry_price"]
            if intent["strategy"] == "buy_hold":
                pos["stop"], pos["target"] = 0.0, 1e18
            else:
                pos["target"] = fill * (1 + side * intent["target_pct"] / 100)
                pos["stop"] = fill * (1 - side * intent["stop_pct"] / 100)
            pf["positions"][asset] = pos
            pf["cash"] -= pos["entry_fee"]
            pf["fees"] += pos["entry_fee"]
            pf["slippage"] += pos["entry_slip_cost"]
            rec.update(action="open", position_id=pos["id"], qty=qty, fill=fill, stop=pos["stop"],
                       target=pos["target"], expiry=pos["expiry"], notional=qty * fill, equity_at_open=eq_before,
                       exec_time=ex["time"], decision_mid=snap["mid"], exec_mid=ex["mid"])
            if is_main(pf):
                self.records.append({"type": "open", "id": sid("open", pos["id"]), **pos, "equity_at_open": eq_before})
            fills += 1
        return fills

    def _mark(self, pf, mids, now):
        eq = equity_of(pf, mids)
        pf["equity"] = eq
        pf["peak"] = max(pf["peak"], eq)
        pf["max_dd"] = max(pf["max_dd"], (pf["peak"] - eq) / pf["peak"] if pf["peak"] else 0)
        r = self.cfg["risk"]
        if eq < pf["day_start_equity"] * (1 - r["daily_loss_stop"]):
            pf["halted_day"] = now.strftime("%Y-%m-%d")
        day = now.strftime("%Y-%m-%d")
        h = pf["equity_history"]
        if h and h[-1][0] == day:
            h[-1][1] = round(eq, 4)
        else:
            h.append([day, round(eq, 4)])
