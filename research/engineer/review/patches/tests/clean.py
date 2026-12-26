"""own invented markets: frozen, theirs and final programs on the same upstream logs, 23 Dec 2026 to END, every day and with missed days"""
import sys, os, random, math, shutil, hashlib, json, time
sys.path.insert(0, "/home/user/mint/research/engineer/faults/tests"); os.environ.setdefault("MINT_SCRATCH", "/tmp/eng_revpatch/scratch"); os.makedirs(os.environ["MINT_SCRATCH"], exist_ok=True)
import world as W
from world import *
def market(seed):
    r = random.Random(seed); g = random.Random(seed + 99); W.COIN[:] = [40000. + 9000 * (seed % 7)]
    vol = [.02, .035, .05][seed % 3]; reg = 0.
    for i in range(W.N):
        if i % 480 == 0: reg = r.choice([-.012, -.004, .004, .009, .014])
        j = r.choice([-1, 1]) * r.uniform(.05, .16) if r.random() < .0008 else 0.
        W.COIN.append(W.COIN[-1] * math.exp(reg / 24 + r.gauss(0, vol / 24 ** .5) + j))
    p = 2500.
    for d in sorted(W.GOLD): p *= math.exp(g.gauss(.0007 * (1 if seed % 2 else -1), .011)); W.GOLD[d] = round(p, 2)
def basis(t): return 1 + .012 * math.sin(t / 70000.) + .006 * random.Random(int(t)).uniform(-1, 1)
def noisy(k, i, x):
    if k == "mark":
        for c in x["candles"]:
            t = c["time"] / 1000; o, z = float(c["open"]) * basis(t), float(c["close"]) * basis(t + 3600); s = random.Random(int(t) + 5).uniform(0, .03); c.update(open=str(o), close=str(z), high=str(max(o, z) * (1 + s)), low=str(min(o, z) * (1 - s)))
    return x
def variant(up, v):
    """a world that runs only REF and MIX, reading the logs of `up`"""
    w = World(name=v); w.faults = up.faults
    for a in (f"{REF}/refined.py", f"{MIX}/mix.py"):
        if v != "frozen": shutil.copy(f"/tmp/eng_revpatch/{v}/{a}", f"{w.dir}/{a}")
    sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    json.dump(dict(files={n: sha(f"{w.dir}/{REF}/{n}") for n in ("RULES.md", "refined.py")}), open(f"{w.dir}/{REF}/log/frozen.json", "w")); json.dump({n: sha(f"{w.dir}/{MIX}/{n}") for n in ("RULES.md", "mix.py")}, open(f"{w.dir}/{MIX}/log/frozen.json", "w"))
    w.frozen_up = lambda t: up.dir; return w
raw = lambda w, f: open(f"{w.dir}/{f}").read()
def strip(w, k):
    R = w.rows(k); [r.pop(x, None) for r in R for x in ("prev", "hash")]; return R
if __name__ == "__main__":
    for seed in map(int, sys.argv[2:]):
        t0 = time.time(); market(seed); end = at(*map(int, sys.argv[1].split("-"))); up = World(name="up"); up.faults = [noisy]
        V = {v: variant(up, v) for v in ("frozen", "theirs", "final")}; L = variant(up, "final"); rr = random.Random(seed); d = at(2026, 12, 23, 12); skipped = 0; hold = 0
        while d < end:
            up.go(d, d + DAY, refs=False, mixs=False) if d.hour == 12 else None
            t = d + DAY                                                  # up has run to 06:00 of the next day; now its midday runs of REF and MIX
            for v, w in V.items(): w.go(t.replace(hour=12), t.replace(hour=13), ups=False)
            if hold == 0 and rr.random() < .12: hold = rr.choice([1, 2, 5, 12])
            w = L; w.go(t.replace(hour=12), t.replace(hour=13), ups=False, refs=not hold, mixs=not hold); skipped += bool(hold); hold = max(0, hold - 1); d += DAY
        L.go(d, d.replace(hour=13), ups=False)
        F = V["frozen"]; print(f"seed {seed}: {F.rows('ref')[0]['day']} to {F.rows('ref')[-1]['day']}, {len(F.rows('ref'))}/{len(F.rows('mix'))} rows, closings {sum(int(r['closed_by_exchange']) for r in F.rows('ref'))}, frozen not ok {[x for x in F.said if x[2] != 'ok'][:2]}, notes {sorted({r['note'] for k in ('ref','mix') for r in F.rows(k)})}, equities {[round(F.eq('mix', b)) for b in ('CORE','GROWTH','SPREAD')]}, btc weeks held {len({r['held_weight'] for r in up.rows('v1d')})}")
        for v in ("theirs", "final"):
            w = V[v]; s = [(a, b) for a, b in zip(F.said, w.said) if a[2:] != b[2:]]; print("  ", v, "rows REF identical", w.rows("ref") == F.rows("ref"), "MIX", strip(w, "mix") == strip(F, "mix"), "| REF daily.csv byte-equal", raw(w, f"{REF}/log/daily.csv") == raw(F, f"{REF}/log/daily.csv"), "| messages that differ", len(s), s[:1], "| verify", w.run("ref", d, "verify"), w.run("mix", d, "verify"))
        a, b = L.rows("ref"), F.rows("ref"); m = strip(L, "mix"); n = strip(F, "mix"); print("   final with", skipped, "missed days: REF identical", a[:len(b)] == b or [(x["day"], x["note"]) for x, y in zip(a, b) if x != y][:4], "MIX", m[:len(n)] == n or [(x["day"], x["book"]) for x, y in zip(m, n) if x != y][:4], len(a), len(b), f"{time.time() - t0:.0f}s", flush=True)
        for w in (*V.values(), L, up): w.close()
