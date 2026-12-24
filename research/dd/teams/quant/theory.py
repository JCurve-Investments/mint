"""Part B: which Sharpe ratio (above T-bills) does a return / worst-fall pair need over 10 years? Yearly return = long-run compound growth. Borrowing above size 1 is free here, so this is a best case."""
from cands import *
from scipy.optimize import brentq
N, T, RF = 4000, 3640, .02; rng = np.random.default_rng(11); M = real(); c = rf(M); b = account(M, mint(M)); ex = (b - c).values; z = (ex - ex.mean()) / ex.std(); cc = RF / 365
g = rng.standard_normal((N, T)).astype(np.float32); st = rng.integers(0, len(z) - 91 + 1, (N, T // 91)); h = z[(st[..., None] + np.arange(91)).reshape(N, -1)].astype(np.float32)
def path(Z, S, k): return cc + k * (Z + S / 365 ** .5)                                        # k = daily volatility
def growth(z0, S, k): return np.log1p(np.maximum(path(z0, S, k), -.99)).mean() * 365
def falls(Z, S, k): return mdd(np.maximum(path(Z, S, k), -.99))
def size_for(z0, S, cg):
    ks = np.linspace(.0005, .06, 120); v = np.array([growth(z0, S, k) for k in ks]); i = np.flatnonzero(v >= np.log1p(cg)); return np.nan if not len(i) else ks[0] if i[0] == 0 else brentq(lambda k: growth(z0, S, k) - np.log1p(cg), ks[i[0] - 1], ks[i[0]])
grid = np.r_[1.:4.01:.25, 4.5:12.01:.5]; W = {"normal_days": (g, g[:200].ravel()), "mint_days_in_blocks": (h, z)}; o = {}; Q = {"typical (1 in 2 do better)": .5, "lucky (1 in 4 do better)": .25, "fairly safe (3 in 4 do better)": .75}
for nm, (Z, z0) in W.items():
    F = {}
    for S in grid: k = size_for(z0, S, .25); F[S] = np.full(N, np.nan) if np.isnan(k) else falls(Z, S, k)
    q = {a: np.array([np.quantile(F[S], p) if np.isfinite(F[S]).all() else np.nan for S in grid]) for a, p in Q.items()}; r = o[nm] = dict(sharpe_needed_for_25pct={}, fall_at_25pct={})
    for d in (.15, .10, .075, .05): r["sharpe_needed_for_25pct"][f"fall_{100*d:g}"] = {a: (float(np.interp(-np.log(d), -np.log(v[np.isfinite(v)]), grid[np.isfinite(v)])) if np.nanmin(v) < d else f"above {grid[-1]:g}") for a, v in q.items()}
    for S in (1., 1.5, 1.75, 2., 2.5, 3., 4., 5., 6.): r["fall_at_25pct"][f"{S:g}"] = dict(typical=100 * float(np.median(F[S])), chance_below={f"{100*d:g}": float((F[S] < d).mean()) for d in (.15, .10, .075, .05)}) if S in F else None
    show({nm: r})
rows = []
for S in np.arange(1., 6.01, .5):
    row = dict(sharpe=S)
    for nm, (Z, z0) in W.items():
        Zs = Z[:1500]
        for d in (.05, .075, .10, .15): k = brentq(lambda k: np.median(falls(Zs, S, k)) - d, 1e-5, .08, xtol=1e-6); row[f"{nm}_return_at_fall_{100*d:g}"] = round(100 * float(np.expm1(growth(z0, S, k))), 2); row[f"{nm}_volatility_at_fall_{100*d:g}"] = round(100 * k * 365 ** .5, 2)
    rows.append(row)
R = pd.DataFrame(rows); os.makedirs(f"{HERE}/teams/quant/results", exist_ok=True); R.to_csv(f"{HERE}/teams/quant/results/limit_curve.csv", index=False); print(R[[k for k in R if "volat" not in k]].to_string())
# MINT's own Sharpe ratio and its error
sh = lambda x: x.mean(-1) / x.std(-1) * 365 ** .5; o["mint_sharpe"] = {}
for nm, s in (("since_oct_2015", START), ("since_2020", "2020-01-01")):
    for lab, x in (("plain", b[s:].values), ("above_tbills", (b - c)[s:].values)): v = sh(x[boot(len(x), 4000)]); y = len(x) / 365; S = float(sh(x)); o["mint_sharpe"][f"{nm}_{lab}"] = dict(sharpe=S, error_blocks=float(v.std()), error_formula=float(((1 + S * S / 2 / 365) / y) ** .5), range90=[float(np.quantile(v, q)) for q in (.05, .95)], years=y)
S = o["mint_sharpe"]["since_oct_2015_above_tbills"]
# check of the simulation against the known formula for a Brownian path (Magdon-Ismail & Atiya 2004, large T): E fall = 2 s^2/m * (.49088 + .25 ln(m^2 T / 2 s^2))
s_, m_ = .10, .20; T_ = T / 365; e = np.cumsum((g * s_ / 365 ** .5 + m_ / 365).astype(float), 1); pk = np.maximum(np.maximum.accumulate(e, 1), 0); o["formula_check"] = dict(simulated=float((pk - e).max(1).mean()), formula=2 * s_ ** 2 / m_ * (.49088 + .25 * np.log(m_ ** 2 * T_ / 2 / s_ ** 2)), note="Sharpe 2, volatility 10%, arithmetic; daily steps make the simulated fall a little smaller")
o["notes"] = "Sharpe above T-bills; T-bills 2%; 10 years; 4,000 paths (1,500 for the curve); return = compound growth; no borrowing cost, no uncertainty about the Sharpe itself."
# uncertainty about MINT's Sharpe included: draw it from its own error, then ask for 25%
rs = np.random.default_rng(5).normal(S["sharpe"], S["error_blocks"], 400); k0 = size_for(z, S["sharpe"], .25); f = np.concatenate([falls(h[i * 10:i * 10 + 10], s, k0) for i, s in enumerate(rs)]); f0 = falls(h, S["sharpe"], k0)
o["mint_sized_for_25pct"] = dict(volatility=100 * k0 * 365 ** .5, sharpe_known=dict(typical_fall=100 * float(np.median(f0)), one_in_four_worse_than=100 * float(np.quantile(f0, .75)), chance_below={f"{100*d:g}": float((f0 < d).mean()) for d in (.15, .1, .075, .05)}), sharpe_uncertain=dict(typical_fall=100 * float(np.median(f)), one_in_four_worse_than=100 * float(np.quantile(f, .75)), chance_below={f"{100*d:g}": float((f < d).mean()) for d in (.15, .1, .075, .05)}))
show({k: o[k] for k in ("mint_sharpe", "formula_check", "mint_sized_for_25pct")}); put("quant", "theory", o)
