"""TRACK-2 part C5: what N unrelated small streams of a given true quality would do to MINT; and a check that our shrinking predicts later years. usage: plan.py -> out/plan.json"""
from together import *
def paths(n=1500, T=3650, L=91, seed=11):
    g = np.random.default_rng(seed); k = T // L + 1; a = g.integers(0, len(b_) - L, (n, k)); return b_[(a[..., None] + np.arange(L)).reshape(n, -1)[:, :T]].astype(np.float32)
if __name__ == "__main__":
    B = paths(); sg = float(b_.std()); y_ = 365 ** .5; O = {}; g = np.random.default_rng(12); e = (g.standard_normal(B.shape) * 1.).astype(np.float32)
    tb = .03 / 365                                                                                      # interest on the part of the account left in T-bills when the size is cut
    def stats_(x, size):
        z = size * x + (1 - size) * tb; q = np.cumsum(np.log1p(z), 1); r = np.expm1(q[:, -1] / 10); f = 1 - np.exp((q - np.maximum(np.maximum.accumulate(q, 1), 0)).min(1)); return r, f
    for lvl, ann_ in (("past level", None), ("plan of 14% a year", .14)):
        base = B - (0 if ann_ is None else float(b_.mean() - (np.log(1 + ann_) / 365 + sg ** 2 / 2))); srm = float(base.mean() / sg * y_); T_ = {}
        for name, SR in [("MINT alone", 0.)] + [(f"{n} streams of {x}", x * n ** .5) for x in (.1, .2, .3, .5) for n in (5, 10, 20)]:
            k = min(SR / srm, .3) if SR else 0.; x = base + k * sg * (e + SR / y_) if k else base; x = (x * (1 / (1 + k * k) ** .5)).astype(np.float32); best = None
            for size in (1., .8, .6, .5):
                r, f = stats_(x, size); h = float(((r >= .25) & (f < .10)).mean()); row = dict(size=size, year=100 * float(np.median(r)), typical_fall=100 * float(np.median(f)), bad_fall_1_in_20=100 * float(np.quantile(f, .95)), chance_25_and_under_10=h)
                if size == 1.: full = row
                best = row if best is None or h > best["chance_25_and_under_10"] else best
            T_[name] = dict(streams_together=SR, added_risk=k, full_size=full, best_size=dict(size=best["size"], chance=best["chance_25_and_under_10"]))
        for v in T_.values(): v["extra_points_full_size"] = v["full_size"]["year"] - T_["MINT alone"]["full_size"]["year"]
        O[lvl] = T_
    # does a shrunken estimate made on earlier years foretell later years? all parts, three cuts
    O["foretelling"] = {}
    for cut in (2019, 2021, 2023):
        p, q = yr < cut, yr >= cut; a, s, _, o1 = rate(Z, S, b_, p); a2, s2, _, o2 = rate(Z, S, b_, q); k = o1 & (o2 | (S[q].sum(0) > 500)); m, t_ = prior(a[k], s[k]); f = post(a[k], s[k], m, t_)[0]; y = a2[k]; top = np.argsort(-f)[:29]; O["foretelling"][str(cut)] = dict(parts=int(k.sum()), rank_link=float(st.spearmanr(a[k], y)[0]), best_29_before=float(a[k][top].mean()), best_29_shrunken=float(f[top].mean()), best_29_after=float(y[top].mean()), all_after=float(y.mean()))
    json.dump(clean(O), open(f"{H}/out/plan.json", "w"), indent=1)
    for l in ("past level", "plan of 14% a year"):
        for n, v in O[l].items(): f = v["full_size"]; print(l[:4], f"{n:20s} k {v['added_risk']:.2f} yr {f['year']:.1f} ({v['extra_points_full_size']:+.1f}) fall {f['typical_fall']:.1f}/{f['bad_fall_1_in_20']:.1f} hit {v['best_size']['chance']:.2f}@{v['best_size']['size']}")
    print(O["foretelling"])
