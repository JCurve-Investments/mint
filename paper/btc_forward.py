"""Bitcoin forward paper test: two independent $10,000 portfolios plus a cost-matched benchmark.

  BC  carry      long BTC spot + short PF_XBTUSD perpetual of the same quantity; earns real Kraken funding.
  BM  momentum   1-month time-series momentum, long or flat, volatility-targeted to 40%/yr, on PF_XBTUSD.
  BV  benchmark  the same volatility-targeted long position as BM without the momentum filter (same costs).
  Buy-and-hold BTC from launch is tracked as a fourth line.

PAPER ONLY: no account, no keys, no order is ever sent. Public Kraken Futures data only.
The rules are frozen in paper/FORWARD_BTC_PREREG.md. RULES below is hashed at launch; if it is changed later
the portfolios stop and say so instead of silently trading new rules.
"""
import hashlib
import json
import math
import random
import time
from datetime import datetime, timedelta, timezone

from .broker import market_fill
from .util import DataError, iso, parse_time, read_json, utcnow, write_json_atomic

SYM = "PF_XBTUSD"
BASE = "https://futures.kraken.com"
START = 10000.0

RULES = {
    "version": "BTC-FWD-1",
    "symbol": SYM,
    "decision_clock": "first engine run after 00:00 UTC, using only days completed before it",
    "carry": {
        "signal": "mean Kraken PF_XBTUSD relative funding over the last 7 days of completed periods, annualised",
        "enter_above": 0.05, "stay_above": 0.0, "min_coverage": 0.8,
        "spot_fraction": 0.75, "collateral_fraction": 0.25,
        "rebalance_below": 0.20, "rebalance_above": 0.50, "maintenance_margin": 0.01,
        "liquidation_penalty": 0.005,
        "spot_taker_fee": 0.0040, "spot_slippage": 0.0005,
        "spot_price": "ESTIMATE: Kraken spot index +/- slippage; no real spot order book is used",
        "wallets": "separate spot and futures wallets; margin counts the futures wallet only, never unrealised spot gains",
        "transfer_delay_minutes": 60, "min_transfer": 25.0, "resize_band": 0.10,
        "margin_response": "below 20%: close part of both legs at once so the futures wallet alone covers 1/3 of the "
                           "short; above 50%: transfer the excess to the spot wallet (arrives after the delay); "
                           "daily: resize both legs toward 75% of equity using money already in each wallet, then "
                           "start transfers toward a futures wallet of 1/3 of the target short",
    },
    "momentum": {
        "lookback_days": 30, "vol_halflife_days": 20, "vol_target": 0.40, "cap": 1.0, "band": 0.10,
        "periods_per_year": 365, "history_days": 200, "price": "Kraken PF_XBTUSD spot index daily close",
    },
    "perp_costs": "order-book walk + taker fee + extra slippage + execution delay from paper/config.json",
    "funding": "accrued continuously from Kraken's published hourly rates; longs pay positive funding, shorts receive it",
}


LIMITS = [
    "Spot prices are ESTIMATES: Kraken spot index plus or minus 0.05%, not fills on a real spot order book.",
    "Not modelled: exchange or counterparty failure (Kraken insolvency, hacks, funds frozen on the exchange), "
    "auto-deleveraging, changes to Kraken's margin or funding rules, and tax.",
    "Wallet transfers between spot and futures are assumed to take 60 minutes; Kraken does not guarantee a time.",
    "Funding for each period is valued at the mark price of the run that settles it (runs are about 5 minutes apart).",
]


def rules_hash():
    return hashlib.sha256(json.dumps(RULES, sort_keys=True).encode()).hexdigest()[:16]


# ---------------------------------------------------------------------------------------------- data -----------
def index_daily(venue, end, days):
    """Completed daily closes of the Kraken spot index [(day, close)] with day < end's date."""
    end_day = end.replace(hour=0, minute=0, second=0, microsecond=0)
    frm = int((end_day - timedelta(days=days + 2)).timestamp())
    d = venue.get(f"{BASE}/api/charts/v1/spot/{SYM}/1d?from={frm}&to={int(end_day.timestamp())}")
    out = {}
    for c in d.get("candles") or []:
        t = datetime.fromtimestamp(int(c["time"]) / 1000, timezone.utc)
        cl = float(c["close"])
        if t < end_day and cl > 0:                       # a candle stamped today is still forming: never used
            out[t] = cl
    return sorted(out.items())


