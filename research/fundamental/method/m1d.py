"""M1 decision check: which adoption rule earns most when 215 overlapping ideas are judged on ten years?"""
from mlib import *
z = np.load("/tmp/work/method/m2.npz", allow_pickle=True); R = z["R0"]; m = len(R); R = .98 * R + .02 * np.eye(m); Lc = np.linalg.cholesky(R + 1e-6 * np.eye(m)); S0, V0, RK = 1.88, 14., 2.8; SEV = (1 / 10) ** .5
def gain(w, a): return V0 * (S0 * V0 + w @ (a * RK)) / np.sqrt(V0 ** 2 + RK ** 2 * w @ R @ w) - S0 * V0
def cap(w): q = RK * np.sqrt(max(w @ R @ w, 1e-12)) / V0; return w * min(1, .3 / q)
def policies(x):
    t = x / SEV; p = st.norm.sf(t); o = {}
    o["nothing"] = np.zeros(m); o["p below .05"] = cap((p < .05) * 1.); o["Holm over all"] = cap((p < .05 / m) * 1.); o["class 2 rule"] = cap(((x > .19) & (chance(x, np.full(m, SEV)) >= .8)) * 1.); o["best ten"] = cap(np.isin(np.arange(m), np.argsort(-x)[:10]) * 1.)
    mu, ta = max(((st.norm.logpdf(x, a, np.hypot(SEV, b_)).sum(), a, b_) for a in np.arange(-.6, .61, .05) for b_ in np.arange(.02, .8, .04)))[1:]
    po = (x * ta ** 2 + mu * SEV ** 2) / (ta ** 2 + SEV ** 2); f = np.where(po > 0, po, 0.); w = f * (V0 / RK) / S0 * 0 + f / RK * 0
    act = np.flatnonzero(f > .02); w = np.zeros(m)
    if len(act): w[act] = np.clip(np.linalg.solve(.5 * R[np.ix_(act, act)] + .5 * np.eye(len(act)), f[act]), 0, None) * (V0 / RK) / S0 * .5          # half the growth-optimal size, book risk share = own reward over MINT's
    o["shrunken value weights"] = cap(w); return o
O = {}
for share in (0, .05, .2):
    for s1 in (.3, .6):
        if share == 0 and s1 == .6: continue
        g = np.random.default_rng(17); rows = []
        for _ in range(400):
            k = g.random(m) < share; a = np.where(k, s1, -.2 + .1 * g.standard_normal(m)); x = a + SEV * (Lc @ g.standard_normal(m)); rows.append({n: gain(w, a) for n, w in policies(x).items()} | {"perfect knowledge": gain(cap(k * 1.), a)})
        d = pd.DataFrame(rows); O[f"useful {share:.0%}, reward for risk {s1}"] = {c: dict(gain=float(d[c].mean()), q05=float(d[c].quantile(.05)), loses=float((d[c] < -.01).mean())) for c in d}; print(share, s1); print(pd.DataFrame(O[f"useful {share:.0%}, reward for risk {s1}"]).T.round(2).to_string())
save("M1_decision", O)
