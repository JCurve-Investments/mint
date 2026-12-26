"""Verifier's clean run, own market. argv: seed end(Y-M-D). Old and repaired programs read the same upstream logs; hours without trades (up to 3), late FRED, Kraken basis."""
import sys, os, random, math, shutil, hashlib, json, time
os.environ.setdefault("MINT_SCRATCH", "/tmp/eng_verify/scratch"); os.makedirs(os.environ["MINT_SCRATCH"], exist_ok=True)
sys.path.insert(0, "/home/user/mint/research/engineer/faults/tests")
import world as W
from world import *
REP = "/tmp/eng_verify/rep"
def market(seed):
    r = random.Random(7000 + seed); x = 70000. + 11000 * (seed % 3); W.COIN[:] = [x]; v = .025; tr = 0.
    for i in range(W.N):                                              # swing that breathes, trend that turns, fat tails
        if i % 24 == 0: v = min(.07, max(.012, v * math.exp(r.gauss(0, .15)))); tr = .93 * tr + r.gauss(0, .004)
        z = r.gauss(0, 1) if r.random() > .01 else r.gauss(0, 5); x *= math.exp(tr / 24 + v / 24 ** .5 * z); W.COIN.append(x)
    g = 3900.; r = random.Random(8000 + seed)
    for d in sorted(W.GOLD): g *= math.exp(r.gauss(.0004, .012)); W.GOLD[d] = round(g, 2)
def quietfaults(seed):
    gaps = set(); r = random.Random(9000 + seed)
    for _ in range(60): s = r.randrange(24 * 500); gaps |= {int(W.T0.timestamp()) + 3600 * (s + j) for j in range(r.choice([1, 2, 3]))}
    def f(k, i, x):
        if k == "coin1h": return [c for c in x if c[0] not in gaps]
        if k == "mark":
            for c in x["candles"]:
                b = lambda t: 1 + .008 * math.sin(t / 50000.); t = c["time"] / 1000; o, z = float(c["open"]) * b(t), float(c["close"]) * b(t + 3600); c.update(open=str(o), close=str(z), high=str(max(o, z) * 1.004), low=str(min(o, z) * .996))
        if k == "fred":                                               # a day's rate appears the next working day at 21:00 UTC
            def out(l):
                d = T.date.fromisoformat(l[:10]) + DAY
                while not session(d): d += DAY
                return T.datetime(d.year, d.month, d.day, 21, tzinfo=UTC) <= i["now"]
            h, *L = x.splitlines(); return "\n".join([h, *[l for l in L if out(l)]]) + "\n"
        return x
    return f
def variant(up, v):
    w = World(name=v); w.faults = list(up.faults)
    if v != "old":
        for a in (REF, MIX):
            for n in ("RULES.md", "refined.py" if a == REF else "mix.py"): shutil.copy(f"{REP}/{a}/{n}", f"{w.dir}/{a}/{n}")
    sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    json.dump(dict(files={n: sha(f"{w.dir}/{REF}/{n}") for n in ("RULES.md", "refined.py")}), open(f"{w.dir}/{REF}/log/frozen.json", "w")); json.dump({n: sha(f"{w.dir}/{MIX}/{n}") for n in ("RULES.md", "mix.py")}, open(f"{w.dir}/{MIX}/log/frozen.json", "w"))
    w.frozen_up = lambda t: up.dir; return w
raw = lambda w, f: open(f"{w.dir}/{f}", "rb").read()
def bare(w, k):
    R = w.rows(k); [r.pop(x, None) for r in R for x in ("prev", "hash")]; return R
def inputs(w):
    import csv; return [tuple(r[c] for c in ("kind", "key", "sym", "value", "extra")) for r in csv.DictReader(open(f"{w.dir}/{MIX}/log/inputs.csv", newline=""))]
if __name__ == "__main__":
    seed = int(sys.argv[1]); end = at(*map(int, sys.argv[2].split("-"))); t0 = time.time(); market(seed); up = World(name="up"); up.faults = [quietfaults(seed)]
    V = {"old": variant(up, "old"), "new": variant(up, "new"), "missed": variant(up, "new")}; d = at(2026, 12, 23, 12)
    while d < end:
        up.go(d, d + DAY, refs=False, mixs=False); d += DAY
        for v, w in V.items():
            s = v == "missed" and d.date() in (T.date(2027, 1, 2 if seed % 2 else 19), T.date(2027, 3, 14))
            w.go(d, d + HOUR, ups=False, refs=not s, mixs=not s)
        if d.date() == T.date(2027, 1, 2):
            for v, w in V.items(): print("2 January", v, [x[1:] for x in w.said if x[0] >= "2027-01-02"])
    o = V["old"]; print("seed", seed, len(o.rows("ref")), "REF rows,", len(o.rows("mix")), "MIX rows to", o.rows("ref")[-1]["day"], o.rows("mix")[-1]["day"], "notes", sorted({r["note"] for k in ("ref", "mix") for r in o.rows(k)}), "upstream not ok", [x for x in up.said if x[2] != "ok"][:2])
    print("messages old", sorted({x[2] for x in o.said}), "different old/new:", [(a, b) for a, b in zip(o.said, V["new"].said) if a != b][:3])
    for v in ("new", "missed"):
        w = V[v]; print(v, "REF daily bytes", raw(w, f"{REF}/log/daily.csv") == raw(o, f"{REF}/log/daily.csv"), "| MIX rows", bare(w, "mix") == bare(o, "mix"), "| MIX inputs same, same order", inputs(w) == inputs(o), "same set", set(inputs(w)) == set(inputs(o)))
        for k in ("ref", "mix"): print("  ", k, w.run(k, d, "verify"), w.run(k, d, "look"))
    # look refused, freeze refused after START
    w = V["new"]; print("freeze late with inputs: REF", w.run("ref", d, "freeze"), "| MIX", w.run("mix", d, "freeze"))
    os.remove(f"{w.dir}/{REF}/log/inputs.jsonl"); os.remove(f"{w.dir}/{MIX}/log/frozen.json"); print("freeze late without: REF", w.run("ref", at(2027, 1, 1, 0, 1), "freeze"), "| MIX", w.run("mix", at(2027, 1, 1, 0, 1), "freeze")[0]); print(f"{time.time() - t0:.0f}s")
    [w.close() for w in (*V.values(), up)]