def carry_signal(rates, interval_h, day_start):
    """Annualised mean relative funding over the 7 days before day_start, completed periods only."""
    lo = day_start - timedelta(days=7)
    h = timedelta(hours=interval_h)
    xs = [r for t, r in rates if lo <= t and t + h <= day_start]
    need = 7 * 24 / interval_h
    if len(xs) < RULES["carry"]["min_coverage"] * need:
        return None, len(xs)
    return sum(xs) / len(xs) * (8760 / interval_h), len(xs)


def momentum_weight(closes, use_filter=True):
    m = RULES["momentum"]
    px = [c for _, c in closes]
    k = m["lookback_days"]
    if len(px) < max(k + 1, 60):
        return None, {}
    lam = 0.5 ** (1 / m["vol_halflife_days"])
    v = None
    for a, b in zip(px[:-1], px[1:]):
        r = b / a - 1
        v = r * r if v is None else lam * v + (1 - lam) * r * r
    vol = math.sqrt(v * m["periods_per_year"])
    mom = px[-1] / px[-1 - k] - 1
    scale = min(m["cap"], m["vol_target"] / vol) if vol > 0 else 0.0
    w = scale if (mom > 0 or not use_filter) else 0.0
    return w, {"momentum_30d": round(mom, 5), "vol_annual": round(vol, 4), "scale": round(scale, 4)}


# ---------------------------------------------------------------------------------------------- accounting -----
def new_pf(kind, now):
    """'cash' is the futures wallet (collateral). BC also has a spot wallet, pre-funded 75/25 at launch."""
    fut = START * RULES["carry"]["collateral_fraction"] if kind == "BC" else START
    return {"kind": kind, "cash": fut, "spot_cash": START - fut, "transfers": [], "spot_qty": 0.0, "perp_qty": 0.0,
            "perp_ref": None, "weight": 0.0, "in_trade": False, "funding": 0.0, "fees": 0.0, "slippage": 0.0,
            "funding_to": iso(now), "trades": 0, "margin_breaches": 0, "rebalances": 0, "halted": None}


def mtm(pf, mark):
    """Mark the perpetual to market: realise P&L since the last mark into cash (the futures wallet)."""
    if pf["perp_qty"] and pf["perp_ref"]:
        pf["cash"] += pf["perp_qty"] * (mark - pf["perp_ref"])
    pf["perp_ref"] = mark


def equity(pf, mark, index):
    unreal = pf["perp_qty"] * (mark - pf["perp_ref"]) if pf["perp_qty"] and pf["perp_ref"] else 0.0
    pending = sum(t["amount"] for t in pf.get("transfers", []))
    return pf["cash"] + pf.get("spot_cash", 0.0) + pending + pf["spot_qty"] * index + unreal


def margin_ratio(pf, mark):
    """Futures wallet only (after marking to market) / short notional. Spot holdings and transfers in flight do not count."""
    return pf["cash"] / (-pf["perp_qty"] * mark) if pf["perp_qty"] < 0 else None


def start_transfer(pf, amount, to, now):
    src = "spot_cash" if to == "futures" else "cash"
    amount = round(min(amount, pf[src]), 2)
    if amount < RULES["carry"]["min_transfer"]:
        return None
    pf[src] -= amount
    t = {"amount": amount, "to": to, "start": iso(now),
         "arrive": iso(now + timedelta(minutes=RULES["carry"]["transfer_delay_minutes"]))}
    pf["transfers"].append(t)
    return t


def settle_transfers(pf, now):
    done = [t for t in pf.get("transfers", []) if parse_time(t["arrive"]) <= now]
    for t in done:
        pf["cash" if t["to"] == "futures" else "spot_cash"] += t["amount"]
        pf["transfers"].remove(t)
    return done


