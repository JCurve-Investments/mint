"""PRICEGUARD 2: the smallest guard between price sources and a trend rule. Standard library only. Places no orders, opens no file and no connection.
What changed from version 1 (safe/guard): agreement of two sources that jumped together is never believed by waiting while a third contradicts them.

    g = Guard(kind="level", stamped=True, age=600)     # Bitcoin, dollars; slots and stamps in the same unit (here seconds)
    g = Guard(kind="move", stamped=True, age=600)      # gold: future, fund and token have different units, so moves are compared
    r = g.update(slot, {"A": (price, stamp), "B": (price, stamp), "C": None})
    r.ok False: keep the holding, place no order.  r.price: price to use (last good one while ok is False).  r.alarms: texts for a person.  r.notes: not alarms
    g.confirm(slot, ["A", "B"], "name")                # a person says who is right in this slot; the only way out of a stop besides the third source
    g.repair({slot: answers, ...})                     # at every run: what the sources say NOW about the last 40 slots; the history is judged again from there
    g.series()                                         # feed this, and only this, to signal, volatility and brake
    text = g.dumps(); g.loads(text)                    # memory across restarts
    Guard(passive=True, write=print)                   # alarm only: update returns None, writes one line per alarm, never raises

Rules, in order: 1 an answer counts if it is a positive finite number, carries a stamp no further than `age` from the slot (stamped=True), differs from this source's answer before, and
the source did not stand still (under `still` in each of `freeze` slots). 2 Two answers within `limit` of the middle are needed. 3 No memory: all three must agree. 4 Two agree after a common
jump over `jump` and the third has moved less than half as far: STOP until that third source agrees with another one, or a person confirms. 5 The same jump with the third silent: stop,
believed when both still agree `wait` slots later, but if the third then comes back and contradicts: stop as in 4."""
import json
from bisect import bisect_left, insort
from math import isfinite
from numbers import Real
from statistics import median
class Result:
    def __init__(s, ok, price, alarms, notes=()): s.ok, s.price, s.alarms, s.notes = ok, price, alarms, list(notes)
