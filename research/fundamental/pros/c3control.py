"""C3 control: learned weights on made-up months with the real US covariance, no edge or a planted one."""
from core import *
from c3 import engine, region
import c3 as Z3
# controls: US panel's covariance, made-up months; none / a tenth of the factors carry a fixed net monthly mean
H, cost = region(["usa"]); X = H["1990":].dropna(axis=1); X = (X - X.mean()); U, s, Vt = np.linalg.svd(X.values, full_matrices=False); A = (s[:, None] * Vt) / len(X) ** .5; rng = np.random.default_rng(2); q = {}
ix = pd.date_range("1985-01-31", "2025-06-30", freq="ME"); sd = X.std()
for nm, sh in (("none", 0.), ("planted: 15 factors with yearly reward .4 after costs", .4)):
    c = 0; Q = []; W = 30
    for i in range(W):
        Z3._CC.clear()
        Y = rng.standard_normal((len(ix), len(A))) @ A; mu = np.zeros(X.shape[1])
        if sh: j = rng.choice(X.shape[1], 15, False); mu[j] = sh * sd.values[j] / 12 ** .5 + cost[X.columns].values[j]
        n_ = engine(pd.DataFrame(Y + mu, ix, X.columns), cost[X.columns])[1]["2005":]; r = sr(n_, B=500) if n_.std() > 0 else None; Q.append(r["sr"] if r else 0.); c += (r is not None and np.isfinite(r["sr"]) and r["p"] < .05)
    q[nm] = dict(found=c / W, average_sr=float(np.mean(Q)))
O = json.load(open(f"{OUT}/c3.json")); O["C3"]["controls_share_found"] = q; print(q); save("c3", O)
