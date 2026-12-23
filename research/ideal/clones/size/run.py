"""Train the bet-size clones with one era hidden at a time, then score the joined unseen record once. usage: run.py train | exam"""
import json, sys, time
import numpy as np
import size as S
POP, GENS, TEAM = 96, 30, 5
span = S.HI - S.LO; U0 = (S.OLD - S.LO) / span; ann = 365 ** .5
sharpe = lambda x: x.mean() / x.std() * ann


def setup(a):
    Q = S.load(a); era, K = S.eras(Q); n = S.go(Q, S.sizes(Q, S.OLD))[1]
    return Q, era, K, np.array([sharpe(n[era == e]) for e in range(K)]), np.array([n[era == e].std() * ann for e in range(K)])


def gains(B, X, tr): Q, era, K, sb, vb = B; return S.many(Q["dec"], Q["ret"], Q["sig"], Q["pk"], Q["rx"], Q["fund"], Q["book"], Q["c"], Q["L"], X, era, tr, sb, vb, S.CAP, S.BAND)


def search(B, tr, seed):
    rng = np.random.default_rng(seed); mu, sd = U0.copy(), np.full(len(U0), .3)
    for g in range(GENS):
        X = np.clip(mu + sd * rng.standard_normal((POP, len(mu))), 0, 1); X[0], X[1] = U0, np.clip(mu, 0, 1)
        G = gains(B, S.LO + X * span, tr)[:, tr]; s = (G + np.minimum(G, 0)).mean(1) - .01 * ((X - U0) ** 2).mean(1)
        el = X[np.argsort(-s)[:12]]; mu = .3 * mu + .7 * el.mean(0); sd = np.maximum(.3 * sd + .7 * el.std(0), .02)
    return S.LO + np.clip(mu, 0, 1) * span


def spike(B, tr):
    """Try 2: the best single spike rule on the training eras."""
    X = np.array([np.r_[S.OLD[:4], k, m, S.OLD[6:]] for k in (1.2, 1.4, 1.6, 1.8, 2.0, 2.5) for m in (0, .25, .5, .75, 1)]); G = gains(B, X, tr)[:, tr]
    return X[int(np.argmax((G + np.minimum(G, 0)).mean(1)))][None]


def team(B, T, tr, cm=1.0):
    """The team's average holding, levelled on the training eras. Each clone runs its own brake; costs are charged on the team's actual trades."""
    Q, era, K, sb, vb = B; m = np.isin(era, np.flatnonzero(tr)); tv = np.sqrt((vb[tr] ** 2).mean()); W = np.zeros(len(era))
    for th in T:
        w, lev = S.sizes(Q, th), 1.0
        for _ in range(4): lev = float(np.clip(lev * tv / (S.go(Q, w, lev, th[8], th[9])[1][m].std() * ann), .1, 10))
        W += S.go(Q, w, lev, th[8], th[9], band=0.0)[0] / len(T)      # wishes without the trade band; the band acts once, on the average
    lev = 1.0
    for _ in range(4): lev = float(np.clip(lev * tv / (S.go(Q, W, lev, 1.0, 1.0)[1][m].std() * ann), .1, 10))
    return S.go(Q, W, lev, 1.0, 1.0, cm=cm)


def train():
    R, t0 = {}, time.time()
    for a in ("btc", "gold"):
        B = setup(a); K = B[2]; R[a] = {}
        for h in list(range(K)) + ["none"]:          # "none" = trained on every era: the version that would ship if the marks pass
            tr = np.arange(K) != (h if h != "none" else -1); T = [search(B, tr, [31, a == "gold", 99 if h == "none" else h, k]) for k in range(TEAM)]
            G = gains(B, np.array(T), tr)[:, tr].mean(1); R[a][str(h)] = dict(clones=[t.tolist() for t in T], train_gain=(100 * G).round(2).tolist()); print(a, h, "training gain, points a year", (100 * G).round(2), round(time.time() - t0), flush=True)
    json.dump(R, open(f"{S.HERE}/out/clones.json", "w"), indent=1)


def yearfall(x, yr): return np.array([1 - np.exp((lambda c: (c - np.maximum(np.maximum.accumulate(c), 0)).min())(np.log1p(x[yr == y]).cumsum())) for y in np.unique(yr)])


