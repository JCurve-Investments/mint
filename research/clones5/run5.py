"""CLONE-5 tournament on simulated worlds. usage: run5.py <dev1|dev2|final> <news|combined|vol|dips|speed>. Writes out/<stage>_<family>.json"""
import json, sys, numpy as np, worlds5 as W, clones as C
SEED = dict(dev1=510001, dev2=510051, final=990001); N = dict(dev1=600, dev2=600, final=2000); S = W.SCORE; A = 365 ** .5
ROUND1 = dict(news=[f"N{i}" for i in range(8)], combined=[f"C{i}" for i in range(7)], vol=[f"V{i}" for i in range(6)], dips=[f"D{i}" for i in range(7)], speed=["S0", "S1", "S2", "S3", "S4"])
def gain(b, c):
    """Points a year at the benchmark's risk, and t, per world."""
    b, c = b[:, S:], c[:, S:]; d = c * (b.std(1) / (c.std(1) + 1e-12))[:, None] - b; return 36500 * d.mean(1), d.mean(1) / (d.std(1) + 1e-12) * d.shape[1] ** .5
def fall(x): v = np.cumsum(np.log1p(x[:, S:]), 1); return 100 * (1 - np.exp((v - np.maximum.accumulate(np.maximum(v, 0), 1)).min(1)))
def summary(g, t, k, extra=None):
    o = dict(gain=float(g.mean()), se=float(g.std() / len(g) ** .5), accepts=float((t > 1.64).mean()), rejects=float((t < -1.64).mean()), better=float((g > 0).mean())); q = np.abs(k)
    if q.max() > q.min(): cut = np.quantile(q, [1 / 3, 2 / 3]); o["gain_weak_mid_strong"] = [float(g[(q <= cut[0])].mean()), float(g[(q > cut[0]) & (q <= cut[1])].mean()), float(g[q > cut[1]].mean())]; o["accepts_weak_mid_strong"] = [float((t[m] > 1.64).mean()) for m in (q <= cut[0], (q > cut[0]) & (q <= cut[1]), q > cut[1])]
    return o | (extra or {})
def daily(fam, kind, n, seed, names):
    w = W.world(kind + (":combined" if fam == "combined" and kind in ("relation vanishes", "nothing") else ""), n, seed); r = w["r"]; on = C.trend(r); size = np.nan_to_num(np.minimum(.4 / (C.vol(r) * A + 1e-9), 1.)); out = {}; k = w["dk"] if fam == "dips" else w["k"]
    if fam == "vol":
        g = np.random.default_rng(seed + 7); iv = w["iv"] if w["iv"] is not None else C.vol(r) * np.exp(.12 * g.standard_normal(r.shape)); k = np.zeros(n)
    if fam == "dips": ro = np.zeros_like(r)
    b = C.book(r, on, size, np.ones_like(r), .85, .001, .03 / 365)[0]
    for nm in names:
        if fam == "dips": c = C.dipbook(r, ro, r, int(nm[1:]), .0005, .0001)[0]; x = c[:, S:]; g, t = 100 * x.mean(1) / (x.std(1) + 1e-12) * A, x.mean(1) / (x.std(1) + 1e-12) * x.shape[1] ** .5
        else:
            c = C.book(r, on, C.volsize(nm, r, iv, on), np.ones_like(r), .85, .001, .03 / 365)[0] if fam == "vol" else C.book(r, on, size, getattr(C, fam)(nm, r, w["X"], on, size).astype(float), .85, .001, .03 / 365)[0]; g, t = gain(b, c)
        out[nm] = (g, t, k, fall(c), fall(b))
    return out
