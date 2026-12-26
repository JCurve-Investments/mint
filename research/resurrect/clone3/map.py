"""The map: clue strength x years of record x independent markets. Same worlds judged after 1, 3, 5 and 10 years. usage: map.py <markets>"""
from tour import *
STR = [0., .02, .03, .05, .075, .10, .15, .20]; YRS = [1, 3, 5, 10]; NW = 400
def told(d, j):
    x, y = d["X"][j], d["y"]; c = d["C"]; W_ = x.shape[1]; b = np.zeros(W_); p = np.r_[0, (x * y).sum(0)[:-1]]; q = np.r_[0, (x * x).sum(0)[:-1]]; p[:START + 1] = 0; q[:START + 1] = 0; A, V, S = np.cumsum(p), np.cumsum(p * p), np.cumsum(q); t = A / np.sqrt(V + 1e-9); b = np.where((np.abs(t) > 1.64) & (np.arange(W_) >= START + 26), A / (S + 1e-9) * np.maximum(0, 1 - 1 / np.maximum(t * t, 1)), 0.); B = np.zeros((len(d["kind"]), W_)); B[j] = np.repeat(b[::4], 4)[:W_]; return B
def cellfacts(d, B, out, j, y):
    w = START + 52 * y; a, b, q = [x[0].sum(0)[w:w + 104] for x in out]; U = np.abs(B[:, w]) > K.USE; o = np.ones(len(U), bool); o[j] = False; k = np.sign(B[j, w]) > 0; return [U[j] & k, U[o].any(), U[o].mean(), gainpts(a, b), q.mean(), (q * q).mean(), out[2][1].sum(0)[w:w + 104].mean(), B[j, w]]
if __name__ == "__main__":
    n = int(sys.argv[1]); P = params(); F = json.load(open(f"{HERE}/out/frozen1.json")); R = {}; t0 = time.time()
    for si, k in enumerate(STR):
        for i in range(NW):
            seed = 3400000 + n * 4000 + si * 400 + i; d = world(GENS[i % 4], P, n, 52 + 520 + 106, seed, [("real", k)] + [("risk", 0.), ("noise", 0.), ("copy_noise", 0.), ("copy_noise", 0.)] + [("noise", 0.)] * 10, dep=False, xcorr=0.); j = d["kind"].index("real")
            for nm in ("bayes", "naive", "told"):
                f0 = F["bayes" if nm == "told" else nm]
                if nm == "told": B = told(d, j); f = B[j] * d["X"][j]; h = np.zeros_like(f)
                else: B, f, h = K.run(nm, d, f0["setting"], START)
                out, o = K.trade(d, f, h, f0["K"])
                for y in YRS: R.setdefault((k, y, nm), []).append(cellfacts(d, B, out, j, y))
        print(k, round(time.time() - t0), flush=True)
    rows = []
    for (k, y, nm), v in R.items():
        v = np.array(v, float); m = v.mean(0); g = v[:, 3]; sd = (m[5] - m[4] ** 2) ** .5; rows.append(dict(strength=k, years=y, markets=n, learner=nm, discovery=m[0], any_false_alarm=m[1], false_per_clue=m[2], gain_with_trend=g.mean(), gain_se=g.std() / len(g) ** .5, alone_at_10pct_risk=100 * 52 * m[4] / (sd * 52 ** .5) * .10 if sd > 0 else 0., alone_points=5200 * m[4], cost_points=5200 * m[6], estimate=m[7]))
    pd.DataFrame(rows).to_csv(f"{HERE}/out/map_{n}.csv", index=False, float_format="%.4f")
