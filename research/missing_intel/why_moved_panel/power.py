#!/usr/bin/env python3
"""MI-1 Track C2: counts, effective clusters and smallest detectable effects, BEFORE any post-move return.
Noise is measured on pseudo-outcomes: the 24 h return 7, 14, 21 and 28 days BEFORE each move, signed by the move."""
import json, numpy as np, pandas as pd
import panel as P, stats as S
o = {}; F = {"P1": ["FORCED", "INFO", "THIN"], "P2": ["THIN", "INFO", "FORCED"]}
for m in ("net", "raw"):
    e = P.label(P.events(m)); e = e[e.coin != "BTCUSDT"].reset_index(drop=True); R = {}
    ps = [S.outcome(e, *S.fwd(e, shift_days=k)) for k in (7, 14, 21, 28)]
    for t in F:
        for how in ("move", "sqrt", "day"):
            A = []
            for y in ps:
                q = np.isfinite(y) & (e.hasoi.values if t == "P1" else True); x = e[q]; X = S.mat(x, F[t]); fr, yr = S.fwl(X, y[q], S.weights(x, how)); g = S.codes(x.week)
                c, se, ge = S.crse(fr, yr, g); A.append((se, S.crse(fr, yr, S.codes(x.day))[1], S.crse(fr, yr, np.arange(len(x)))[1], ge, S.crse(fr, yr, S.codes(x.day))[2], y[q].std(), c / se, len(x), x[F[t][0]].sum(), g.max() + 1))
            a = np.mean(A, 0); R[f"{t}_{how}"] = dict(n=int(a[7]), n_class=int(a[8]), weeks=int(a[9]), eff_weeks=a[3], eff_days=a[4], se_week=a[0], se_day=a[1], se_if_independent=a[2], sd_pseudo=a[5], t_pseudo=[round(z[6], 2) for z in A], mde_p05=2.49 * a[0], mde_campaign=3.7 * a[0])
    o[m] = dict(R, moves=len(e), per_year=e.groupby(e.t.dt.year).size().to_dict(), classes={k: int(e[k].sum()) for k in ("INFO", "FORCED", "THIN", "NOID", "hasoi")}, forced_and_thin=int((e.FORCED & e.THIN).sum()), sd_fwd_pct=float(100 * (e.sig * 24 ** .5).mean()), sd_fwd_pct_median=float(100 * (e.sig * 24 ** .5).median()), mean_abs_move_pct=float(100 * (e.z.abs() * e.sig).mean()))
json.dump(o, open(f"{P.OUT}/power.json", "w"), indent=1, default=float)
for m in o:
    print(m, {k: v for k, v in o[m].items() if k[0] != "P"})
    for k, v in o[m].items():
        if k[0] == "P": print("  ", k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
