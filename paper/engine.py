"""
One paper-trading cycle. Called once per MINT run (after MINT has finished), and safe to call twice.

Order of work in a cycle:
  1. lock, load state (restore from backup if corrupted)
  2. reference data (fees, quantity steps; refreshed daily) and live snapshots (book, candles, funding)
  3. open positions: funding payments, stop/target checks on 1-minute candles, time exits at the live book
  4. open watches (confirm / fade): enter, keep waiting, or give up
  5. new MINT signals: eligibility, features, one recorded decision per portfolio (including "no trade")
  6. mark every portfolio to market, daily loss stop, save state atomically, flush the ledger
"""

import copy
import math
from datetime import timedelta

from . import broker, selector, signals as sigmod, store
from .marketdata import build_snapshot, features
from .strategies import REGISTRY
from .util import DataError, iso, parse_time, sid, utcnow

FEATURE_KEYS_MAIN = None   # all features are stored for main portfolios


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
            "config_version": cfg["version"], "portfolios": pfs, "signals": {}, "reference": {}, "health": {}}


def equity_of(pf, mids):
    eq = pf["cash"]
    for a, p in pf["positions"].items():
        m = mids.get(a, p["entry_mid"])
        eq += p["side"] * (m - p["entry_price"]) * p["qty"]
    return eq


def is_main(pf):
    return not pf.get("control")


