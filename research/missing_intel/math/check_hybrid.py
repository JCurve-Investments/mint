"""Two suspected errors in research/hybrid/engine/hybrid.py, reproduced by patching the source text in memory (file untouched).
B1 positions(): the drawdown brake marks equity with ret_exec[i-1]; for gold (fill one session later) that return is not known at i.
B2 walk(mode='regime'): the shrink-to-pooled prior multiplies by P['sd']/P['sd'] (=1), so units are not converted.
Also: false-open rate of skill_gate under a known null (overlapping 5-session labels treated as independent)."""
import inspect, json, math, sys
import numpy as np
from lib import HERE, ROOT, sim, phase2, u3
sys.path.insert(0, ROOT + "/research/hybrid/engine"); import hybrid as Hy
def patched(fn, a, b):
    s = inspect.getsource(fn); assert s.count(a) == 1, (fn, s.count(a)); g = dict(vars(Hy)); exec(s.replace(a, b), g); return g[fn.__name__]
pos_fix = patched(Hy.positions, "eq *= 1 + w[i - 1] * np.nan_to_num(D.ret_exec[i - 1])", "eq *= 1 + _credit(D, w, i)")
def _credit(D, w, i):
    if not D.decide[i]: return 0.0
    m = np.searchsorted(D._idx, i) - 1 - D.cfg["lag"]
    return 0.0 if m < 0 else w[D._idx[m]] * np.nan_to_num(D.ret_exec[D._idx[m]])
pos_fix.__globals__["_credit"] = _credit
walk_fix = patched(Hy.walk, 'np.r_[P["w"][0], P["w"][1:] * P["sd"] / P["sd"]]', "_prior(P, X, rr)")
def _prior(P, X, rr):
    mu, sd = np.nanmean(X[rr], 0), np.nanstd(X[rr], 0); sd[~np.isfinite(sd) | (sd == 0)] = 1; mu[~np.isfinite(mu)] = 0
    b = P["w"][1:]; return np.r_[P["w"][0] + b @ ((mu - P["mu"]) / P["sd"]), b * sd / P["sd"]]
walk_fix.__globals__["_prior"] = _prior
out = {}
for a in ("gold", "btc"):
    D = sim.Data(a, start=u3.START[a]); D._idx = np.flatnonzero(D.decide); i0, i1 = phase2.window(D); F, hv = Hy.features(D); Ff, _ = Hy.features(D, frozen_components=True)
    S = {"HYB": Hy.walk(D, F, list(F), "quarterly"), "HYBF": Hy.walk(D, Ff, list(Ff), "frozen"), "REGIME": Hy.walk(D, F, list(F), "regime")}
    if a == "gold": S["REGIME_priorfix"] = walk_fix(D, F, list(F), "regime")
    r = {}
    for k, s in S.items():
        g = Hy.skill_gate(D, s); w0 = Hy.positions(D, s, hv, gate=g)[0]; w1 = pos_fix(D, s, hv, gate=g)[0]
        m = [sim.metrics(D, sim.run(D, w, k, band=.1)) for w in (w0, w1)]; n = [sim.run(D, w, band=.1)["net"][i0:i1] for w in (w0, w1)]
        r[k] = dict(gate_open=round(float(g[i0:i1][D.decide[i0:i1]].mean()), 3), published_rule={x: m[0][x] for x in ("total_pct", "sharpe", "maxdd_pct")}, brake_known_only={x: m[1][x] for x in ("total_pct", "sharpe", "maxdd_pct")},
                    days_weight_differs=int((np.abs(w0 - w1) > 1e-9)[i0:i1].sum()), diff_pct_yr=round(float((n[1] - n[0]).mean() * 36500), 3))
    # null gate: real forecasts, outcomes replaced by iid noise -> 5-day overlapping sums, no skill by construction
    s = S["HYB"]; rng = np.random.default_rng(1); m = s["mu_z"][D._idx]; m = m[np.isfinite(m)]; N = len(m); rk = lambda x: np.argsort(np.argsort(x)); op, op1 = [], []
    for _ in range(300):
        e = rng.standard_normal(N + 5); z5 = np.convolve(e, np.ones(5), "valid")[:N]; z1 = e[:N]
        for t in range(250, N, 60):
            q = slice(t - 250, t); op.append(np.corrcoef(rk(m[q]), rk(z5[q]))[0, 1] * math.sqrt(249) > 1.645); op1.append(np.corrcoef(rk(m[q]), rk(z1[q]))[0, 1] * math.sqrt(249) > 1.645)
    r["null_gate_open_rate"] = dict(overlapping_5d=round(float(np.mean(op)), 3), independent_1d=round(float(np.mean(op1)), 3), nominal=.05)
    out[a] = r; print(a, json.dumps(r, indent=0))
json.dump(out, open(HERE + "/out/check_hybrid.json", "w"), indent=1)
