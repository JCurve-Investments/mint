"""Verifier: MIX and REF under Coinbase holes, lags and bad answers; every saved mark compared with an independent answer (last trade before the mark)."""
import sys; sys.path.insert(0, "/home/user/mint/research/engineer/review/verify")
from clean_verify import *
import pickle
def truncated(w, up):
    import csv
    def git(m, *a):
        if a[0] == "fetch":
            if any(g in a[-1] for g in w.gone): raise m.Late("gone")
            return ""
        t = open(f"{up.dir}/" + a[1].split(":")[0].split("/")[-1] + "/" + a[1].split(":", 1)[1], newline="").read(); now = Clock.t
        if a[1].endswith(".csv"):
            L = t.splitlines(True); n = "decision_utc" in L[0]; i = L[0].strip().split(",").index("decision_utc" if n else "day"); lim = now.strftime("%Y-%m-%dT%H:%M:%SZ") if n else str(now.date()); t = L[0] + "".join(l for l in L[1:] if l.split(",")[i] < lim)
        return t
    w.git = git; w.frozen_up = None
def play(up, name, f, end, kinds=("mix",), v="new", at_run=None):
    w = variant(up, v); truncated(w, up); w.faults.append(f); d = at(2027, 1, 2, 12); n = [0]; w.faults.append(lambda k, i, x: (n.__setitem__(0, n[0] + (k == "coin1h")), x)[1])
    most = 0
    while d < end:
        if at_run: at_run(w, d)
        n[0] = 0; w.go(d, d + HOUR, ups=False, refs="ref" in kinds, mixs="mix" in kinds); most = max(most, n[0]) if d > at(2027, 1, 2, 12) else 0; d += DAY
    w.most = most; return w
def candles_true(up, f):
    """independent table: hour end -> price, with holes"""
    x = up.faults[0]("coin1h", {}, [[int((W.T0 + HOUR * i).timestamp()), 0, 0, 0, W.COIN[i + 1], 1.] for i in range(24 * 520)]); return {c[0] + 3600: c[4] for c in f("coin1h", dict(now=at(2030, 1, 1)), x)}
def hole(*spans):
    z = [(int(a.timestamp()), int((a + HOUR * h).timestamp())) for a, h in spans]; return lambda k, i, x: [c for c in x if not any(a <= c[0] < b for a, b in z)] if k == "coin1h" else x
