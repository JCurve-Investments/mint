"""Reserve coins: only the two frozen questions are read."""
from qx import *
import pickle
Z, EV = pickle.load(open(f"{W}/timing_reserve.pkl", "rb")); O = {}
for key in (("TM-BTC1M", 1, "all"), ("TM-BTC1M", 2, "all")): r = joint(Z[key]["coins"], 365); r.pop("draws"); r["p"] = float(st.norm.sf(r["value"] / r["se"])); O["|".join(map(str, key))] = r
v = EV["one month"]["coins"]; ks = sorted(set().union(*[d.index for d in v.values()])); A = sum(d.reindex(ks).fillna(0).values for d in v.values()); g = lambda S: S[..., 1] / np.maximum(S[..., 0], 1) - S[..., 3] / np.maximum(S[..., 2], 1); C = np.random.default_rng(5).multinomial(len(ks), np.ones(len(ks)) / len(ks), 3000); a, e = float(g(A.sum(0))) * 365 ** .5, float(g(C @ A).std()) * 365 ** .5; O["REV1-STATE|one month"] = dict(value=a, se=e, p=float(st.norm.sf(a / e)), markets=len(v)); dump("timing_reserve", O); print(json.dumps(b.clean(O), indent=0))
