#!/usr/bin/env python3
"""MI-1 Track C2: how much do the Mantra (13 Apr 2025) and Terra (May 2022) collapses carry? Written after seeing the outliers."""
import sys; sys.argv = ["x"]
import json, warnings, numpy as np
import panel as P, run as R, attack as A
warnings.filterwarnings("ignore"); e = A.alt(R.prep("net")); o = {}
for nm, k in (("without_1_OM_move", ~((e.coin == "OMUSDT") & (e.y > 50))), ("without_OM_and_LUNA", ~e.coin.isin(["OMUSDT", "LUNAUSDT"]))):
    x = e[k]; d = x[x.s < 0]; o[nm] = {"P1": R.q(x, "P1"), "P2": R.q(x, "P2"), "P1_down_moves": R.q(d, "P1")}
    for h in (4,): z = A.alt(R.prep("net", hold=h)); z = z[~z.coin.isin(["OMUSDT", "LUNAUSDT"]) & (z.s < 0)]; o[nm]["P1_down_4h_without_OM_LUNA"] = R.q(z, "P1")
d = e[e.s < 0]; o["P1_down_winsor"] = R.q(d, "P1", d.y.clip(*d.y.quantile([.01, .99])))
z5 = A.alt(R.prep("net", 5.0)); o["z5_thin_without_OM_LUNA"] = R.q(z5[~z5.coin.isin(["OMUSDT", "LUNAUSDT"])], "P2"); json.dump(o, open(f"{P.OUT}/attack3.json", "w"), indent=1, default=float); R.show(o)
