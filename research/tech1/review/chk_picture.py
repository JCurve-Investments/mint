"""Review: refit the picture reader exactly as frozen (exam settings) and KEEP the scores, so the claimed link can be taken apart.
Run from review/ with E8_RAW set. Writes /tmp/rev/pic.parquet only."""
import os, sys
P_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "patterns"); os.chdir("/tmp/rev"); sys.path.insert(0, os.path.abspath("/home/user/mint/research/tech1/patterns"))
import picture as K
from picture import *
SC = {}
orig = K.link
def run():
    P, G = data(); tr, te = split(P, "practice").values, split(P, "exam").values
    Z = {k: v for k, v in raw().items()}; ok = (P.i.values >= 260) & P.liquid.values & np.isfinite(P.ya.values); a = np.flatnonzero(tr & ok); b = np.flatnonzero(te & ok); day = P.date.values.astype("datetime64[D]").astype(int); a = a[(day[a] + pd.factorize(P.m.values[a])[0]) % 5 == 0]; b = b[day[b] % 7 == 6]
    y = P.ya.values.clip(-3, 3); D = P.iloc[b][["m", "kind", "date", "seg", "i", "ya", "y10x", "y5x", "raw10", "vol", "vol_break", "turn50"] + FACTS].copy(); D["row"] = b
    N = P[NUM].values; D["s_num"] = HR(max_iter=150, learning_rate=.04, max_leaf_nodes=16, min_samples_leaf=500, l2_regularization=20, random_state=0).fit(N[a], y[a]).predict(N[b])
    c, h, l = Z["c"], Z["h"], Z["l"]; D["r1"] = (c[b] - c[b - 1]) / D.vol.values; D["loc"] = np.where(h[b] > l[b], (c[b] - l[b]) / np.maximum(h[b] - l[b], 1e-9), .5); D["flatbar"] = (h[b] <= l[b] + 1e-9) * 1.; v = Z["v"]; D["novol"] = np.array([v[e - 59:e + 1].max() - v[e - 59:e + 1].min() < 1e-6 for e in b]) * 1.
    for s in range(2): D[f"s{s}"] = score(Z, b, train(Z, a, y[a], seed=s, ep=3)); D.to_parquet("/tmp/rev/pic.parquet"); print("seed", s, flush=True)
run()