def accrue(pf, rates, interval_h, now, mark, current_rel):
    """Continuous funding from pf['funding_to'] to now. Rate of the period starting at t applies to [t, t+h)."""
    q = pf["perp_qty"]
    start = parse_time(pf["funding_to"])
    pf["funding_to"] = iso(now)
    if not q or now <= start:
        return 0.0
    h = timedelta(hours=interval_h)
    rate_at = dict(rates)
    t = start.replace(minute=0, second=0, microsecond=0)
    while t + h <= start:
        t += h
    paid = 0.0
    while t < now:
        lo, hi = max(t, start), min(t + h, now)
        rel = rate_at.get(t, current_rel if current_rel is not None else 0.0)
        paid += -q * mark * rel * (hi - lo) / h      # long (q>0) pays positive funding; short receives it
        t += h
    pf["cash"] += paid
    pf["funding"] += paid
    return paid


def trade_perp(pf, dq, book, mark, cfg):
    """Change the perp position by dq contracts at the execution-time book. Returns fill record or raises."""
    side = 1 if dq > 0 else -1
    price, info = market_fill(side, abs(dq), book, cfg)
    if price is None:
        raise DataError(f"perp fill failed: {info}")
    mtm(pf, mark)
    fee = abs(dq) * price * cfg["fees"]["taker"]
    mid = (book["bids"][0][0] + book["asks"][0][0]) / 2
    slip = side * (price - mid) * abs(dq)              # reported cost versus the book mid at execution
    pf["cash"] -= dq * (price - mark) + fee            # P&L: the position is valued at the mark from here on
    pf["perp_qty"] += dq
    pf["fees"] += fee
    pf["slippage"] += slip
    return {"leg": "perp", "qty": round(dq, 6), "price": round(price, 2), "fee": round(fee, 4), "slippage": round(slip, 4)}


def spot_unit_cost(index):
    c = RULES["carry"]
    return index * (1 + c["spot_slippage"]) * (1 + c["spot_taker_fee"])


def trade_spot(pf, dq, index):
    """Spot leg, paid from / into the spot wallet. Price is an ESTIMATE (index +/- slippage), not a real fill."""
    c = RULES["carry"]
    price = index * (1 + (c["spot_slippage"] if dq > 0 else -c["spot_slippage"]))
    fee = abs(dq) * price * c["spot_taker_fee"]
    slip = dq * (price - index)
    if dq > 0 and dq * price + fee > pf["spot_cash"] + 1e-6:
        raise DataError("spot buy larger than the spot wallet")
    pf["spot_cash"] -= dq * price + fee
    pf["spot_qty"] += dq
    pf["fees"] += fee
    pf["slippage"] += slip
    return {"leg": "spot", "qty": round(dq, 6), "price": round(price, 2), "fee": round(fee, 4), "slippage": round(slip, 4),
            "price_estimated": True}


def rnd(q):
    return math.floor(abs(q) * 1e4) / 1e4 * (1 if q >= 0 else -1)   # PF_XBTUSD trades in 0.0001 BTC