def exam(two=False):
    C = None if two else json.load(open(f"{S.HERE}/out/clones.json")); pick = {}; rng = np.random.default_rng(77); O, pool, fall, diff_b, z = {}, {}, {}, [], []
    for a in ("btc", "gold"):
        B = setup(a); Q, era, K, sb, vb = B; m = era >= 0; old, new, new2, H = (np.zeros(len(era)) for _ in range(4)); old2, Ho, no = np.zeros(len(era)), np.zeros(len(era)), np.zeros(len(era)); exact = S.go(Q, S.sizes(Q, S.OLD))[1]
        for h in range(K):
            tr = np.arange(K) != h; T = spike(B, tr) if two else np.array(C[a][str(h)]["clones"]); pick.setdefault(a, []).append(T[0, 4:6].tolist()); i = era == h; hh, n = team(B, T, tr); t = [S.OLD]; h0, n0 = team(B, t, tr); no[i], Ho[i], old2[i] = n0[i], h0[i], team(B, t, tr, 2.0)[1][i]; new[i], H[i] = n[i], hh[i]; new2[i] = team(B, T, tr, 2.0)[1][i]
        o, n = no[m], new[m]; v = o.std() * ann; g = lambda x, y: 100 * (sharpe(y) - sharpe(x)) * x.std() * ann
        eg = [round(g(no[era == e], new[era == e]), 2) for e in range(K)]; q = n * o.std() / n.std(); yr = np.array([d.year for d in Q["days"][m]]); fo, fn = yearfall(o, yr), yearfall(q, yr)
        dd = lambda x: 100 * float(-S.F.maxdd(x[None])[0]); cagr = lambda x: 100 * float(np.prod(1 + x) ** (365 / len(x)) - 1)
        O[a] = dict(gain=round(g(o, n), 2), gain_vs_exact_today=round(g(exact[m], n), 2), era_gain=eg, sharpe=[round(float(sharpe(o)), 2), round(float(sharpe(n)), 2)], excess_return=[round(cagr(o), 2), round(cagr(n), 2)], excess_return_equal_risk=round(cagr(q), 2), worst_fall=[round(dd(o), 1), round(dd(n), 1)],
                    worst_fall_equal_risk=round(dd(q), 1), year_fall=[round(100 * float(fo.mean()), 2), round(100 * float(fn.mean()), 2)], vol=[round(100 * v, 1), round(100 * float(n.std() * ann), 1)], avg_held=[round(float(Ho[m].mean()), 3), round(float(H[m].mean()), 3)],
                    gain_double_costs=round(g(old2[m], new2[m]), 2), corr=round(float(np.corrcoef(o, n)[0, 1]), 3))
        L = 91; N = len(o); nb = N // L + 1; st = rng.integers(0, N - L, (10000, nb)); ix = lambda s: (s[:, None] + np.arange(L)).ravel()[:N]
        diff_b.append(np.array([g(o[j], n[j]) for j in map(ix, st)])); y = rng.integers(0, len(fo), (10000, len(fo))); fall[a] = (fo, fn, fo[y].mean(1), fn[y].mean(1))
    G = .5 * (O["btc"]["gain"] + O["gold"]["gain"]); b = .5 * (diff_b[0] + diff_b[1]); p = float((b - b.mean() >= G).mean())
    rel = 1 - .5 * sum(fall[a][1].mean() / fall[a][0].mean() for a in fall); rb = 1 - .5 * sum(fall[a][3] / fall[a][2] for a in fall)
    M = dict(gain=round(G, 2), se=round(float(b.std()), 2), smallest_reliable_gain=round(2.8 * float(b.std()), 2), p=round(p, 4), fall_reduction_pct=round(100 * float(rel), 1), fall_better_share=round(float((rb > 0).mean()), 4), positive_eras={a: f"{sum(x > 0 for x in O[a]['era_gain'])}/{len(O[a]['era_gain'])}" for a in O})
    M["profit"] = bool(G > 0 and p < (.0125 if two else .025)); M["safety"] = bool(rel >= .10 and (rb > 0).mean() >= (.9875 if two else .975) and G >= 0)
    M["steady"] = bool((sum(x > 0 for x in O["btc"]["era_gain"]) >= 5 or sum(x > 0 for x in O["gold"]["era_gain"]) >= 5) and min(O["btc"]["gain"], O["gold"]["gain"]) >= -.5); M["steady"] = M["steady"] and (not two or O["gold"]["gain"] > 0); M["joins_merge"] = M["steady"] and (M["profit"] or M["safety"])
    if two: M["picked_k_m"] = pick | {f"{a}_all_eras": spike(setup(a), np.ones(setup(a)[2], bool))[0, 4:6].tolist() for a in O}
    json.dump(dict(marks=M, assets=O), open(f"{S.HERE}/out/exam{'2' if two else ''}.json", "w"), indent=1); print(json.dumps(dict(marks=M, assets=O), indent=1))


if __name__ == "__main__": {"train": train, "exam": exam, "exam2": lambda: exam(True)}[sys.argv[1]]()