def speed(kind, n, seed, names, ev=300):
    """Events with minutes-scale paths. kind: news slow | news fast | no-news jumps revert | nothing. Result per event in % after 0.10% cost, by delay in minutes."""
    g = np.random.default_rng([seed, sum(map(ord, kind))]); D = (0, 1, 5, 15, 30, 60, 137); H = 240; sg = .04; M = g.standard_normal((n, ev)) * .8; isnews = g.random((n, ev)) < .5; hl = 30. if kind == "news slow" else 1.5; out = {}
    def path(t):
        """Expected part of the move done t minutes after the event."""
        a = 1 - 2 ** (-t / hl); jump = 1 - 2 ** (-t / 1.5)
        if kind in ("news slow", "news fast"): return np.where(isnews, a, jump)
        if kind == "no-news jumps revert": return np.where(isnews, jump, jump * (1 - .5 * (1 - 2 ** (-max(t - 5, 0) / 60))))
        return np.full((n, ev), jump)
    first = M * path(5.) + g.standard_normal((n, ev)) * sg * 5 ** .5; alarm = np.abs(first) > .3; sd = np.sign(first)
    for d in D:
        s = 5. + d; p0 = M * path(s) + (first - M * path(5.)) + g.standard_normal((n, ev)) * sg * max(d, 1e-9) ** .5; end = M * path(s + H) + (p0 - M * path(s)) + g.standard_normal((n, ev)) * sg * H ** .5; mv = end - p0
        for nm in names:
            if nm in ("S0", "S4"): use, side, cost = alarm, sd, .10
            if nm in ("S5", "S6"): use, side, cost = alarm & (isnews if nm == "S5" else ~isnews), sd if nm == "S5" else -sd, .10
            if nm == "S1": use, side, cost = alarm & isnews, sd, .10
            if nm == "S2": use, side, cost = alarm & ~isnews, -sd, .10
            if nm == "S3": use, side, cost = alarm & (sd < 0), sd, .05                        # half a held long position sold and bought back
            x = np.where(use, side * mv * (.5 if nm == "S3" else 1) - cost, np.nan)
            if nm in ("S4", "S5", "S6"):                                                              # trade only while the record so far (paper-tracked) is significantly good
                y = np.nan_to_num(x); c = np.cumsum(use, 1); m = np.cumsum(y, 1); q = np.cumsum(y * y, 1); t = m / np.sqrt(np.maximum(q - m * m / np.maximum(c, 1), 1e-9)); ok = np.c_[np.zeros((n, 1), bool), (t[:, :-1] > 1.64) & (c[:, :-1] >= 20)]; x = np.where(ok, x, np.where(use, 0., np.nan))
            h = x[:, 100:]; m, sdv, c = np.nanmean(h, 1), np.nanstd(h, 1), np.isfinite(h).sum(1); out[f"{nm} late {d} min"] = (m, m / (sdv + 1e-9) * c ** .5)
    return out
KS = ["news slow", "news fast", "no-news jumps revert", "nothing"]
if __name__ == "__main__":
    stage, fam = sys.argv[1:3]; extra = json.load(open("round2.json"))[fam] if stage != "dev1" else []; names = ROUND1[fam] + extra
    if stage == "final": f = json.load(open("finalists.json"))[fam]; names = [ROUND1[fam][0]] + ([f] if f != ROUND1[fam][0] else [])
    R = {}; n, ch = N[stage], 200
    for kind in KS if fam == "speed" else W.KINDS[fam]:
        P = []
        for c in range(n // ch): P.append(speed(kind, ch, SEED[stage] + c, names) if fam == "speed" else daily(fam, kind, ch, SEED[stage] + c, names))
        R[kind] = {}
        for nm in P[0]:
            q = [np.concatenate([p[nm][j] for p in P]) for j in range(len(P[0][nm]))]
            R[kind][nm] = dict(per_event_pct=float(np.nanmean(q[0])), accepts=float((q[1] > 1.64).mean())) if fam == "speed" else summary(q[0], q[1], q[2], dict(worst_fall=[float(np.median(q[3])), float(np.median(q[4]))]))
    json.dump(dict(worlds_each=n, clones=names, results=R), open(f"out/{stage}_{fam}.json", "w"), indent=1)
    for kind, v in R.items():
        print(kind)
        for nm, s in v.items(): print("  ", nm, *(f"{a}={np.round(b, 3).tolist()}" for a, b in s.items() if a in ("gain", "accepts", "rejects", "gain_weak_mid_strong", "accepts_weak_mid_strong", "worst_fall", "per_event_pct")))
