"""Part 2. Overfitting chance (CSCV), reality check, deflated Sharpe and an honest forward figure."""
import sys, json, itertools, numpy as np, pandas as pd
from scipy.stats import norm, skew, kurtosis
from vec import *
def cscv(X, S, maxc=6000, seed=0):
    """X: days x rules (excess returns). Chance that the best rule of one half of history ranks below the middle in the other half."""
    T, K = X.shape; b = T // S; Y = X[T - b * S:].reshape(S, b, K); m, q = Y.sum(1), (Y**2).sum(1); C = np.array(list(itertools.combinations(range(S), S // 2)))
    if len(C) > maxc: C = C[np.random.default_rng(seed).choice(len(C), maxc, False)]
    Z = np.zeros((len(C), S)); np.put_along_axis(Z, C, 1, 1); n = b * S // 2
    def sr(Z): a = Z @ m / n; return a / np.sqrt(Z @ q / n - a * a) * 365**.5
    I, O = sr(Z), sr(1 - Z); k = I.argmax(1); r = np.arange(len(C)); o = O[r, k]; rank = (O < o[:, None]).mean(1)
    return dict(pbo=round(float((rank < .5).mean()), 3), sharpe_in=round(float(I[r, k].mean()), 2), sharpe_out=round(float(o.mean()), 2), middle_rule_out=round(float(np.median(O, 1).mean()), 2), loss_out=round(float((o < 0).mean()), 3))
def reality(X, L, B=1500, seed=1):
    """White's test (best mean) and Hansen's studentised form. p = chance of a best rule this good if none beats the benchmark."""
    T, K = X.shape; g = np.random.default_rng(seed); N = np.empty((B, T))
    for i in range(B): N[i] = np.bincount(blocks(g, T, L, "stat"), minlength=T)
    M = N @ X / T; m = X.mean(0); w = M.std(0) + 1e-15; keep = m >= -w * np.sqrt(2 * np.log(np.log(T)))
    return dict(white=round(float(((M - m).max(1) >= m.max()).mean()), 4), hansen=round(float((np.maximum(((M - m * keep) / w).max(1), 0) >= max((m / w).max(), 0)).mean()), 4))
def emax(N, sd): g = .5772156649; return sd * ((1 - g) * norm.ppf(1 - 1 / N) + g * norm.ppf(1 - 1 / (N * np.e)))
def dsr(x, N, sd):
    x = np.asarray(x); s = x.mean() / x.std(ddof=1); s0 = emax(N, sd) / 365**.5; return float(norm.cdf((s - s0) * np.sqrt(len(x) - 1) / np.sqrt(1 - skew(x) * s + (kurtosis(x, fisher=False) - 1) / 4 * s * s)))