class Guard:
    def __init__(s, kind="level", limit=.02, jump=.05, wait=4, still=1e-4, freeze=3, stamped=False, age=0, passive=False, write=None):
        s.kind, s.limit, s.jump, s.wait, s.still, s.freeze, s.stamped, s.age, s.passive, s.write = kind, limit, jump, wait, still, freeze, stamped, age, passive, write
        s.slots, s.raw, s.good, s.trust, s.state, s.word, s.log = [], {}, {}, {}, {}, {}, []     # state per slot: [dissenters, slots waited, provisional]
    # ---- answers
    def _clean(s, slot, q):
        o, al = {}, []
        for n, a in q.items():
            p, t = a if isinstance(a, (tuple, list)) and len(a) == 2 else (a, None)
            if isinstance(p, bool) or not isinstance(p, Real) or not isfinite(p) or p <= 0: o[n] = None; al.append(f"{n}: no answer"); continue
            if s.stamped or t is not None:
                try: late = t is None or abs(t - slot) > s.age
                except TypeError: late = True
                if late: o[n] = None; al.append(f"{n}: time stamp {t} does not belong to the slot"); continue
            o[n] = float(p)
        return o, al
    def _before(s, slot): return s.slots[:bisect_left(s.slots, slot)]
    def _base(s, n, k, before):
        """what source n would have shown at the last good slot k, from its own last trusted answer"""
        a = s.raw[k].get(n)
        if a and (n in s.trust[k] or s.kind == "level"): return a
        for t in reversed(before[-60:]):
            if t in s.good and n in s.trust[t] and s.raw[t].get(n): return s.raw[t][n] * s.good[k] / s.good[t]
    # ---- one slot, judged from what lies before it; changes nothing
    def _judge(s, slot):
        q = s.raw[slot]; bf = s._before(slot); k = next((t for t in reversed(bf) if t in s.good), None); last = s.good.get(k); dis, waited, prov = s.state[bf[-1]] if bf else ([], 0, False); al, v = [], {}
        for n, p in q.items():
            if p is None: continue
            h = [s.raw[t].get(n) for t in bf[-s.freeze:]]
            if h and h[-1] == p: al.append(f"{n}: unchanged"); continue
            if len(h) == s.freeze and all(h) and all(abs(b / a - 1) < s.still for a, b in zip(h, h[1:] + [p])): al.append(f"{n}: standing still"); continue
            v[n] = p
        stop = lambda why, st: (False, last, al + [why], st, [])
        if slot in s.word:
            w = [n for n in s.word[slot][0] if q.get(n)]; m = median(q[n] / (1 if s.kind == "level" or k is None else (s._base(n, k, bf) or q[n]) / last) for n in w) if w else None
            if m: return True, m, al + [f"confirmed by {s.word[slot][1]}: {', '.join(w)}"], [[], 0, False], w
        if k is None:
            if s.kind == "move": return (True, next(iter(v.values())), al, [[], 0, False], list(v)) if len(v) == len(q) >= 3 else stop("no memory: all sources are needed to start", [dis, 0, False])
            m = median(v.values()) if v else 0
            return (True, m, al, [[], 0, False], list(v)) if len(v) == len(q) >= 3 and all(abs(x / m - 1) <= s.limit for x in v.values()) else stop("no memory: all sources must agree to start", [dis, 0, False])
        b = {n: s._base(n, k, bf) for n in v}
        if s.kind == "move":
            for n in [n for n in v if not b[n]]: al.append(f"{n}: no earlier price"); del v[n]
            v = {n: last * p / b[n] for n, p in v.items()}
        if len(v) < 2: return stop("fewer than two sources", [dis, 0, prov])
        m = median(v.values()); near = [n for n, x in v.items() if abs(x / m - 1) <= s.limit]; odd = [n for n in v if n not in near]; al += [f"{n}: {100 * (v[n] / m - 1):+.1f}% from the middle" for n in odd]
        if len(near) < 2: return stop("sources disagree", [dis, 0, prov])
        m = median(v[n] for n in near); go = m / last - 1; own = {n: (v[n] / last if s.kind == "move" else v[n] / b[n] if b[n] else 1.) - 1 for n in odd}
        if dis:
            if not set(dis) & set(near): return stop(f"STOPPED since two sources jumped against {', '.join(dis)}: only that source or a person can release this", [dis, 0, prov])
        elif odd and (prov or abs(go) > s.jump and all(x * go <= 0 or abs(x) < abs(go) / 2 for x in own.values())): return stop(f"STOP: {', '.join(near)} moved {100 * go:+.1f}% together, {', '.join(odd)} did not", [odd, 0, prov])
        elif len(near) < 3 and not odd and abs(go) > s.jump:
            if waited < s.wait: return stop(f"{', '.join(near)} moved {100 * go:+.1f}% together and no third source answers: waiting", [[], waited + 1, prov])
            return True, m, al + ["two sources believed after waiting, unconfirmed by a third"], [[], 0, True], near
        return True, m, al, [[], 0, prov and len(near) < 3], near
    def _run(s, slot):
        ok, p, al, st, near = s._judge(slot); s.state[slot] = st; s.trust[slot] = near; s.good.pop(slot, None)
        if ok: s.good[slot] = p
        return ok, p, al
    # ---- live step
    def update(s, slot, q):
        if not s.passive: return s._update(slot, q)
        try: a = s._update(slot, q).alarms
        except Exception as e: a = [f"guard fault: {type(e).__name__}"]
        try:
            if a and s.write: s.write(f"{slot} {s.kind}: " + "; ".join(a))
        except Exception: pass
    def _update(s, slot, q):
        last = s.good[max(s.good)] if s.good else None
        try: old = bool(s.slots) and slot < s.slots[-1]
        except TypeError: return Result(False, last, ["slot of another type refused"])
        if old: return Result(False, last, ["old slot refused"])
        if slot in s.good: return Result(True, s.good[slot], [])                                 # already settled: asking again changes nothing
        r, al = s._clean(slot, q)
        if slot not in s.raw: insort(s.slots, slot)
        s.raw[slot] = r; ok, p, a = s._run(slot); al += a; n = 0
        if not ok:
            for t in reversed(s.slots):
                if t in s.good: break
                n += 1
            if n >= s.wait: al.append(f"NO GOOD PRICE FOR {n} SLOTS: a person must look now")
        if al: s.log.append((slot, tuple(al)))
        x = [f"all sources moved {100 * (p / last - 1):+.1f}%"] if ok and last and abs(p / last - 1) > s.jump and len(s.trust[slot]) > 2 else []
        return Result(ok, p, al, x)
    def confirm(s, slot, names, who):
        """a person has looked elsewhere: these sources are right in this slot"""
        if slot not in s.raw: return Result(False, None, ["unknown slot"])
        s.word[slot] = [list(names), str(who)]; s._again(slot); s.log.append((slot, (f"confirmed by {who}",))); return Result(slot in s.good, s.good.get(slot), [])
    def _again(s, a):
        for t in s.slots[bisect_left(s.slots, a):]: s._run(t)
    # ---- memory repair
    def repair(s, now, tol=.001):
        """returns [(slot, old, new)] of what changed by more than tol"""
        old = dict(s.good)
        for t, q in now.items():
            r, _ = s._clean(t, q)
            if t not in s.raw: insort(s.slots, t); s.raw[t] = {}
            s.raw[t].update({n: p for n, p in r.items() if p is not None or n not in s.raw[t]})
        if not now: return []
        a = min(now); s._again(a); ch = [(t, old.get(t), s.good.get(t)) for t in sorted(set(old) | set(s.good)) if t >= a and (old.get(t) is None or s.good.get(t) is None or abs(s.good[t] / old[t] - 1) > tol)]
        for t, o, n in ch: s.log.append((t, (f"memory repaired: {o} -> {n}",)))
        return ch
    def series(s): return sorted(s.good.items())
    # ---- memory across restarts (slots must be numbers or texts)
    def dumps(s): return json.dumps([[t, s.raw[t], s.good.get(t), s.trust[t], s.state[t], s.word.get(t)] for t in s.slots])
    def loads(s, text):
        s.slots, s.raw, s.good, s.trust, s.state, s.word = [], {}, {}, {}, {}, {}
        for t, r, g, tr, st, w in json.loads(text):
            s.slots.append(t); s.raw[t], s.trust[t], s.state[t] = r, tr, st
            if g is not None: s.good[t] = g
            if w: s.word[t] = w
        return s
