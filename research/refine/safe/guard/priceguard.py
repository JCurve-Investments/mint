"""PRICEGUARD: the smallest guard between price sources and a trend rule. Standard library only. It places no orders and opens no connection.

Why: a false price costs little on the day; it does harm because it stays in the volatility memory for months. So
  1. decide on the MIDDLE of three sources; 2. say so when a source is off; 3. do not trade when the sources cannot settle it;
  4. never store a volatility or an index: compute both, at every decision, from a price history that is itself checked again.

Use at every decision time `slot`:
    g = Guard(kind="level")                       # Bitcoin: all sources quote the same thing in dollars
    g = Guard(kind="move")                        # gold: future, fund and token have different units, so daily moves are compared
    r = g.update(slot, {"A": price, "B": price, "C": price})      # None = no answer, too old, or no session
    r.ok      False: keep the present holding, place no order
    r.price   price to use (last good one while ok is False)
    r.alarms  list of texts for a person
    g.repair({slot: {"A":..,"B":..,"C":..}, ...}) # at every run, with what the sources say NOW about the last 40 slots or more
    g.series()                                    # repaired history [(slot, price)]; feed this, and only this, to signal, volatility and brake
Source rules: three different companies; at least two of them quote real dollars, not a dollar token; the caller passes None
for any answer whose own time stamp is not the slot asked for (this catches a clock that runs late)."""
from statistics import median
class Result:
    def __init__(s, ok, price, alarms): s.ok, s.price, s.alarms = ok, price, alarms
class Guard:
    def __init__(s, kind="level", limit=.02, stale=1, wait=4, jump=.05, log=None):
        """limit: largest gap from the middle; stale: unchanged for this many slots in a row = no answer; wait: slots without a good price before a person must act;
        jump: when the sources are split and the majority moved by more than this while the odd one did not, nobody is believed for up to `wait` slots"""
        s.kind, s.limit, s.stale, s.wait, s.jump = kind, limit, stale, wait, jump; s.raw, s.good, s.missed, s.log = {}, {}, 0, log if log is not None else []
    # ---- one slot, no memory changed
    def _prev(s, d, slot): k = [t for t in d if t < slot]; return max(k) if k else None
    def _judge(s, slot, q, last_slot, last_price):
        """q: answers. returns ok, price, alarms"""
        al, v = [], {}
        for n, p in q.items():
            if p is None or not isinstance(p, (int, float)) or not p > 0 or p == float("inf"): al.append(f"{n}: no answer"); continue
            h = []; t = slot
            for _ in range(s.stale):
                t = s._prev(s.raw, t)
                if t is None: break
                h.append(s.raw[t].get(n))
            if len(h) == s.stale and all(x == p for x in h): al.append(f"{n}: unchanged"); continue
            if s.kind == "move":
                if last_slot is None: v[n] = 1.; continue
                b = s.raw.get(last_slot, {}).get(n)
                if not b or b <= 0: al.append(f"{n}: no earlier price"); continue
                v[n] = p / b
            else: v[n] = p
        if s.kind == "move" and last_slot is None:                                          # the first slot only sets the scale
            f = next((p for p in q.values() if p), None); return bool(f), f, al
        if len(v) < 2: return False, last_price, al + ["fewer than two sources"]
        m = median(v.values()); near = {n: x for n, x in v.items() if abs(x / m - 1) <= s.limit}
        for n in v:
            if n not in near: al.append(f"{n}: {100 * (v[n] / m - 1):+.1f}% from the middle")
        if len(near) < 2: return False, last_price, al + ["sources disagree"]
        m = median(near.values())
        if len(near) < len(v) and last_slot is not None and s.missed < s.wait:              # a split vote: who has moved, each against its own last good slot?
            own = {n: (v[n] if s.kind == "move" else p / b) - 1 for n, p in q.items() if n in v for b in [s.raw.get(last_slot, {}).get(n)] if b}
            maj = [own[n] for n in near if n in own]; odd = [own[n] for n in v if n not in near and n in own]
            if maj and odd and abs(median(maj)) > s.jump and all(o * median(maj) <= 0 or abs(o) < abs(median(maj)) / 2 for o in odd): return False, last_price, al + ["split sources: the majority jumped, the odd one did not"]
        return True, (m if s.kind == "level" else last_price * m), al
    # ---- live step
    def update(s, slot, q):
        k = s._prev(s.good, slot); ok, p, al = s._judge(slot, q, k, s.good.get(k)); s.raw[slot] = dict(q)
        if ok: s.good[slot] = p; s.missed = 0
        else:
            s.missed += 1
            if s.missed >= s.wait: al.append(f"NO GOOD PRICE FOR {s.missed} SLOTS: a person must look now")
        if al: s.log.append((slot, tuple(al)))
        return Result(ok, p, al)
    # ---- memory repair
    def repair(s, now, tol=.001):
        """now: what the sources say today about past slots. History is rebuilt; returns [(slot, old, new)] of what changed by more than tol."""
        old = dict(s.good)
        for t, q in now.items():
            r = s.raw.setdefault(t, {})
            for n, p in q.items():
                if p is not None: r[n] = p
        if not now: return []
        a = min(now); s.good = {t: p for t, p in s.good.items() if t < a}
        for t in sorted(x for x in s.raw if x >= a):
            k = s._prev(s.good, t); ok, p, _ = s._judge(t, s.raw[t], k, s.good.get(k))
            if ok: s.good[t] = p
        ch = [(t, old.get(t), s.good.get(t)) for t in sorted(set(old) | set(s.good)) if t >= a and (old.get(t) is None or s.good.get(t) is None or abs(s.good[t] / old[t] - 1) > tol)]
        for t, o, n in ch: s.log.append((t, (f"memory repaired: {o} -> {n}",)))
        return ch
    def series(s): return sorted(s.good.items())
