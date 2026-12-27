"""After looking (label so): 1. corrections against the REPAIRED rule without brake, so the lock-out does not flatter them; 2. the planner on MINT's own history, description only."""
from lockout import *
def vs(MK, name):
    PP = dict(coin=365, other=252); O = {}
    F = {"PLANNER": lambda r, v, g: planner(r, v, g)[0], "FLOOR, repaired, no brake": lambda r, v, g: runF(r, v, .5 + .5 * signal(r, BASE[g]), BASE[g]["tgt"] / PP[g] ** .5, .85, BASE[g]["fund"] / PP[g], TC[g]["c0"], BASE[g]["lag"], .2, 9., 1., True)[0], "constant risk held": lambda r, v, g: runF(r, v, np.ones_like(r), BASE[g]["tgt"] / PP[g] ** .5, .85, BASE[g]["fund"] / PP[g], TC[g]["c0"], BASE[g]["lag"], .2, 9., 1., True)[0]}
    for k, f in F.items():
        D = {}
        for n, (s, g, sb) in MK.items():
            r = s.values[:, None].astype(float); v = np.maximum(vols(r), 1e-6); a = f(r, v, g)[250:, 0]; b = book(r, v, g, True, (9., 1.))[0][250:, 0]
            if a.std() > 1e-9 and b.std() > 1e-9: D[n] = (pd.Series(a / a.std() - b / b.std(), s.index[250:]), g)
        O[k] = block(D, PP, dict(coin=.5, other=.5))
    print(name, "against the repaired rule without brake:", {k: {g: f"{x['diff']:+.3f}({x['se']:.3f})" for g, x in v.items()} for k, v in O.items()}); return O
def ownhist():
    M = real(); base = mint(M); A = account(M, base); c = rf(M); p = M.p6[:-1]; n = len(p); wb = np.zeros((4, n))
    for h in range(4): q = p[h::4]; r = np.r_[0., q[1:] / q[:-1] - 1][:, None]; W = planner(r, np.maximum(vols(r), 1e-6), "coin")[1][:, 0]; w = np.r_[W[1:], W[-1]]; wb[h] = np.repeat(np.r_[0., w], 4)[4 - h:][:n]
    L = gold_long(); L = L.px[L.dec]; r = L.pct_change().fillna(0).values[:, None]; W = planner(r, np.maximum(vols(r), 1e-6), "other")[1][:, 0]; wg = pd.Series(np.r_[W[1:], W[-1]], L.index); wg = wg.shift(1).reindex(M.days).ffill().fillna(0).values      # decision of session j in force after the close of j+1
    O = {}
    for k, d in {"planner on bitcoin": dict(wb=wb.mean(0), wg=base["wg"]), "planner on gold": dict(wb=base["wb"], wg=wg), "planner on both": dict(wb=wb.mean(0), wg=wg), "floor .5 on both": dict(wb=btc_hold(M, sig=.5 + .5 * btc_sig(M)), wg=gold_hold(M, sig=.5 + .5 * gold_sig(M)))}.items():
        x = account(M, d)
        for w, (a, b) in W_.items(): z = pair(x[a:b], A[a:b], c[a:b]); O[f"{k}, {w}"] = z; print(k, w, "raw", np.round(z["raw"], 2), "equal risk (in the new rule's risk)", np.round(z["equal_risk"], 2), "Sharpe new/MINT", round(z["sharpe_mint"], 2), round(z["sharpe_plain"], 2), "fall new/MINT", round(z["fall_mint"], 1), round(z["fall_plain"], 1))
    # no future: change later prices, earlier planner holdings must not move
    q = p[::4]; r = np.r_[0., q[1:] / q[:-1] - 1][:, None]; W1 = planner(r, np.maximum(vols(r), 1e-6), "coin")[1]; r2 = r.copy(); r2[2500:] = -r2[2500:]; W2 = planner(r2, np.maximum(vols(r2), 1e-6), "coin")[1]; f1, f2 = book(r, np.maximum(vols(r), 1e-6), "coin", True)[1], book(r2, np.maximum(vols(r2), 1e-6), "coin", True)[1]; O["no_future"] = bool(np.array_equal(W1[:2500], W2[:2500]) and np.array_equal(f1[:2500], f2[:2500]) and not np.array_equal(W1, W2)); print("no future data:", O["no_future"]); return O
if __name__ == "__main__":
    import unused, fresh; O = {n: vs(m, n) for n, m in (("old", oldmk()), ("unused", unused.load()[0]), ("fresh", fresh.load()))}; O["mint"] = ownhist(); save("extras", O)
    allm = {**unused.load()[0]}; run(allm, "unused_all", False)
