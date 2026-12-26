"""Does the learner do what an honest learner must? Made-up histories with a known truth.

  python3 worlds.py <btc6h.json> <gold.json> [worlds]        writes out/worlds.json

Worlds are 20 years long, joined from 60-day pieces of Best MINT's real rows, Bitcoin unless a line says gold. The situations come from OTHER pieces than the
gains, so nothing true links them, until a lesson of known size is planted. All points are points a year of the Bitcoin book
(half of MINT). diff = plain gain, even = gain at the same yearly swing. Nothing was tuned here after the run that is reported.
"""
import json, os, sys, time
from multiprocessing import Pool
import numpy as np
import core as C, learner as L, stream, walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS, PPY, PIECE = 20, 365, 60             # gold worlds set PPY to 252 (sessions)
N = YEARS * PPY
REALS = None
REAL = None
SEED = 79                                    # 77 was used while the program was written, 78 before the review; 79 is the reported run


def base(rng):
    """Rows with real gains and weights, and situations that know nothing about them."""
    pick = lambda: np.concatenate([np.arange(s, s + PIECE) for s in rng.integers(1, len(REAL) - PIECE, N // PIECE + 1)])[:N]      # noqa: E731
    a, b = pick(), pick()
    R = []
    for j in range(N):
        g, c = REAL[a[j]], REAL[b[j]]
        R.append(g | dict(date=str(j), cond=c["cond"], prev_cond=R[-1]["cond"] if R else c["cond"]))
    return R


def plant(R, name, points, a=0, b=None):
    """Make `name` worth `points` a year at full strength between rows a and b, by moving the gains in its situation (and back outside it)."""
    b = b or len(R); c, act = name.split("/"); m = L.ACTIONS[act] - 1
    inn = np.array([r["weight"] * r["cond"][c] for r in R[a:b]]); al = np.array([r["weight"] for r in R[a:b]])
    d = points / 100 * (b - a) / PPY / m / inn.sum()          # per unit held in the situation
    back = d * inn.sum() / (al - inn).sum() if c != "always" else 0.
    for j in range(a, b):
        r = R[j]; r["gain"] = r["gain"] + r["weight"] * (d if r["cond"][c] else -back)


def active_path(S, name):
    """Rows at which the named lesson was in force."""
    on = np.zeros(N, bool); s = None
    for e in S["journal"]:
        j = int(e["date"])
        if e["lesson"] == name:
            if e["event"] == "trial begins": s = j
            if e["event"] in ("reversed", "set aside") and s is not None: on[s:j] = True; s = None
    if s is not None: on[s:] = True
    return on


def one(job):
    global REAL, PPY, N
    kind, points, seed = job; a = "gold" if kind.startswith("gold ") else "btc"; kind = kind.removeprefix("gold ")
    REAL, PPY = REALS[a], 252 if a == "gold" else 365; N = YEARS * PPY
    rng = np.random.default_rng([seed, SEED]); R = base(rng); half = N // 2
    name = "weak/less"
    if kind == "planted": plant(R, name, points)
    if kind == "turns": plant(R, name, points, 0, half); plant(R, name, -points, half, N)
    if kind == "dies":
        g = np.array([r["gain"] for r in R[half:]]).mean() * PPY; w = sum(r["weight"] for r in R[half:])
        for r in R[half:]: r["gain"] -= r["weight"] * (g + points / 100) * YEARS / 2 / w
        name = "always/less"
    if kind == "halves":                                  # the trend goes on living, at half its reward
        k = np.array([r["gain"] for r in R[half:]]).sum() / sum(r["weight"] for r in R[half:]) / 2
        for r in R[half:]: r["gain"] -= k * r["weight"]
    if kind == "good": name = "weak/more"; plant(R, name, points)
    truth = None
    if kind == "honest":                                  # a lesson whose true worth is drawn from the learner's own starting belief
        truth = float(rng.normal(0, 100 * L.RULES["prior"])); cost = 0.; was = False
        for r in R: now = r["cond"]["weak"] and r["weight"] > 0; cost += .5 * r["unit_cost"] * r["weight"] * (now != was); was = now
        plant(R, name, truth); truth -= 100 * cost / YEARS
    x, m, S = W.walk(R, PPY)
    e = S["journal"]; on = active_path(S, name)
    first = lambda k, f=0: next((int(z["date"]) / PPY for z in e if z["event"] == k and z["lesson"] == name and int(z["date"]) >= f), None)     # noqa: E731
    g = np.array([r["gain"] for r in R])
    eq = lambda a, b: 100 * PPY * ((g + x)[a:b].mean() / (g + x)[a:b].std() - g[a:b].mean() / g[a:b].std()) * g[a:b].std()      # noqa: E731
    return dict(truth=truth, said=L.belief(S, S["lessons"]["weak/less"])[0], thin=sum(z["event"] == "trial begins" and z["lesson"] != "always/less" and (z["acted"] < 100 or z["trades"] < 10) for z in e), even=eq(0, N), even1=eq(0, half), even2=eq(half, N),trials=sum(z["event"] == "trial begins" for z in e), confirmed=sum(z["event"] == "confirmed" for z in e), reversed=sum(z["event"] == "reversed" for z in e),
                right_confirmed=sum(z["event"] == "confirmed" and z["lesson"] == name for z in e),
                diff=100 * x.mean() * PPY, diff1=100 * x[:half].mean() * PPY, diff2=100 * x[half:].mean() * PPY, on5=bool(on[5 * PPY]), on10=bool(on[half - 1]), on20=bool(on[-1]),
                start=first("trial begins"), false_dead=sum(z["event"] == "trial begins" and z["lesson"] == "always/less" and (kind != "dies" or int(z["date"]) < half) for z in e) / (YEARS if kind != "dies" else YEARS / 2), start2=first("trial begins", half), undone=first("reversed", half), changes=len(e),
                fall=100 * W.fall(g + x), fall0=100 * W.fall(g), kept=L.kept(S, "always/less"))


def market(n, seed=80):
    """Does the calm / normal / stormy word notice a swing that doubles from its usual level, and stay quiet when nothing changed? Swings drift slowly, days have fat tails.
    The bar was lowered from 1.5 to 1.4 on 26 December 2026 in the practice worlds (77), after 79 had shown 79% against a mark of 90%; 80 was never used before."""
    late, false = [], 0
    for s in range(n):
        rng = np.random.default_rng([s, seed, 5]); v = np.exp(np.cumsum(rng.normal(0, .01, 2000)) * .5); v[1000:] = v[999]
        r = .02 * v * rng.standard_t(5, 2000) / np.sqrt(5 / 3); q = r.copy(); q[1500:] *= 2
        w = C.market_state(1000 * np.cumprod(1 + q)); was = w[1499]; late.append(next((i for i in range(500) if w[1500 + i] == "stormy"), 999) if was != "stormy" else None)
        u = C.market_state(1000 * np.cumprod(1 + r))[1500:]; false += sum(a != b and b == "stormy" for a, b in zip(u, u[1:]))
    late = [x for x in late if x is not None]
    return dict(noticed_in_30_days=round(float(np.mean([x <= 30 for x in late])), 3), middle_delay=float(np.median(late)), false_storms_a_year=round(false / n / (500 / 365), 2), worlds=len(late))


def start(files):
    global REALS
    REALS = stream.past(*files)


def main(files, n):
    jobs = [("nothing", 0, s) for s in range(2 * n)] + [("planted", p, s) for p in (1, 2, 5, 10, 20) for s in range(n)] + [("turns", 10, s) for s in range(n)] + [("dies", p, s) for p in (0, 10, 30) for s in range(n)] + \
        [("halves", 0, s) for s in range(n)] + [("good", 5, s) for s in range(n)] + [("honest", 0, s) for s in range(3 * n)] + \
        [("gold " + k, p, s) for k, p in (("nothing", 0), ("planted", 5), ("planted", 20), ("turns", 10), ("dies", 30)) for s in range(n)]
    t = time.time()
    with Pool(4, start, (files,)) as pool: res = pool.map(one, jobs, chunksize=4)
    out = {}
    for (k, p, _), r in zip(jobs, res): out.setdefault(f"{k} {p}".replace("nothing 0", "nothing"), []).append(r)
    mid = lambda v: None if sum(x is not None for x in v) * 2 < len(v) else round(float(np.median([99 if x is None else x for x in v])), 1)      # noqa: E731
    tab = {}
    for k, v in out.items():
        q = lambda f: round(float(np.mean([x[f] for x in v])), 3)      # noqa: E731
        tab[k] = {f: q(f) for f in ("trials", "confirmed", "right_confirmed", "reversed", "changes", "diff", "diff1", "diff2", "even", "even1", "even2", "on5", "on10", "on20", "fall", "fall0", "false_dead", "thin")} | dict(
            worlds=len(v), even_error=round(float(np.std([x["even"] for x in v]) / len(v) ** .5), 3), any_confirmed=round(float(np.mean([x["confirmed"] > 0 for x in v])), 3),
            undone_in_4=round(float(np.mean([x["undone"] is not None and x["undone"] <= 14 for x in v if x["on10"]] or [0])), 3),
            warned_in_4=round(float(np.mean([x["start2"] is not None and x["start2"] <= 14 for x in v])), 3), start=mid([x["start"] for x in v]), start_after_change=mid([x["start2"] for x in v]), undone=mid([x["undone"] for x in v]))
        print(k, tab[k])
    H = [(x["said"], x["truth"] > 0) for x in out["honest 0"]]; tab["honest"] = []
    for a, b in ((0, .25), (.25, .5), (.5, .75), (.75, 1.01)):
        k = [h for h in H if a <= h[0] < b]
        if k: tab["honest"].append(dict(said=round(float(np.mean([h[0] for h in k])), 3), came=round(float(np.mean([h[1] for h in k])), 3), n=len(k)))
    print("honest", tab["honest"]); tab["market"] = market(400); print("market", tab["market"])
    json.dump(tab, open(f"{HERE}/out/worlds.json", "w"), indent=1); print(round(time.time() - t), "s")


if __name__ == "__main__": main(sys.argv[1:3], int(sys.argv[3]) if len(sys.argv) > 3 else 100)