class Engine:
    def __init__(self, cfg, venue, events_loader=sigmod.load_events, state_path=store.STATE, prev_path=store.PREV,
                 lock_path=store.LOCK, ledger=None):
        self.cfg, self.venue, self.events_loader = cfg, venue, events_loader
        self.state_path, self.prev_path, self.lock_path = state_path, prev_path, lock_path
        self.ledger = ledger or store.Ledger()

    # ------------------------------------------------------------------------------------------------------
    def run(self, now=None):
        now = now or utcnow()
        run_id = sid("run", iso(now), n=10)
        store.acquire_lock(run_id, now, self.cfg["limits"]["lock_stale_minutes"], self.lock_path)
        try:
            return self._run(now, run_id)
        finally:
            store.release_lock(run_id, self.lock_path)

    def _run(self, now, run_id):
        cfg = self.cfg
        state, incident = store.load_state(self.state_path, self.prev_path)
        first = state is None
        if first:
            state = new_state(cfg, now)
        loaded_seq = state.get("seq", 0)
        if state.get("last_run") and parse_time(state["last_run"]) >= now:
            return {"skipped": "a run at or after this time was already processed"}
        self.health = {"run_id": run_id, "time": iso(now), "errors": [], "warnings": [], "assets": {}}
        if incident:
            self.health["warnings"].append(incident)
        self.ref = self._reference(state, now)
        self.snaps, self.live = self._snapshots(state, now)
        mids = {a: s["mid"] for a, s in self.snaps.items()}
        if not state.get("started_ok") and len(self.snaps) == len(cfg["instruments"]):
            state["start"], state["started_ok"] = iso(now), True     # the evaluation clock starts with good data

        for pf in state["portfolios"].values():
            self._roll_day(pf, mids, now)
            self._manage_positions(pf, now)
        if first or not state["portfolios"]["G"]["positions"]:
            self._buy_hold(state["portfolios"]["G"], now)
        for pf in state["portfolios"].values():
            self._watches(pf, now)
        self._new_signals(state, now)

        for pf in state["portfolios"].values():
            self._mark(pf, mids, now)
        state["last_run"] = iso(now)
        state["health"] = self.health
        state["reference"] = self.ref.get("cache", state.get("reference", {}))
        if self.health["errors"] or self.health["warnings"]:      # quiet runs are not logged (health is in state)
            self.ledger.add({"type": "run", "id": f"run-{run_id}", "time": iso(now), "health": self.health}, now)
        store.save_state(state, loaded_seq, self.state_path, self.prev_path)
        written = self.ledger.flush()
        return {"run_id": run_id, "ledger_records": written, "health": self.health, "state": state}

    # ------------------------------------------------------------------------------------------------------
    def _reference(self, state, now):
        """Fees, quantity steps and funding, per asset. Instruments and fee schedules are re-read once a day;
        funding history every run (needed for payments). No hard-coded fallbacks."""
        cfg, cache = self.cfg, copy.deepcopy(state.get("reference") or {})
        age_ok = cache.get("time") and (now - parse_time(cache["time"])).total_seconds() / 3600 \
            < cfg["limits"]["reference_data_max_age_hours"]
        if not age_ok:
            try:
                inst = self.venue.instruments()
                fees = self.venue.fee_schedules()
                per = {}
                for asset, sym in cfg["instruments"].items():
                    i = inst.get(sym)
                    if not i or not i["tradeable"]:
                        raise DataError(f"{sym} is not listed or not tradeable")
                    fee, how = fees.get(i["fee_schedule"]), "instrument's own fee schedule"
                    if fee is None:
                        fee = max(fees.values(), key=lambda f: f["taker"])
                        how = "instrument schedule not given; used the HIGHEST published taker fee (conservative)"
                    per[asset] = {"symbol": sym, "taker": fee["taker"], "maker": fee["maker"], "fee_name": fee["name"],
                                  "fee_source": how, "qty_step": i["qty_step"], "tick": i["tick"]}
                cache = {"time": iso(now), "assets": per}
            except DataError as e:
                if cache.get("assets"):
                    self.health["warnings"].append(f"reference data refresh failed, using cache from {cache['time']}: {e}")
                else:
                    self.health["errors"].append(f"no reference data (fees unknown): {e}")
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
                lv["funding"] = meta["funding"]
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

    def _manage_positions(self, pf, now):
        for asset in list(pf["positions"]):
            pos = pf["positions"][asset]
            snap, lv = self.snaps.get(asset), self.live.get(asset)
            if not snap:
                continue
            for pay in broker.apply_funding(pos, lv["funding"], lv["minute"], now, snap["mid"]):
                pf["cash"] += pay["amount"]
                pf["funding"] += pay["amount"]
                if is_main(pf):                         # controls: funding is kept on the position and trade
                        self.ledger.add({"type": "funding", "id": sid("fund", pos["id"], pay["time"]),
                                     "portfolio": pf["id"], "position_id": pos["id"], **pay}, now)
            if pos.get("strategy") == "buy_hold":
                pos["last_candle"] = iso(now.replace(second=0, microsecond=0) - timedelta(minutes=1))
                continue
            hit = broker.check_resting_exits(pos, lv["minute"], now, self.cfg)
            if hit:
                price, when, reason, ref = hit
                pos["exit_ref"] = ref
                self._close(pf, asset, price, when, reason, now)
                continue
            if now >= parse_time(pos["expiry"]):
                price, info = broker.market_fill(-pos["side"], pos["qty"], lv["book"], self.cfg)
                if price is None:
                    self.health["warnings"].append(f"{pf['id']} {asset}: time exit postponed ({info})")
                    continue
                pos["exit_ref"] = snap["mid"]
                self._close(pf, asset, price, now, "time (forecast window ended)", now)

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
        self.ledger.add(t, now)

    def _buy_hold(self, pf, now):
        if pf["positions"] or len(self.snaps) < len(self.cfg["instruments"]):
            return
        n = len(self.cfg["instruments"])
        for asset, snap in self.snaps.items():
            notional = pf["cash"] / n * 0.98
            qty = self._round_qty(notional / snap["ask"], snap)
            intent = {"side": 1, "decision_id": sid("bh", asset, pf["created_at"] if "created_at" in pf else "start"),
                      "strategy": "buy_hold", "event_id": None, "stop": 0.0, "target": float("inf"),
                      "expiry": now + timedelta(days=3650), "reason": "buy and hold benchmark"}
            pos, why = broker.open_position(pf, intent, qty, snap, self.live[asset], now, self.cfg)
            if pos:
                pos["target"] = 1e18
                pf["positions"][asset] = pos
                pf["cash"] -= pos["entry_fee"]
                pf["fees"] += pos["entry_fee"]
                pf["slippage"] += pos["entry_slip_cost"]
                self.ledger.add({"type": "open", "id": sid("open", pos["id"]), **pos}, now)
            else:
                self.health["warnings"].append(f"buy and hold {asset}: {why}")

    # ------------------------------------------------------------------------------------------------------
    def _round_qty(self, qty, snap):
        step = snap.get("qty_step") or 0
        if step:
            qty = math.floor(qty / step + 1e-9) * step
        return max(qty, 0.0)

    def _risk_size(self, pf, intent, snap, now):
        """(qty, None) or (0, reason). Never exceeds equity, exposure or position limits."""
        r = self.cfg["risk"]
        mids = {a: s["mid"] for a, s in self.snaps.items()}
        eq = equity_of(pf, mids)
        if eq <= 0:
            return 0, "portfolio equity is zero"
        if pf["halted_day"] == now.strftime("%Y-%m-%d"):
            return 0, f"daily loss stop hit ({r['daily_loss_stop']:.0%}); no new trades today"
        if snap["asset"] in pf["positions"]:
            return 0, "already holding this asset"
        if len(pf["positions"]) >= r["max_open_positions"]:
            return 0, f"already {len(pf['positions'])} open positions (limit {r['max_open_positions']})"
        price = snap["ask"] if intent["side"] > 0 else snap["bid"]
        stop_dist = price * intent["stop_pct"] / 100
        if stop_dist <= 0:
            return 0, "invalid stop distance"
        qty_risk = eq * r["risk_per_trade"] / stop_dist
        open_notional = sum(p["qty"] * mids.get(a, p["entry_mid"]) for a, p in pf["positions"].items())
        cap_pos = eq * r["max_position_fraction"]
        cap_gross = eq * r["max_gross_exposure"] - open_notional
        fee_buffer = 1 - 2 * snap["taker_fee"] - 0.002
        notional = min(qty_risk * price, cap_pos, cap_gross * fee_buffer)
        if notional <= 0:
            return 0, "no exposure left within the limits"
        qty = self._round_qty(notional / price, snap)
        if qty <= 0:
            return 0, "size rounds down to zero at the exchange's quantity step"
        return qty, None

    def _enter(self, pf, intent, snap, now, record):
        qty, why = self._risk_size(pf, intent, snap, now)
        if not qty:
            record.update(action="rejected", reason=f"risk check: {why}")
            return None
        lv = self.live[snap["asset"]]
        intent = dict(intent, decision_id=record["id"])
        pos, why = broker.open_position(pf, {**intent, "stop": 0, "target": 0}, qty, snap, lv, now, self.cfg)
        if not pos:
            record.update(action="rejected", reason=f"fill: {why}")
            return None
        side, fill = pos["side"], pos["entry_price"]
        pos["target"] = fill * (1 + side * intent["target_pct"] / 100)
        pos["stop"] = fill * (1 - side * intent["stop_pct"] / 100)
        pf["positions"][snap["asset"]] = pos
        pf["cash"] -= pos["entry_fee"]
        pf["fees"] += pos["entry_fee"]
        pf["slippage"] += pos["entry_slip_cost"]
        record.update(action="open", position_id=pos["id"], qty=qty, fill=fill, stop=pos["stop"],
                      target=pos["target"], expiry=pos["expiry"], notional=qty * fill)
        if is_main(pf):
            self.ledger.add({"type": "open", "id": sid("open", pos["id"]), **pos}, now)
        return pos

    def _record_decision(self, pf, event_id, stage, now, **kw):
        rec = {"type": "decision", "id": sid("dec", pf["id"], event_id, stage), "portfolio": pf["id"],
               "kind": pf["kind"], "control": bool(pf.get("control")), "event_id": event_id, "stage": stage,
               "time": iso(now), **kw}
        return rec

    def _apply_result(self, pf, res, sig_event, snap, now, rec):
        if res["kind"] == "intent":
            rec.update(strategy=res["strategy"], reason=res["reason"])
            self._enter(pf, res, snap, now, rec)
        elif res["kind"] == "watch":
            pf["watches"][sig_event] = {**res, "decision_id": rec["id"], "opened": iso(now)}
            rec.update(action="watch", strategy=res["strategy"], reason=res["reason"])
        else:
            rec.update(action="none", reason=res["reason"])

    def _watches(self, pf, now):
        for ev_id in list(pf["watches"]):
            w = pf["watches"][ev_id]
            asset = w["sig"]["asset"]
            snap = self.snaps.get(asset)
            if not snap:
                continue
            res = REGISTRY[w["strategy"]].on_watch(w, snap, now, self.cfg)
            if res is None:
                continue
            pf["watches"].pop(ev_id)
            rec = self._record_decision(pf, ev_id, "watch-" + w["strategy"], now, strategy=w["strategy"],
                                        snapshot_id=snap["id"])
            self._apply_result(pf, res, ev_id, snap, now, rec)
            self.ledger.add(rec, now)

    def _new_signals(self, state, now):
        cfg = self.cfg
        try:
            events = self.events_loader()
        except (OSError, ValueError) as e:
            self.health["errors"].append(f"could not read MINT events: {e}")
            return
        for sig in sigmod.signals(events, now):
            ev_id = sig["event_id"]
            rec_state = state["signals"].get(ev_id)
            if rec_state and rec_state["status"] != "pending":
                continue
            if sig["age_min"] > 24 * 60:
                continue                                    # long before this engine existed or ran: not a live signal
            ok, why = sigmod.eligibility(sig, cfg)
            if not ok and sig["state"] not in cfg["eligibility"]["states"] \
                    and sig["age_min"] <= cfg["eligibility"]["max_signal_age_minutes"]:
                state["signals"][ev_id] = {"status": "pending", "since": iso(now), "reason": why}
                continue                                    # may still become an alert: wait
            base = {"type": "signal", "id": sid("sig", ev_id), "event_id": ev_id, "time": iso(now),
                    "asset": sig["asset"], "direction": sig["direction"], "probability": sig["probability"],
                    "mid_pct": sig["mid_pct"], "window_hours": sig["window_hours"], "made": iso(sig["made"]),
                    "sources": sig["sources"], "factor": sig["factor"], "title": sig["title"],
                    "mint_state": sig["state"], "age_min": sig["age_min"]}
            if not ok:
                state["signals"][ev_id] = {"status": "ineligible", "time": iso(now), "reason": why}
                self.ledger.add({**base, "eligible": False, "reason": why,
                                 "decision": "no trade (all portfolios): " + why}, now)
                continue
            snap = self.snaps.get(sig["asset"])
            if not snap:
                why = "market data unavailable at decision time"
                state["signals"][ev_id] = {"status": "decided", "time": iso(now), "reason": why}
                self.ledger.add({**base, "eligible": True, "reason": why, "decision": "no trade (all portfolios): " + why}, now)
                continue
            feats = features(sig, snap, self.live[sig["asset"]], cfg, cfg["start_capital"] * 0.25)
            self.ledger.add({"type": "snapshot", "id": snap["id"], **snap}, now)
            self.ledger.add({**base, "eligible": True, "features": feats, "snapshot_id": snap["id"]}, now)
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
                self.ledger.add(rec, now)
                pf["decided"] = (pf["decided"] + [ev_id])[-100:]     # extra guard; state["signals"] is the main one
        # forget old pending/decided signal keys (they can never be live again)
        cutoff = now - timedelta(days=3)
        state["signals"] = {k: v for k, v in state["signals"].items()
                            if parse_time(v.get("time") or v.get("since")) > cutoff}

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
