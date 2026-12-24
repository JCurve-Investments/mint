"""Averages and joint errors of part A. usage: read_timing.py open|reserve"""
from qx import *
import pickle
part = sys.argv[1] if len(sys.argv) > 1 else "open"; Z, EV = pickle.load(open(f"{W}/timing_{part}.pkl", "rb"))
f = f"{W}/timing_{part}_jump.pkl"
if os.path.exists(f): Z |= pickle.load(open(f, "rb"))[0]
OLDCOIN = ("SCALE1-TIME", "SCALE1-PROOF", "BEHIND-HALF", "BEHIND-.25"); ppy = lambda cl: 365 if cl == "coins" else 252; O = {}
def comb(T, code, lo=None, hi=None):
    T = {("shares" if k == "ushares" else k): dict(v) for k, v in T.items() if k != "ushares"} | {}; return T
def one(key, lo=None, hi=None):
    T = {k: dict(v) for k, v in Z[key].items()}
    if "ushares" in T: T.setdefault("shares", {}).update({f"us_{m}": s for m, s in T.pop("ushares").items()})
    R = {cl: joint(v, ppy(cl), lo, hi) for cl, v in T.items()}; coins_ = R.get("coins"); [r.pop("draws") for r in R.values() if r]
    if key[0] in OLDCOIN: R.pop("coins", None)
    c = classes(R); c["coins_shown"] = coins_; return c
for key in sorted(Z):
    if key[0].startswith("LEN"): O["|".join(map(str, key))] = one(key); continue
    O["|".join(map(str, key))] = one(key)
    if key[1:] == (1, "all"): O[f"{key[0]}|to2014"] = one(key, None, "2015-01-01"); O[f"{key[0]}|from2015"] = one(key, "2015-01-01")
def ev(nm):
    R = {}
    for cl, v in EV[nm].items():
        ks = sorted(set().union(*[d.index for d in v.values()])); A = sum(d.reindex(ks).fillna(0).values for d in v.values()); g = lambda S: S[..., 1] / np.maximum(S[..., 0], 1) - S[..., 3] / np.maximum(S[..., 2], 1); C = np.random.default_rng(5).multinomial(len(ks), np.ones(len(ks)) / len(ks), 3000); s = np.sqrt(ppy(cl)); mk = [g(d.sum().values) for d in v.values()]; R[cl] = dict(value=float(g(A.sum(0))) * s, se=float(g(C @ A).std()) * s, markets=len(v), better=float(np.mean(np.array(mk) > 0)), old=None)
    return classes(R)
for nm in EV: O[f"REV1-STATE|{nm}"] = ev(nm)
dump(f"timing_{part}", O)
for k, v in O.items(): print(f"{k:28s} {v['value']:+.3f} ({v['se']:.3f}) hi {v['hi']:+.3f} | " + "  ".join(f"{i} {r['value']:+.2f}({r['se']:.2f}) {100 * r['better']:.0f}%" for i, r in v["by_class"].items()) + (f" | coins shown {v['coins_shown']['value']:+.2f}({v['coins_shown']['se']:.2f})" if v.get("coins_shown") and "coins" not in v["by_class"] else ""))
