"""Is the rule's reward lower while the brake is on? old | unused; and Bitcoin, gold. State from the brake's own index, returns of the rule WITHOUT brake."""
from test import *
@njit(cache=True)
def state(o, dd):
    e = pk = 1.; s = np.zeros(len(o), np.int64)
    for t in range(len(o)):
        e *= 1 + o[t]; pk = max(pk, e); s[t] = e < (1 - dd) * pk
    return s
def clue(MK, dd=.15):
    D = {k: {} for k in ("on", "off", "gap")}; sh = {"coin": [], "other": []}
    for n, (s, g, sb) in MK.items():
        r = s.values[:, None].astype(float); v = np.maximum(vols(r), 1e-6); o = rule(r, v, g, 0., 1., (9., 1.))[0][:, 0]; b, W = rule(r, v, g); st = state(W[:, 0] * r[:, 0], dd); i = np.arange(250, len(r) - 2); held = W[i + 2, 0] > 0; y = o[i + 2] / max(o[250:].std(), 1e-9); on = st[i] == 1
        if on.sum() < 60 or (~on).sum() < 60: continue
        sh[g].append(on.mean()); d = s.index[i]; D["on"][n] = (pd.Series(y[on], d[on]), g); D["off"][n] = (pd.Series(y[~on], d[~on]), g); D["gap"][n] = (pd.Series(np.where(on, y * len(i) / on.sum(), -y * len(i) / (~on).sum()), d), g)
    PP = dict(coin=365, other=252); return dict({k: block(v, PP, dict(coin=.5, other=.5)) for k, v in D.items()}, share_of_days_on={g: float(np.mean(x)) for g, x in sh.items() if x}, markets={g: len(x) for g, x in sh.items()})
if __name__ == "__main__":
    if sys.argv[1] == "old":
        import fit; MK = {}
        for k, (s, ppy, kd) in fit.old().items(): r = s.pct_change().dropna(); MK[k] = ((r - (0 if kd == "coin" else .015 / 252)).replace([np.inf, -np.inf], 0), "coin" if kd == "coin" else "other", kd)
        MK = {k: x for k, x in MK.items() if len(x[0]) > 400}
    else: import unused; MK, _ = unused.load()
    O = clue(MK); save("brakeclue_" + sys.argv[1], O); print(json.dumps(clean(O), indent=1))
