"""A mistake or just a loss? Every logged decision of Best MINT is recomputed; every finished trade gets one word.

A loss is never called a mistake because it is a loss. A mistake is something MINT did that its own rule, prices or costs do not explain.
"""
import datetime as dt
import math
import core as C

UTC = dt.timezone.utc


def when(s): return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def decision_faults(r, prev, own_price=None, own_signal=None):
    """r, prev: rows of FWD-V1's decisions.csv for one book (prev may be None). own_price, own_signal: from our own price record."""
    a = "gold" if r["book"] == "gold" else "btc"
    s, F = C.SPEC[a], []
    f = lambda k, d=r: float(d[k] or 0)      # noqa: E731
    if (when(r["logged_utc"]) - when(r["decision_utc"])).total_seconds() > 3600: F.append("late decision")
    if prev:
        step = (when(r["decision_utc"]) - when(prev["decision_utc"])).total_seconds() / 3600
        if step > 24: F.append("missed decision")
    if own_price and abs(f("price") / own_price - 1) > .005: F.append("wrong price")
    if own_signal is not None and int(f("signal")) != int(own_signal): F.append("wrong signal")
    held = f("held_weight", prev) if prev else 0.
    fresh = r["reason"] != "no new session"
    want = min(f("signal") * min(s["target"] / (f("volatility") * math.sqrt(s["ppy"])), 1) * (.5 if f("book_equity") < C.BRAKE * f("book_peak") else 1), C.CAP)
    new = (want if abs(want - held) > C.BAND or (want == 0 and held > 0) else held) if fresh else held
    if abs(new - f("held_weight")) > 1e-3: F.append("wrong size")
    if abs(f("held_weight") - held) > 1e-9 and f("cost_actual") > 2 * f("cost_modelled") + .0005: F.append("costly fill")
    return F


def trades(rows, own):
    """Finished trades of one book. rows: its decisions in time order. own: {decision_utc: (our own price, our own trend signal or None)}, may be empty."""
    out, cur, prev = [], None, None
    for r in rows:
        F = decision_faults(r, prev, *own.get(r["decision_utc"], (None, None)))
        h, was = float(r["held_weight"]), float(prev["held_weight"]) if prev else 0.
        if h > 0 and was == 0:
            cur = dict(book=r["book"], start=r["decision_utc"], equity=float(r["book_equity"]), vol=float(r["volatility"]), cost=0., faults=[], peak=h)
        if cur:
            cur["faults"] += F; cur["cost"] += float(r["cost_actual"] or 0); cur["peak"] = max(cur["peak"], h)
            if h == 0:
                days = max((when(r["decision_utc"]) - when(cur["start"])).days, 1)
                gain = float(r["book_equity"]) / cur["equity"] - 1 - cur["cost"]
                usual = 3 * cur["vol"] * math.sqrt(days) * cur["peak"]
                kind = "mistake" if cur["faults"] else "profit" if gain > 0 else "ordinary loss" if gain >= -usual else "unusually large loss"
                out.append(dict(book=cur["book"], start=cur["start"], end=r["decision_utc"], result=round(100 * gain, 3), word=kind, faults=sorted(set(cur["faults"])))); cur = None
        elif F:
            out.append(dict(book=r["book"], start=r["decision_utc"], end=r["decision_utc"], result=0., word="mistake", faults=sorted(set(F))))
        prev = r
    return out
