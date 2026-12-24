"""M1 follow-up (added after seeing M1 and M3, exploratory): a real clue inside a bad formula; smaller overlays; MINT after shrinking; years needed."""
from mlib import *
from m1 import base
import m3c_rules as mr
rb, rg, hb, hg, ba, legb = base("real", 300, 41); N, T = rb.shape; v = pd.DataFrame(rb.T).ewm(halflife=20, min_periods=5).std().shift(1).bfill().values.T; y = np.clip(rb / v, -6, 6); cs = np.c_[np.zeros(N), np.cumsum(y, 1)]; F = np.zeros((N, T)); F[:, :T - 5] = (cs[:, 6:] - cs[:, 1:-5]) / 5 ** .5; F = (F - F.mean(1, keepdims=True)) / F.std(1, keepdims=True); X, _ = b._clue(np.random.default_rng(77), N, T, 5, 1.); vb = ba.std(1, keepdims=True); O = {}
for k in (0., .03, .05, .07, .10):
    z = np.clip(k * F + (1 - k * k) ** .5 * X, -2.5, 2.5); zz = np.c_[np.zeros(N), z[:, :-1]]; r = {}
    sm = pd.DataFrame(z.T).ewm(halflife=2).mean().values.T; w = np.clip(np.c_[np.zeros(N), sm[:, :-1]] * .10 / 365 ** .5 / np.maximum(v, 1e-4), -1.5, 1.5); s = w * rb - np.abs(np.diff(w, axis=1, prepend=0)) * .001; acc = {"own book 20%": ba + s * .2 * vb / s.std(1, keepdims=True), "own book 10%": ba + s * .1 * vb / s.std(1, keepdims=True)}
    for f in ("size", "filter"):
        for sc in (1., .5, .25): m = 1 + sc * (b.policy(zz, f) - 1); w = np.minimum(hb * m, .85); q = np.where(hb > 1e-9, w / np.maximum(hb, 1e-9), 1.); acc[f"{f} x{sc}"] = ba + .5 * legb * (q - 1) - .5 * np.abs(np.diff(w - hb, axis=1, prepend=0)) * .001
    d = (zz * y)[:, :T // 91 * 91].reshape(N, -1, 91).mean(2); r["clue test finds it"] = float((d.mean(1) / d.std(1, ddof=1) * d.shape[1] ** .5 > 1.686).mean())
    for nm, a in acc.items(): G = [b.gain(ba[i], a[i], B=500, seed=i) for i in range(N)]; r[nm] = dict(gain=float(np.mean([g["gain"] for g in G])), found=float(np.mean([g["gain"] / g["se"] > 1.645 for g in G])), buried=float(np.mean([g["hi"] <= 0 for g in G])))
    O[f"{k:.2f}"] = r; print(k, {a: (tuple(round(q, 2) for q in x.values()) if isinstance(x, dict) else round(x, 2)) for a, x in r.items()}, flush=True)
save("M1_wrong_formula", O)
R = json.load(open(OUT)); se = {q: R["M1_real"][q]["+1"]["se_bench"] for q in ("stream", "size", "filter")}; Y = {q: {f"+{g}": 10 * (2.487 * s / g) ** 2 for g in (.5, 1, 2, 4)} for q, s in se.items()}; print(Y); save("M1_years_needed_80pct", Y)
ix = pd.date_range("2020-01-01", "2025-06-26"); a = mr.btc_rule(mr.full.btc, 30, .4).reindex(ix).fillna(0); c = mr.gold_rule(mr.gd, 50, 200).reindex(ix).fillna(0); e = R["M3_selection"]["elsewhere"]; kb, kg = e["coin"]["shrunk_own"] / e["coin"]["own_sharpe"], e["macro"]["shrunk_own"] / e["macro"]["own_sharpe"]; m = (b.mint().best.reindex(ix) - mr.rf.reindex(ix)).fillna(0); rest = m.mean() - .5 * a.mean() - .5 * c.mean(); s = m.std(); q = 365 ** .5; sh = dict(mint_above_tbills=float(m.mean() / s * q), from_bitcoin=float(.5 * a.mean() / s * q), from_gold=float(.5 * c.mean() / s * q), from_funding_split_and_rest=float(rest / s * q), keep_bitcoin=kb, keep_gold=kg, shrunk=float((.5 * kb * a.mean() + .5 * kg * c.mean() + rest) / s * q), gold_only_half_shrunk=float((.5 * a.mean() + .5 * kg * c.mean() + rest) / s * q)); print(sh); save("M3_mint_shrunk", sh)
