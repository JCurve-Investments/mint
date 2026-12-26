from faults import *
a, b = at(2027, 1, 12, 3).timestamp(), at(2027, 1, 12, 18).timestamp()          # no trade from 03:00 to 18:00
def hole(k, i, x):
    if k == "coin1h": return [r for r in x if not a <= r[0] < b]
    if k == "coin6h": return [r for r in x if r[0] not in [at(2027, 1, 12, h).timestamp() for h in (6, 12)]]
    return x
up = World(name="up"); up.faults = [noisy, hole]; days = {}; d = S0
while d < at(2027, 1, 22):
    up.go(d, d + DAY, refs=False, mixs=False); d += DAY
    if d == at(2027, 1, 14, 12):
        print("before mending", max(r["day"] for r in up.rows("v1")), max(r["day"] for r in up.rows("l2")))
        for p in (f"{V1}/v14", L2):
            f = f"{up.dir}/{p}/data/btc_6h.json"; z = json.load(open(f)); z |= {"2027-01-12T12:00:00Z": coin(at(2027, 1, 12, 3)), "2027-01-12T18:00:00Z": coin(at(2027, 1, 12, 3))}; json.dump(dict(sorted(z.items())), open(f, "w"), indent=0)
    x = tempfile.mkdtemp(prefix="d_", dir=os.environ["MINT_SCRATCH"]); shutil.copytree(up.dir, x, dirs_exist_ok=True); days[d.date()] = x
up.days = days; R = {k: max(r["day"] for r in up.rows(k)) for k in ("v1", "l2")}; print("15-hour hole, both price records mended:", R)
for v in ("frozen", "theirs", "final"): w = play(up, v, at(2027, 1, 22)); print(v, "REF", last(w, "ref"), show(w, "ref", "refined"), "MIX", last(w, "mix"), show(w, "mix", "CORE"), odd(w, "mix")[:1])