# ---------------------------------------------------------------------------------------------- engine ---------
class Forward:
    def __init__(self, cfg, venue, folder, docs, sleep=time.sleep):
        self.cfg, self.venue, self.folder, self.docs, self.sleep = cfg, venue, folder, docs, sleep
        self.state_path, self.ledger_path = folder / "state.json", folder / "ledger.jsonl"

    def log(self, rec):
        self.folder.mkdir(parents=True, exist_ok=True)
        with open(self.ledger_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")

    def book(self):
        self.sleep(self.cfg["execution"]["delay_seconds"])   # decision -> execution delay, as in the main engine
        return self.venue.order_book(SYM)

    def run(self, now=None):
        now = now or utcnow()
        st = read_json(self.state_path)
        if st is None:
            # the first daily decision is at the next 00:00 UTC, never mid-day at launch
            st = {"launched": iso(now), "rules": RULES["version"], "rules_hash": rules_hash(),
                  "last_day": now.strftime("%Y-%m-%d"),
                  "hold": None, "pf": {k: new_pf(k, now) for k in ("BC", "BM", "BV")}, "points": [], "daily": []}
            self.log({"t": iso(now), "type": "launch", "rules": RULES, "rules_hash": rules_hash()})
        if st["rules_hash"] != rules_hash():
            for pf in st["pf"].values():
                pf["halted"] = pf["halted"] or "rules changed after launch: portfolio stopped (frozen pre-registration)"
            write_json_atomic(self.state_path, st)
            self.write_page(st, None, None, now)
            return st
        tk = self.venue.ticker(SYM)
        mark, index = tk["mark"], tk["index"]
        if not mark or not index:
            raise DataError("ticker: no mark or index price")
        rates, ih = self.venue.funding_history(SYM)
        for pf in st["pf"].values():
            if not pf["halted"]:
                for t in settle_transfers(pf, now):
                    self.log({"t": iso(now), "pf": pf["kind"], "type": "transfer_arrived", **t})
                accrue(pf, rates, ih, now, mark, tk["funding_rel_current"])
                self.check_margin(pf, st, now, mark, index)
                mtm(pf, mark)
        if st["hold"] is None:
            c = RULES["carry"]
            px = index * (1 + c["spot_slippage"])
            st["hold"] = {"qty": START / (px * (1 + c["spot_taker_fee"])), "entry": round(px, 2), "t": iso(now)}
        today = now.strftime("%Y-%m-%d")
        if st["last_day"] != today:
            self.daily(st, now, today, rates, ih, mark, index)
        self.point(st, now, mark, index)
        write_json_atomic(self.state_path, st)
        self.write_page(st, mark, index, now)
        return st

    # -- margin of the carry trade, every run --------------------------------------------------------------
    def check_margin(self, pf, st, now, mark, index):
        if pf["kind"] != "BC" or not pf["perp_qty"]:
            return
        c = RULES["carry"]
        q = -pf["perp_qty"]                            # short size
        last = parse_time(st.get("last_run") or iso(now))
        hi = mark
        try:                                           # worst price for the short since the last check
            for cdl in self.venue.candles(SYM, "1h", last.replace(minute=0, second=0, microsecond=0), now):
                hi = max(hi, cdl[2])
        except Exception:
            pass
        fut_at_hi = pf["cash"] + pf["perp_qty"] * (hi - pf["perp_ref"])     # futures wallet only
        if fut_at_hi <= c["maintenance_margin"] * q * hi:
            # liquidated by the exchange: short closed at the worst price with a penalty. A deficit beyond the futures
            # wallet is kept as owed (no insurance-fund bailout assumed). Spot is then sold (estimated price).
            pen = q * hi * (c["liquidation_penalty"] + self.cfg["fees"]["taker"])
            pf["cash"] = fut_at_hi - pen
            pf["fees"] += pen
            pf["perp_qty"], pf["perp_ref"] = 0.0, mark
            fill = trade_spot(pf, -pf["spot_qty"], index)
            pf["in_trade"], pf["margin_breaches"] = False, pf["margin_breaches"] + 1
            pf["halted"] = "margin breach (liquidation): kill criterion met, portfolio stopped"
            self.log({"t": iso(now), "pf": "BC", "type": "liquidation", "price": hi, "futures_wallet_at_worst": round(fut_at_hi, 2),
                      "spot": fill})
            return
        mtm(pf, mark)
        ratio = margin_ratio(pf, mark)
        if ratio < c["rebalance_below"]:
            # emergency: the futures wallet alone must cover 1/3 of the remaining short, so cut both legs now
            keep = rnd(min(q, 3 * pf["cash"] / mark))
            dq = round(q - keep, 4)
            if dq >= 1e-4:
                fills = [trade_perp(pf, dq, self.book(), mark, self.cfg), trade_spot(pf, -min(dq, pf["spot_qty"]), index)]
                pf["rebalances"] += 1
                self.log({"t": iso(now), "pf": "BC", "type": "rebalance", "why": "margin below 20%: both legs reduced",
                          "margin_ratio_before": round(ratio, 4), "margin_ratio_after": margin_ratio(pf, mark), "fills": fills})
        elif ratio > c["rebalance_above"] and not pf["transfers"]:
            t = start_transfer(pf, pf["cash"] - q * mark / 3, "spot", now)
            if t:
                pf["rebalances"] += 1
                self.log({"t": iso(now), "pf": "BC", "type": "rebalance", "why": "margin above 50%: excess sent to the spot wallet",
                          "margin_ratio_before": round(ratio, 4), "margin_ratio_after": margin_ratio(pf, mark), "transfer": t})

    def wallets(self, pf, now, mark, index, rec):
        """Daily, BC only: resize both legs toward 75% of equity with money already in each wallet, then start
        transfers so the futures wallet holds 1/3 of the target short (1/4 of equity when out of the trade)."""
        c = RULES["carry"]
        eq = equity(pf, mark, index)
        q = -pf["perp_qty"]
        target = eq * c["spot_fraction"] / spot_unit_cost(index) if pf["in_trade"] else 0.0
        if pf["in_trade"] and q > 0 and abs(target - q) > c["resize_band"] * target:
            if target > q:
                dq = rnd(min(target - q, pf["spot_cash"] / spot_unit_cost(index), 3 * pf["cash"] / mark - q))
                if dq >= 1e-4:
                    rec.setdefault("fills", []).extend([trade_spot(pf, dq, index), trade_perp(pf, -dq, self.book(), mark, self.cfg)])
            else:
                dq = rnd(q - target)
                if dq >= 1e-4:
                    rec.setdefault("fills", []).extend([trade_perp(pf, dq, self.book(), mark, self.cfg), trade_spot(pf, -dq, index)])
            rec["resized"] = True
        q = -pf["perp_qty"]
        want_fut = max(target, q) * mark / 3 if pf["in_trade"] else eq * c["collateral_fraction"]
        diff = want_fut - pf["cash"] - sum(t["amount"] if t["to"] == "futures" else -t["amount"] for t in pf["transfers"])
        t = None
        if diff > 0:
            t = start_transfer(pf, diff, "futures", now)
        elif diff < 0:
            t = start_transfer(pf, min(-diff, pf["cash"] - q * mark / 3), "spot", now)
        if t:
            rec.setdefault("transfers", []).append(t)

    # -- once a day ------------------------------------------------------------------------------------------
    def daily(self, st, now, today, rates, ih, mark, index):
        day0 = now.replace(hour=0, minute=0, second=0, microsecond=0)
        late = round((now - day0).total_seconds() / 60)
        pfs = st["pf"]
        # carry
        sig, n = carry_signal(rates, ih, day0)
        bc = pfs["BC"]
        if not bc["halted"]:
            c = RULES["carry"]
            want = bc["in_trade"] if sig is None else (sig > c["enter_above"] or (bc["in_trade"] and sig > c["stay_above"]))
            rec = {"t": iso(now), "pf": "BC", "type": "decision", "late_min": late, "funding_7d_annual": sig,
                   "periods": n, "in_trade_before": bc["in_trade"], "in_trade_after": want}
            if sig is None:
                rec["note"] = "not enough funding history: position unchanged"
            if want and not bc["in_trade"]:
                eq = equity(bc, mark, index)
                q = rnd(min(eq * c["spot_fraction"], bc["spot_cash"]) / spot_unit_cost(index))
                q = rnd(min(q, 3 * bc["cash"] / mark))          # the futures wallet must cover 1/3 of the short
                rec["fills"] = [trade_spot(bc, q, index), trade_perp(bc, -q, self.book(), mark, self.cfg)]
                bc["in_trade"], bc["trades"] = True, bc["trades"] + 1
            elif not want and bc["in_trade"]:
                rec["fills"] = [trade_perp(bc, -bc["perp_qty"], self.book(), mark, self.cfg),
                                trade_spot(bc, -bc["spot_qty"], index)]
                bc["in_trade"], bc["trades"] = False, bc["trades"] + 1
            self.wallets(bc, now, mark, index, rec)
            self.log(rec)
        # momentum and its benchmark
        closes = index_daily(self.venue, now, RULES["momentum"]["history_days"])
        for k, filt in (("BM", True), ("BV", False)):
            pf = pfs[k]
            if pf["halted"]:
                continue
            w, info = momentum_weight(closes, filt)
            rec = {"t": iso(now), "pf": k, "type": "decision", "late_min": late, "closes": len(closes),
                   "last_close_day": closes[-1][0].strftime("%Y-%m-%d") if closes else None,
                   "weight_before": pf["weight"], **info}
            if w is None:
                rec["note"] = "not enough price history: position unchanged"
            elif abs(w - pf["weight"]) > RULES["momentum"]["band"] or (w == 0 and pf["weight"] > 0):
                eq = equity(pf, mark, index)
                dq = rnd(w * eq / mark) - pf["perp_qty"]
                if abs(dq) >= 1e-4:
                    rec["fills"] = [trade_perp(pf, dq, self.book(), mark, self.cfg)]
                    pf["trades"] += 1
                pf["weight"] = w
            rec["weight_after"] = pf["weight"]
            self.log(rec)
        st["last_day"] = today
        st["daily"].append({"d": today, "hold": round(st["hold"]["qty"] * index, 2),
                            **{k: round(equity(p, mark, index), 2) for k, p in pfs.items()}})

    def point(self, st, now, mark, index):
        st["last_run"] = iso(now)
        hour = now.strftime("%Y-%m-%dT%H")
        if st["points"] and st["points"][-1]["t"][:13] == hour:
            return
        st["points"].append({"t": iso(now), "hold": round(st["hold"]["qty"] * index, 2),
                             **{k: round(equity(p, mark, index), 2) for k, p in st["pf"].items()}})
        st["points"] = st["points"][-20000:]

    # -- page data ---------------------------------------------------------------------------------------------
    def write_page(self, st, mark, index, now):
        out = {"generated": iso(now), "launched": st["launched"], "rules": RULES, "rules_hash": st["rules_hash"],
               "paper_only": True, "limits": LIMITS, "points": st["points"], "daily": st["daily"][-800:],
               "metrics": metrics(st["daily"]), "portfolios": {}}
        for k, pf in st["pf"].items():
            o = {x: pf[x] for x in ("in_trade", "weight", "trades", "rebalances", "margin_breaches", "halted")}
            o.update({x: round(pf[x], 2) for x in ("funding", "fees", "slippage")})
            if mark:
                o["equity"] = round(equity(pf, mark, index), 2)
                o["perp_qty"], o["spot_qty"] = round(pf["perp_qty"], 6), round(pf["spot_qty"], 6)
                if pf["perp_qty"] < 0:
                    o["margin_ratio"] = round(margin_ratio(pf, mark), 4)
                if k == "BC":
                    o["wallets"] = {"futures": round(pf["cash"], 2), "spot_cash": round(pf["spot_cash"], 2),
                                    "spot_btc_value": round(pf["spot_qty"] * index, 2),
                                    "in_transfer": round(sum(t["amount"] for t in pf["transfers"]), 2)}
            out["portfolios"][k] = o
        if mark:
            out["hold"] = {"equity": round(st["hold"]["qty"] * index, 2), "entry": st["hold"]["entry"]}
        recent = []
        if self.ledger_path.exists():
            for line in self.ledger_path.read_text(encoding="utf-8").splitlines()[-400:]:
                r = json.loads(line)
                if r.get("type") != "launch" and (r.get("fills") or r.get("type") in ("rebalance", "liquidation")):
                    recent.append(r)
        out["events"] = recent[-120:]
        self.docs.mkdir(parents=True, exist_ok=True)
        write_json_atomic(self.docs / "forward.json", out)


# ---------------------------------------------------------------------------------------------- evaluation -----
MIN_DAYS = 30


def _rets(daily, key):
    v = [d[key] for d in daily]
    return [b / a - 1 for a, b in zip(v[:-1], v[1:])]


def metrics(daily):
    """Descriptive only. None means 'not enough data yet', never zero."""
    out = {"days": max(0, len(daily) - 1)}
    if len(daily) - 1 < MIN_DAYS:
        out["note"] = f"statistics appear after {MIN_DAYS} daily observations"
        return out
    hold = _rets(daily, "hold")
    for k in ("BC", "BM", "BV", "hold"):
        r = _rets(daily, k)
        eq, peak, dd = 1.0, 1.0, 0.0
        for x in r:
            eq *= 1 + x
            peak = max(peak, eq)
            dd = min(dd, eq / peak - 1)
        mu = sum(r) / len(r)
        sd = (sum((x - mu) ** 2 for x in r) / (len(r) - 1)) ** 0.5
        m = {"total_pct": round((daily[-1][k] / daily[0][k] - 1) * 100, 2),
             "sharpe": round(mu / sd * 365 ** 0.5, 2) if sd > 0 else None, "maxdd_pct": round(dd * 100, 2)}
        if k != "hold":
            a, b = ols(hold, r)
            m.update({"beta": round(b, 3), "alpha_annual_pct": round(a * 365 * 100, 2)})
        out[k] = m
    return out


def ols(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    vx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / vx if vx > 0 else 0.0
    return my - b * mx, b


def block_bootstrap_alpha(x, y, reps=2000, block=20, seed=7):
    """90% interval of annualised alpha (intercept of y on x), circular block bootstrap."""
    rng, n, vals = random.Random(seed), len(x), []
    for _ in range(reps):
        idx = []
        while len(idx) < n:
            s = rng.randrange(n)
            idx.extend((s + j) % n for j in range(block))
        idx = idx[:n]
        vals.append(ols([x[i] for i in idx], [y[i] for i in idx])[0] * 365)
    vals.sort()
    return vals[int(0.05 * reps)], vals[int(0.95 * reps)]


def evaluate(state_path, tbill_annual=None):
    """Formal verdict per paper/FORWARD_BTC_PREREG.md. tbill_annual: mean 3-month T-bill yield over the window."""
    st = read_json(state_path)
    daily = st["daily"]
    days = len(daily) - 1
    out = {"days": days, "metrics": metrics(daily), "verdict": {}}
    if days < MIN_DAYS:
        return out
    hold = _rets(daily, "hold")
    m = out["metrics"]
    bc = m["BC"]
    ann_bc = (daily[-1]["BC"] / daily[0]["BC"]) ** (365 / days) - 1
    halted = st["pf"]["BC"]["halted"]
    if halted or bc["maxdd_pct"] < -5:
        v = "FAIL (kill criterion)"
    elif days < 182:
        v = "INCONCLUSIVE (under 26 weeks): continue"
    elif tbill_annual is None:
        v = "needs the T-bill hurdle"
    else:
        ok = ann_bc > tbill_annual and (bc["sharpe"] or 0) > 1 and bc["maxdd_pct"] > -5 and not st["pf"]["BC"]["margin_breaches"]
        v = "PASS" if ok else "FAIL"
    out["verdict"]["BC"] = {"annual_return": round(ann_bc, 4), "tbill": tbill_annual, "result": v}
    bm = m["BM"]
    lo, hi = block_bootstrap_alpha(hold, _rets(daily, "BM"))
    if bm["maxdd_pct"] < -45 or st["pf"]["BM"]["halted"]:
        v = "FAIL (kill criterion)"
    elif days < 364:
        v = "INCONCLUSIVE (under 52 weeks): continue"
    else:
        v = "PASS" if lo > 0 and (bm["sharpe"] or -9) > (m["BV"]["sharpe"] or 9) else "FAIL"
    out["verdict"]["BM"] = {"alpha_90ci_annual": [round(lo, 4), round(hi, 4)], "result": v}
    return out


def run(cfg, venue, ledger_dir, docs_dir, sleep=time.sleep):
    """Called once per engine cycle from paper/run.py. Touches only paper/<mode>/forward and forward.json."""
    return Forward(cfg, venue, ledger_dir.parent / "forward", docs_dir, sleep=sleep).run()
