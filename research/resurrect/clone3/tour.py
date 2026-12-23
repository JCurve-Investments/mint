"""Tournament. usage: tour.py dev|exam 1|2 ; needs out/calib.pkl"""
from worlds3 import *
import clones3 as K, time
CL = ["EMPTY", "WEAK", "ONE", "MIX", "UNSTABLE"]; START = 52; W = 52 + 624; EV = START + 156; SEEDS = {("dev", 1): 3000000, ("exam", 1): 3100000, ("dev", 2): 3200000, ("exam", 2): 3300000}; PAIR = {1: (["block", "regime"], ["sv", "agents"]), 2: (["sv", "agents"], ["block", "regime"])}
def spec(c, g):
    u = lambda a=.03, b=.15: float(g.uniform(a, b)); s = dict(EMPTY=[], WEAK=[("real", u(.01, .015))], ONE=[("real", u()), ("copy_real", 0.)], MIX=[("real", u()), ("copy_real", 0.), ("real", u()), ("temporary", u()), ("regime", u()), ("dying", u())], UNSTABLE=[("dying", u()), ("dying", u()), ("flip", u()), ("temporary", u())])[c]
    s = s + [("risk", 0.), ("echo", 0.), ("echo", 0.), ("noise", 0.), ("copy_noise", 0.), ("copy_noise", 0.)]; return s + [("noise", 0.)] * (15 - len(s))
def gainpts(a, b): sa, sb = a.std(), b.std(); return 100 * 52 * (b.mean() * (sa / sb if sb > 0 else 0.) - a.mean()) if sb > 0 else 0.
USEFUL = ("real", "temporary", "dying", "regime", "flip")
def score(d, B, out, o, K_=None):
    """Facts of one world."""
    a, b, q = [x[0].sum(0)[EV:-1] for x in out]; kd = np.array(d["kind"]); used = np.abs(B) > K.USE; ck = np.arange(EV + 25, W, 52); live = d["live"]; L = live[:, ck]; U = used[:, ck]; dead = (np.abs(L) < .001) & ~np.isin(kd, ["copy_real"])[:, None]; good = np.abs(L) >= .02; r = dict(gain=gainpts(a, b), core=100 * 52 * a.mean(), alone=100 * 52 * q.mean(), alone_risk=100 * q.std() * 52 ** .5, size=float(np.abs(o[:, EV:]).mean()), cost=100 * 52 * (out[1][1].sum(0)[EV:].mean() - out[0][1].sum(0)[EV:].mean()))
    r["n_good"], r["found"] = good.sum(), (good & U & (np.sign(B[:, ck]) == np.sign(L))).sum(); r["n_useless"], r["false"] = dead.sum(), (dead & U).sum(); r["n_used"] = U.sum(); rk = kd == "risk"; r["n_risk"], r["risk_used"] = L[rk].size, U[rk].sum(); lasting = (kd == "real"); r["est"] = [(float(x), float(y)) for x, y in zip(d["k"][lasting], B[lasting][:, ck[-3:]].mean(1))]; r["est0"] = [float(x) for x in B[np.isin(kd, ["noise", "echo"])][:, ck[-1]]]
    n = []; 
    for j in np.flatnonzero(np.isin(kd, ["dying", "flip"])):
        w = np.flatnonzero(live[j] != live[j, 0]); w = w[0]
        if abs(B[j, w]) > K.USE and np.sign(B[j, w]) == np.sign(live[j, 0]): h = B[j, w:] * np.sign(B[j, w]); q_ = np.flatnonzero(h < max(K.USE, 0) if abs(B[j, w]) < .02 else h < abs(B[j, w]) / 2); n.append(float(q_[0]) if len(q_) else 999.)
    r["notice"] = n
    p0 = np.add.reduceat(out[0][0][:, EV:-1], np.arange(0, a.size, 13), 1); f = a.std() / b.std() if b.std() > 0 else 0.; p1 = np.add.reduceat(out[1][0][:, EV:-1], np.arange(0, a.size, 13), 1) * f; t = p0 >= np.quantile(p0, .95); r["winners"] = float(p1[t].sum() / p0[t].sum()); return r