if __name__ == "__main__":
    R = {}; g = np.random.default_rng(11); V = {}
    Q = [cscv(g.standard_t(5, (1600, 60)) * .01, 10) for _ in range(60)]; V["overfitting chance on pure noise (expect about .5)"] = round(float(np.mean([q["pbo"] for q in Q])), 3)
    Q = [];
    for _ in range(30): x = g.standard_t(5, (1600, 60)) * .01; x[:, 7] += .0016; Q.append(cscv(x, 10)["pbo"])
    V["same with one good rule (expect near 0)"] = round(float(np.mean(Q)), 3)
    def fake(shift, n):
        out = []
        for i in range(n):
            c = g.standard_normal((1600, 1)); x = .7 * c + .7 * g.standard_normal((1600, 40)); x[:, 0] += shift; r = reality(x * .01, 20, 300, i); out.append([r["white"] < .05, r["hansen"] < .05])
        return np.mean(out, 0).round(3).tolist()
    V["reality check false alarms at 5% (White, Hansen)"] = fake(0, 200); V["reality check finds a planted rule, 4 errors strong"] = fake(.1, 60)
    # deflated Sharpe: best of N pure-noise rules should pass 95% about 5% of the time
    ps = []
    for _ in range(300): x = g.standard_normal((1500, 50)); s = x.mean(0) / x.std(0); ps.append(dsr(x[:, s.argmax()], 50, s.std() * 365**.5) > .95)
    V["deflated Sharpe: how often the best of 50 pure-noise rules passes 95% (the measure is harsher than a 5% test)"] = float(np.mean(ps)); R["validation"] = V
    D = data(); G = grid(D); P = G.to_numpy()[:, None]
    gr = np.array(list(itertools.product((10, 20, 30, 45, 60, 90), (10, 20, 40), (.3, .4, .5), (.1, .2, .3), (.7, .85, 1.), (0., .85)))); kw = dict(zip(("trend", "halflife", "target", "band", "cap", "brake"), gr.T))
    X, W = run(D, P, G.index, **kw); days = X.index; bill = e.bill_daily(D["tbill"], days, e.BASE); me = int(np.flatnonzero((gr == (30, 20, .4, .2, .85, .85)).all(1))[0])
    wd = pd.DataFrame(W, index=np.repeat(days, 4)); T = pd.DataFrame(gr, columns=list(kw))
    for nm, w in (("2015-2025", LONG), ("2020-2025", SHORT)):
        C, _ = run(D, P, G.index, always=wd[w[0]:w[1]].mean().to_numpy(), halflife=kw["halflife"]); x = X[w[0]:w[1]]; b = bill[x.index].to_numpy()[:, None]; ex = x.to_numpy() - b; c = C[w[0]:w[1]].to_numpy(); df = x.to_numpy() - c
        S = sharpe(ex); Sd = sharpe(df); gg = growth(x); T["growth " + nm] = gg; T["fall " + nm] = fall(x); T["sharpe above cash " + nm] = S; T["growth over constant size " + nm] = gg - growth(c)
        o = dict(mint=dict(growth=round(gg[me], 2), sharpe_above_cash=round(S[me], 3), rank_by_growth=int((gg > gg[me]).sum() + 1), rank_by_sharpe=int((S > S[me]).sum() + 1), middle_growth=round(float(np.median(gg)), 2), middle_sharpe=round(float(np.median(S)), 3), growth_5_95=np.percentile(gg, [5, 95]).round(1).tolist(), sharpe_spread_on_grid=round(float(S.std()), 3), constant_size_growth=round(float(growth(c)[me]), 2), constant_size_sharpe=round(float(sharpe(c - b)[me]), 3), sharpe_of_gain_over_constant=round(float(Sd[me]), 3), spread_of_that_on_grid=round(float(Sd.std()), 3)))
        cc = np.corrcoef(ex[:, ::4].T); ev = np.linalg.eigvalsh(cc); o["effective_number_of_different_rules_in_grid"] = round(float(ev.sum()**2 / (ev**2).sum()), 2); cc = np.corrcoef(df[:, ::4].T); ev = np.linalg.eigvalsh(cc); o["same_for_timing_part"] = round(float(ev.sum()**2 / (ev**2).sum()), 2)
        o["overfit"] = {lab: {s: cscv(z, s) for s in (8, 12, 16)} for lab, z in (("above T-bills", ex), ("above constant size", df))}
        o["reality"] = {lab: {L: reality(z, L) for L in (30, 91, 182)} for lab, z in (("above T-bills", ex), ("above constant size", df))}
        o["deflated"] = {lab: {f"spread {sd:.2f}": {N: dict(luck=round(emax(N, sd), 2), chance_real=round(dsr(z[:, me], N, sd), 3)) for N in (10, 30, 100, 338, 1000)} for sd in (float(z0.std()), .2, .4, .6)} for lab, z, z0 in (("above T-bills", ex, S), ("above constant size", df, Sd))}
        R[nm] = o
    # forward figure: prior for the true Sharpe above cash of trend books, then the past as evidence
    x = X[me][LONG[0]:LONG[1]]; b = bill[x.index]; yrs = len(x) / 365; s = R["2015-2025"]["mint"]["sharpe_above_cash"]; vol = float(x.std() * 365**.5); g2 = np.random.default_rng(7); xe = (x - b).to_numpy(); se = float(np.std([sharpe(xe[blocks(g2, len(xe), 91)]) for _ in range(3000)])); fw = {}
    gro = lambda s, v: 100 * (np.exp(np.log(1.035) + s * v - v * v / 2) - 1)
    for lab, mu, tau in (("sceptic: other trend rules, .3 (.3)", .3, .3), ("middle: .5 (.4)", .5, .4), ("open mind: .5 (.6)", .5, .6), ("nothing known: 0 (.4)", 0, .4)):
        k = tau**2 / (tau**2 + se**2); m = mu + k * (s - mu); sd = np.sqrt(k) * se; fw[lab] = dict(sharpe=round(m, 2), error=round(float(sd), 2), growth=round(gro(m, vol), 1), growth_10_90=[round(gro(m - 1.28 * sd, vol), 1), round(gro(m + 1.28 * sd, vol), 1)], one_in_ten_five_year_result_below=round(gro(m - 1.28 * np.sqrt(sd**2 + 1 / 5), vol), 1))
    for lab, m in (("past taken at face value", s), ("grid out-of-sample Sharpe of the best rule", R["2015-2025"]["overfit"]["above T-bills"][12]["sharpe_out"]), ("less luck of 100 trials, spread .2", s - emax(100, .2)), ("less luck of 338 trials, spread .4", s - emax(338, .4)), ("half the past", s / 2), ("constant size only, no skill", R["2015-2025"]["mint"]["constant_size_sharpe"])): fw[lab] = dict(sharpe=round(m, 2), growth=round(gro(m, vol), 1))
    R["forward"] = dict(cash_assumed=3.5, swings=round(100 * vol, 1), error_of_past_sharpe_91_day_blocks=round(float(se), 2), error_if_days_were_independent=round(1 / yrs**.5, 2), views=fw)
    T.round(3).to_csv(sys.argv[2], index=False); json.dump(R, open(sys.argv[1], "w"), indent=1); print(json.dumps(R))
