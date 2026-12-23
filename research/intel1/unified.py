"""INTEL-1 parts 2 (combined skills, calibration) and 6 (comparison). Made-up future knowledge stays in this file. usage: unified.py skills btc | skills gold | compare"""
from perfect import *
def skills(m):
    B = Bench(m); k = B.k; H = 5; y = y_ahead(B.c, B.v, H); z = nrank(np.where(k, y, np.nan)); mg = nrank(np.where(k, np.abs(y), np.nan)); p = B.c.values; q2 = pd.Series(B.r ** 2); fv = np.sqrt(q2.rolling(21).mean().shift(-21)).ffill().values + 1e-9; sv = np.minimum(np.sqrt(np.mean((B.size * B.v)[k] ** 2)) / fv, .85)
    e = np.flatnonzero(np.diff(np.r_[0, B.on]) == 1); x = np.flatnonzero(np.diff(np.r_[B.on, 0]) == -1); n = min(len(e), len(x)); e, x = e[:n], x[:n]; j = B.k[e]; e, x = e[j], x[j]; n = len(e); res = np.log(p[np.minimum(x + 1, len(p) - 1)] / p[e]); zt = nrank(res / B.v[e]); lose = res < 0; idx = np.zeros(len(p), int) - 1
    for i in range(n): idx[e[i]:x[i] + 1] = i
    O = {}
    for lab, rho in (("perfect", 1.), ("link .30", .3), ("link .10", .1), ("link .05", .05)):
        g = np.random.default_rng([95, 77]); d = noisy(z, rho, g, H); a = noisy(mg, rho, g, H); s = rho * zt + (1 - rho ** 2) ** .5 * g.standard_normal((REP, n)); cut = lose.mean() if rho == 1 else .2
        skip = np.where(idx >= 0, ((s >= np.quantile(s, cut, axis=1, keepdims=True)) * 1.)[:, idx], 1.); vol = np.exp(rho * np.log(sv) + (1 - rho) * np.log(np.maximum(B.size, 1e-9))) if rho == 1 else B.size                        # weak knowledge of volatility adds nothing (part 2)
        gd = 1. if rho >= .3 else .25; dirn = gd * B.size * np.clip(d, -2, 2); f = lambda W: float(B.gain(W)[0]); base = B.on * B.size; R = {"direction": f(base + dirn), "skipping losers": f(base * skip), "size of move (smaller bets)": f(base * np.clip(1 - .25 * a, 0, 2)), "volatility": f(np.atleast_2d(B.on * vol)), "direction + skipping losers": f(base * skip + dirn), "direction + size of move": f(base + dirn * np.clip(1 + .5 * a, 0, 2)), "skipping losers + volatility": f(B.on * vol * skip), "all four": f(B.on * vol * skip + dirn * np.clip(1 + .5 * a, 0, 2))}; O[lab] = R
        if rho < 1:                                                                    # calibration: same forecast, wrong confidence
            best = .25 * rho / .05 if rho < .3 else 1.; O[lab]["calibration of direction"] = {n_: f(base + c * dirn) for n_, c in (("quarter as confident", .25), ("half", .5), ("as set", 1.), ("twice", 2.), ("four times", 4.))}
    save(f"skills_{m}", O)
def compare():
    X = pd.read_parquet(f"{T3}/best.parquet").fillna(0).best["2020-01-01":END - D]; A_ = 365; O = {}
    B = Bench("btc"); W = (B.on * B.size)[None]; k = B.k & (B.c.index >= "2020-01-01"); turn = lambda co: 100 * A_ * bk(B.r, W, B.on, co, .1)[0][k].mean(); units = (turn(0.) - turn(.001)) / .1; O["bitcoin trades a year, times the book"] = units / 1.
    rec = lambda x: dict(per_year=100 * (np.prod(1 + x.values) ** (A_ / len(x)) - 1), sharpe=sh(x, A_), worst_fall=100 * float(np.min(np.cumprod(1 + x.values) / np.maximum.accumulate(np.r_[1, np.cumprod(1 + x.values)])[1:] - 1)), worst_month=100 * float(((1 + x).resample("MS").prod() - 1).min()), by_year={int(y): round(100 * (np.prod(1 + v) - 1), 1) for y, v in x.groupby(x.index.year)})
    t = pd.Series(np.abs(np.diff(W[0], prepend=0)), B.c.index).reindex(X.index).fillna(0); t = t.where(t > .1, 0)
    late = lambda y: 36500 * float(scaled(X["2023":], y["2023":]).mean())                 # years not used to choose anything
    O["current MINT"] = rec(X)
    for sv, nm in ((.0001, "saves 0.01% a trade (the forward test's pass mark)"), (.0002, "saves 0.02%"), (.0004, "saves 0.04%")): y = X + .5 * t * sv; O[f"cheaper orders, {nm}"] = dict(**rec(y), gain=100 * A_ * float((y - X).mean()))
    import options as Op; f = json.load(open(f"{I_}/options_finalist.json")); r, _ = Op.summ(Op.rule("BTC", *f), "2020-06-01", "2025-06-28"); r = r.reindex(X.index).fillna(0); w = .25 * X.std() / r.std(); O["selling dear options with protection added (failed its exam)"] = dict(**rec(X + w * r), gain=36500 * float(scaled(X, X + w * r).mean()), gain_2023_on=late(X + w * r))
    import signals as Sg, profit as Pf; P, Y, V = Sg.panel(); q = json.load(open(f"{I_}/profit_finalist.json"))
    for n in ("all votes", q): o, sk = Pf.variants(P, Y)[n]; b = Pf.book2(o, Y, V, "2019-12-20", "2025-06-30", sk)[0]; z = pd.Series(0., X.index); b.index = pd.DatetimeIndex(b.index) + 7 * D; j = b.index.intersection(z.index); z[j] = b[j].values; w = .25 * X.std() * 7 ** .5 / b.std(); O[f"21-futures signals added: {n} (failed)"] = dict(**rec(X + w * z), gain=36500 * float(scaled(X, X + w * z).mean()), gain_2023_on=late(X + w * z))
    save("compare", O)
if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