def merge(R):
    f = lambda k: np.array([r[k] for r in R]); g = f("gain"); e = np.array([x for r in R for x in r["est"]]); z = np.array([x for r in R for x in r["est0"]]); nt = np.array([x for r in R for x in r["notice"]]); s = lambda k: float(f(k).sum()); o = dict(gain=g.mean(), se=g.std() / len(g) ** .5, alone=f("alone").mean(), size=f("size").mean(), extra_cost=f("cost").mean(), core=f("core").mean(), found=s("found") / max(s("n_good"), 1), false_use=s("false") / s("n_useless"), fdr=s("false") / max(s("n_used"), 1), risk_as_direction=s("risk_used") / s("n_risk"), winners=f("winners").mean())
    if len(e) > 9: o["bias"] = float((e[:, 1] - e[:, 0]).mean()); y = np.r_[e[:, 1], z]; x = np.r_[e[:, 0], 0 * z]; o["est_corr"] = float(np.corrcoef(x, y)[0, 1]) if y.std() > 0 else 0.; m = e[:, 0] > .02; o["est_share"] = float(e[m, 1].sum() / e[m, 0].sum()) if m.any() else 0.
    if len(nt): o["notice_weeks"] = float(np.median(nt)); o["never_noticed"] = float((nt > 900).mean()); o["n_notice"] = len(nt)
    return {k: float(v) for k, v in o.items()}
def play(gens, seed, N, todo, P):
    """todo: {label: (clone, setting, [K...])}. Returns {(label, K): {class: [facts]}}."""
    R = {}
    for i in range(N):
        c = CL[i % 5]; g = np.random.default_rng(seed + i); d = world(gens[(i // 5) % len(gens)], P, 5, W, seed + i, spec(c, g))
        for lb, (nm, p, Ks) in todo.items():
            B, f, h = K.run(nm, d, p, START); D = B if nm != "risk" else np.zeros_like(B)
            for k in Ks:
                out, o = K.trade(d, f, h, k); r = score(d, D, out, o)
                if nm == "risk": ck = np.arange(EV + 25, W, 52); u = np.abs(B[:, ck]) > .02; q = np.array(d["kind"]) == "risk"; r["rf"] = [float(u[q].mean()), float(u[~q].mean())]
                R.setdefault((lb, k), {}).setdefault(c, []).append(r | dict(gen=(i // 5) % len(gens)))
    return R
if __name__ == "__main__":
    st, dr = sys.argv[1], int(sys.argv[2]); P = params(); t0 = time.time()
    if st == "dev":
        todo = {f"{nm}:{json.dumps(p)}": (nm, p, (10.,) if nm in ("risk", "naive", "random") else K.KS) for nm in K.GRID for p in K.GRID[nm]}; R = play(PAIR[dr][0], SEEDS[st, dr], 300, todo, P); tab = {}; best = {}
        for (lb, k), v in R.items():
            m = merge([x for c in CL for x in v[c]]); tab[f"{lb}|{k}"] = m; nm = lb.split(":")[0]; ok = m["false_use"] <= .05; key = (ok, m["gain"] if ok else -m["false_use"])
            if nm not in best or key > best[nm][0]: best[nm] = (key, lb, k, m)
        json.dump(tab, open(f"{HERE}/out/dev{dr}.json", "w"), indent=0); f = {nm: dict(setting=json.loads(b[1].split(":", 1)[1]), K=b[2], dev_gain=b[3]["gain"], se=b[3]["se"], false_use=b[3]["false_use"], met_limit=bool(b[0][0])) for nm, b in best.items()}; json.dump(f, open(f"{HERE}/out/frozen{dr}.json", "w"), indent=1)
        for nm, b in f.items(): print(nm, b)
    else:
        F = json.load(open(f"{HERE}/out/frozen{dr}.json")); R = play(PAIR[dr][1], SEEDS[st, dr], 1000, {nm: (nm, b["setting"], (b["K"],)) for nm, b in F.items()}, P); o = {}
        nv = np.array([x["gain"] for c in CL for x in R["naive", F["naive"]["K"]][c]])
        for (nm, k), v in R.items():
            A = [x for c in CL for x in v[c]]; o[nm] = dict(all=merge(A), **{c: merge(v[c]) for c in CL}, **{PAIR[dr][1][q]: merge([x for x in A if x["gen"] == q]) for q in (0, 1)}); g = np.array([x["gain"] for x in A]) - nv; o[nm]["above_naive"] = [float(g.mean()), float(g.std() / len(g) ** .5)]
            if nm == "risk": o[nm]["risk_flags"] = np.mean([x["rf"] for x in A], 0).tolist()
        json.dump(o, open(f"{HERE}/out/exam{dr}.json", "w"), indent=1); t = pd.DataFrame({nm: v["all"] | {f"gain {c}": v[c]["gain"] for c in CL} | {f"size {c}": v[c]["size"] for c in ("EMPTY", "WEAK")} | {f"gain {q}": v[q]["gain"] for q in PAIR[dr][1]} | dict(above_naive=v["above_naive"][0], above_naive_se=v["above_naive"][1]) for nm, v in o.items()}); print(t.round(3).to_string()); print(o["risk"]["risk_flags"])
    print("seconds", time.time() - t0)
