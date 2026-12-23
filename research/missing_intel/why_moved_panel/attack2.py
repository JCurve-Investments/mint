#!/usr/bin/env python3
"""MI-1 Track C2: attack on the secondary pattern 'thin-volume moves of 4-5+ sigma reverse', found after the main run. Never a pass."""
import sys; sys.argv = ["x"]
import json, warnings, numpy as np, pandas as pd
import panel as P, stats as S, run as R, attack as A  # noqa: E402
warnings.filterwarnings("ignore"); o = {}
for z in (4.0, 5.0):
    e = A.alt(R.prep("net", z)); a = o[f"z{z}"] = {"reg": R.q(e, "P2"), "drop_5_days": A.drop_infl(e, "P2", "day", 5), "drop_3_coins": A.drop_infl(e, "P2", "coin", 3), "winsor": R.q(e, "P2", e.y.clip(*e.y.quantile([.01, .99]))), "day_fe": A.dayfe(e, "P2")}
    a["volume_cut"] = {c: R.q(A.alt(R.prep("net", z, relv_cut=c)), "P2") for c in (.7, .85, 1.15, 1.3, 1.5, 2.0)}; a["delay60"] = R.q(A.alt(R.prep("net", z, delay=60)), "P2"); a["horizon"] = {h: R.q(A.alt(R.prep("net", z, hold=h)), "P2") for h in (1, 4, 72)}
    a["raw_moves"] = R.q(A.alt(R.prep("raw", z)), "P2"); a["halves"] = {h: R.q(e[e.half == h], "P2") for h in (1, 2)}; a["year_mean_y"] = {int(y): [int(len(x)), float(x.y.mean())] for y, x in e[e.THIN].groupby(e.t.dt.year)}
    r = R.rules(e)["P2"]; a["fade"] = {k: r[k] for k in ("gross", "net_x1", "net_x2", "unhedged_net_x1", "fade_all_other_moves", "fade_up_moves", "fade_down_moves")}; a["fade_other"] = dict(cost=r["cost"], half1=r["half1"], half2=r["half2"])
json.dump(o, open(f"{P.OUT}/attack2.json", "w"), indent=1, default=float); R.show(o)