def audit(w, up, f):
    import csv
    C = candles_true(up, f); bad = []; ks = sorted(C); n = h = 0
    import bisect
    for r in csv.DictReader(open(f"{w.dir}/{MIX}/log/inputs.csv", newline="")):
        if r["kind"] not in ("cb", "ny"): continue
        t = T.datetime.strptime(r["key"], "%Y-%m-%dT%H").replace(tzinfo=UTC) if r["kind"] == "cb" else T.datetime.combine(day(r["key"]), T.time(int(r["sym"])), NY).astimezone(UTC); s = int(t.timestamp()); q = ks[bisect.bisect_right(ks, s) - 1]; n += 1
        want = s - q > 6 * 3600; h += want
        if abs(float(r["value"]) - C[q]) > 1e-9 or want != ("hole" in r["extra"]) or s - q > 48 * 3600: bad.append((r["kind"], r["key"], r["sym"], r["extra"], (s - q) // 3600))
    return n, h, bad
if __name__ == "__main__":
    p = "/tmp/eng_verify/up"; market(1); up = World(name="up"); up.faults = [quietfaults(1)]; up.go(at(2026, 12, 23, 12), at(2027, 3, 21), refs=False, mixs=False); print("upstream ready", flush=True)
    A, B = at(2027, 1, 14, 12), at(2027, 3, 20, 12)
    S = {"early: 10 h on 31 Dec only": (hole((at(2026, 12, 31, 5), 10)), A), "early: 10 h across midnight 1 Jan": (hole((at(2026, 12, 31, 19), 10)), A),
         "TWO holes, 31 Dec 07-17 and 1 Jan 20 - 2 Jan 08": (hole((at(2026, 12, 31, 7), 10), (at(2027, 1, 1, 20), 12)), A), "TWO holes, 31 Dec 07-17 and 2 Jan 14 - 3 Jan 01": (hole((at(2026, 12, 31, 7), 10), (at(2027, 1, 2, 14), 11)), A),
         "clock change 13-14 March 20 h": (hole((at(2027, 3, 13, 14), 20)), B), "clock change 14 March 12 h over 15, 16 NY": (hole((at(2027, 3, 14, 11), 12)), B),
         "47 h": (hole((at(2027, 1, 5, 3), 47)), A), "60 h": (hole((at(2027, 1, 5, 3), 60)), A), "three holes in a row": (hole((at(2027, 1, 5, 3), 9), (at(2027, 1, 5, 14), 12), (at(2027, 1, 6, 5), 30)), A)}
    for i in range(6):
        r = random.Random(50 + i); S[f"random {i}"] = (hole(*[(at(2027, 1, 3) + HOUR * r.randrange(24 * 72), r.randrange(5, 40)) for _ in range(5)]), B)
    for n, (f, e) in S.items():
        w = play(up, n, f, e); o = [x for x in w.said if x[2] != "ok"]; c = play(up, n, f, e, v="old"); print(n, "| last day new", (w.rows("mix") or [dict(day=None)])[-1]["day"], "old", (c.rows("mix") or [dict(day=None)])[-1]["day"], "| checked, holes, wrong", audit(w, up, f), "| most requests a run", w.most, "| not ok", o[:1], len(o), "| notes", sorted(set(w.notes("mix", "CORE").items()))[:4], flush=True); w.close(); c.close()
    # newest hours late by 0 to 11 hours, changing daily: same rows as a clean run?
    base = play(up, "b", lambda k, i, x: x, B)
    def lag(k, i, x):
        h = random.Random(i["now"].date().toordinal()).randrange(12); return [c for c in x if c[0] + 3600 <= i["now"].timestamp() - 3600 * h] if k == "coin1h" else x
    w = play(up, "lag", lag, B); n = len(w.rows("mix")); print("lag up to 11 h: rows equal", bare(w, "mix") == bare(base, "mix")[:n], n, len(base.rows("mix")), {x[2] for x in w.said})
    # bad answers on days 6 to 8 January, all day
    G = lambda g: (lambda k, i, x: g(x) if k == "coin1h" and at(2027, 1, 6) <= i["now"] < at(2027, 1, 9) else x)
    nul = lambda k, i, x: [c[:4] + [None, 5.] if c[0] == int(at(2027, 1, 6, 9).timestamp()) else c for c in x] if k == "coin1h" else x
    for n, f in {"error text, HTTP 200, 3 days": G(lambda x: dict(message="Internal error")), "empty list 3 days": G(lambda x: []), "null 3 days": G(lambda x: None), "one empty price for ever": nul, "one zero price": lambda k, i, x: [c[:4] + [0, 5.] if c[0] == int(at(2027, 1, 6, 9).timestamp()) else c for c in x] if k == "coin1h" else x}.items():
        w = play(up, n, f, A, ("mix", "ref")); m, q = bare(w, "mix"), w.rows("ref"); print(n, "| MIX last", m[-1]["day"], m == bare(base, "mix")[:len(m)], "REF last", q[-1]["day"], [x[1:] for x in w.said if x[2] != "ok" or x[0][:10] == "2027-01-07"][:3], "notes", sorted(set(w.notes("ref", "refined").items())), flush=True)
    # Kraken: every odd answer with HTTP 200, from 6 January for good
    for n, z in {"error text": dict(error="x", result="error"), "list": ["x"], "null": None, "word": "x", "nulls inside": dict(candles=None, rates=None)}.items():
        w = play(up, n, lambda k, i, x: z if k in ("mark", "funding") and i["now"] >= at(2027, 1, 6) else x, A, ("ref",)); q = w.rows("ref"); print("Kraken", n, q[-1]["day"], {x[2] for x in w.said}, list(w.notes("ref", "refined").items())[:1], w.run("ref", A, "verify"), flush=True)
    for n, z in {"429": __import__("urllib.error").error.HTTPError("u", 429, "", {}, None), "text": dict(chart=dict(result=None, error="x")), "empty": dict(chart=dict(result=[dict(timestamp=[], indicators=dict(quote=[dict(close=[])]))]))}.items():
        w = play(up, n, lambda k, i, x: z if k == "yahoo:^IRX" and i["now"] >= at(2027, 1, 6) else x, A, ("ref",)); q = w.rows("ref"); print("T-bills", n, q[-1]["day"], {x[2] for x in w.said}, list(w.notes("ref", "refined").items())[:1], flush=True)
    # SHRIX x3 / IBIT x3, V1 branch gone, missed decisions
    for y in ("SHRIX", "IBIT"):
        def f(k, i, x, y=y):
            if k == "yahoo:" + y:
                q = x["chart"]["result"][0]; q["indicators"]["quote"][0]["close"] = [c * (3 if t >= at(2027, 1, 7).timestamp() else 1) for t, c in zip(q["timestamp"], q["indicators"]["quote"][0]["close"])]
            return x
        w = play(up, y, f, at(2027, 1, 24, 12)); M = w.program("mix"); print(y, "x3:", w.notes("mix", "CORE"), "counted", sum(map(M.counted, [r for r in w.rows("mix") if r["book"] == "Best MINT"])), {x[2] for x in w.said})
    w = play(up, "gone", lambda k, i, x: x, at(2027, 1, 26, 12), at_run=lambda w, d: w.gone.add("1hg7pr") if d >= at(2027, 1, 8) else None); N = w.notes("mix", "Best MINT"); print("FWD-V1 gone from 8 Jan:", w.rows("mix")[-1]["day"], list(N.items())[:2], len(N), {x[2] for x in w.said}, max(abs(float(a["equity"]) - float(b["equity"])) for a, b in zip(w.rows("mix"), base.rows("mix"))))
