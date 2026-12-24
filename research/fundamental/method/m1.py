"""M1: planted improvements through MINT's own tests and through corrected ones."""
from mlib import *
import time
T0 = time.time(); TG = (0., .5, 1., 2., 4.); ppy = 365
def noise_vol(g, n, T):
    a = np.zeros(n); R = np.empty((n, T)); e = g.standard_t(4, (n, T)) / 2 ** .5; u = g.standard_normal((n, T))
    for t in range(T): a = .975 * a + .16 * u[:, t]; R[:, t] = np.exp(a - .32) * e[:, t]
    return np.clip(R / R.std(1, keepdims=True), -8, 8)
def base(world, n, seed):
    if world == "real":
        M = b.mint(); r = b.rets().reindex(M.index).fillna(0); rep = lambda x: np.broadcast_to(np.asarray(x, float), (n, len(M))); return rep(r.btc), rep(r.gold.shift(1).fillna(0)), rep(M.h_btc), rep(M.h_gold), rep(M.best), rep(M.btc)
    rb, rg = b.worlds(world, n, seed); hb, hg = b.rule(rb, rg); t_ = lambda h: np.abs(np.diff(h, axis=1, prepend=0)); lb = hb * rb - t_(hb) * .001; ba = .5 * lb + .5 * (hg * rg - t_(hg) * .0005); c = lambda x: x[:, b.WARM:]; return c(rb), c(rg), c(hb), c(hg), c(ba), c(hb * rb)
def run(world, n, seed):
    rb, rg, hb, hg, ba, legb = base(world, n, seed); N, T = rb.shape; g = np.random.default_rng(seed + 9); v = pd.DataFrame(rb.T).ewm(halflife=20, min_periods=5).std().shift(1).bfill().values.T; y = np.clip(rb / v, -6, 6)
    cs = np.c_[np.zeros(N), np.cumsum(y, 1)]; F = np.zeros((N, T)); F[:, :T - 5] = (cs[:, 6:] - cs[:, 1:-5]) / 5 ** .5; F = (F - F.mean(1, keepdims=True)) / F.std(1, keepdims=True)    # next five days t+1..t+5
    X, _ = b._clue(g, N, T, 5, 1.); S = noise_vol(g, N, T); res = {}
    def make(shape, k):
        if shape == "stream": s = S * .2 * ba.std(1, keepdims=True); new = ba + s + k * .2 * ba.std(1, keepdims=True) / ppy ** .5; return new, new - .1 * .2 * ba.std(1, keepdims=True) / ppy ** .5, S + k / ppy ** .5
        z = k * F + (1 - k * k) ** .5 * X; zz = np.c_[np.zeros(N), z[:, :-1]]; m = b.policy(zz, shape); w = np.minimum(hb * m, .85); q = np.where(hb > 1e-9, w / np.maximum(hb, 1e-9), 1.); tr = np.abs(np.diff(w - hb, axis=1, prepend=0)); g_ = .5 * legb * (q - 1); return ba + g_ - .5 * tr * .001, ba + g_ - tr * .001, zz * y
    eq = lambda new: 36500 * (new.mean(1) / new.std(1) * ba.std(1) - ba.mean(1))
    for shape in ("stream", "size", "filter"):
        grid = np.array([0, .2, .5, 1, 1.6, 2.4]) if shape == "stream" else np.array([0, .04, .08, .14, .22, .35, .5]); gm = np.array([eq(make(shape, k)[0]).mean() for k in grid]); levels = [("no skill", 0.)] + [(f"{t:+g}", float(np.interp(t, gm, grid))) for t in TG]; reach = float(gm.max()); O = {}
        for nm, k in levels:
            new, x2, q = make(shape, k); G = []; A = []; Cl = []
            for i in range(N):
                r = b.gain(ba[i], new[i], B=600, seed=i); C = np.c_[ba[i], hb[i] * rb[i], hg[i] * rg[i], rb[i], rg[i]]; G.append((r["gain"], r["se"], r["p"], r["hi"])); A.append(alpha(new[i] - ba[i], C)); d = q[i][:T // 91 * 91].reshape(-1, 91).mean(1); Cl.append(d.mean() / d.std(ddof=1) * len(d) ** .5)
            G = np.array(G); A = np.array(A); Cl = np.array(Cl); gx = eq(x2); O[nm] = dict(k=k, truth=float(G[:, 0].mean()), se_bench=float(G[:, 1].mean()), sd_gain=float(G[:, 0].std()), alpha=float(A[:, 0].mean()), se_alpha=float(A[:, 1].mean()), _tb=G[:, 0] / G[:, 1], _ta=A[:, 2], _tc=Cl,
                bench_05=float((G[:, 2] < .05).mean()), bench_holm39=float((G[:, 0] / G[:, 1] > st.norm.isf(.05 / 39)).mean()), bench_holm226=float((G[:, 0] / G[:, 1] > st.norm.isf(.05 / 226)).mean()), class2=float(((G[:, 0] > 0) & (gx >= 0) & (chance(G[:, 0] / 2.8, G[:, 1] / 2.8) >= .8)).mean()), buried_rule7=float((G[:, 3] <= 0).mean()), buried_strict=float(((G[:, 3] < 1) & (1 / G[:, 1] > 1.645)).mean()), estimate_negative=float((G[:, 0] < 0).mean()), alpha_05=float((A[:, 2] > 1.686).mean()), clue_05=float((Cl > 1.686).mean()))
        g2 = np.random.default_rng(5); K = 10; rho = .15
        for nm, o in O.items():     # ten markets: calculated on the t scale; product terms linked by .15 (return link .3, clue link .5)
            m = o["_tc"].mean(); e = rho ** .5 * g2.standard_normal((40, N, 1)) + (1 - rho) ** .5 * g2.standard_normal((40, N, K)); den = (K * (1 + (K - 1) * rho)) ** .5; o["_tp"] = (m * K + e.sum(2)).ravel() / den; o["_th"] = (m * (1 + .5 * (K - 1)) + e.sum(2)).ravel() / den
        z0 = O["+0"]; crit = {c: float(np.quantile(z0[c], .95)) for c in ("_tb", "_ta", "_tc", "_tp", "_th")}; ze = O["no skill"]
        for nm, o in O.items():
            o["same_alarm"] = {n_: float((o[c] > crit[c]).mean()) for n_, c in (("bench", "_tb"), ("alpha", "_ta"), ("clue", "_tc"), ("pooled10", "_tp"), ("pooled10_half", "_th"))}; o["pooled_05"] = float((o["_tp"] > 1.645).mean()); o["pooled_half_05"] = float((o["_th"] > 1.645).mean()); o["t_mean"] = {n_: float(o[c].mean()) for n_, c in (("bench", "_tb"), ("alpha", "_ta"), ("clue", "_tc"))}
        for o in O.values(): [o.pop(c) for c in list(o) if c[0] == "_"]
        O["max_reached"] = reach; O["critical"] = crit; res[shape] = O; print(world, shape, round(time.time() - T0), "max", round(reach, 2)); print(pd.DataFrame({k: {q: (v if not isinstance(v, dict) else None) for q, v in o.items() if q != "same_alarm"} | {"eq_" + q: v for q, v in o["same_alarm"].items()} for k, o in O.items() if isinstance(o, dict) and "k" in o}).dropna().astype(float).round(3).to_string(), flush=True)
    return res
if __name__ == "__main__":
    w = sys.argv[1]; save("M1_" + w, run(w, 500 if w == "real" else 300, dict(real=11, wild=21, blocks=31)[w]))
