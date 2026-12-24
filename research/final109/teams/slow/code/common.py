"""FINAL-109 slow team, shared parts. Run from /tmp/work/f109_slow with E8_RAW and ENGINE_ROOT set."""
import sys, os, json, glob
sys.path.insert(0, "/home/user/mint/research/resolve153/teams/info/code"); sys.path.insert(0, "/home/user/mint/research/final109")
import lib, a_fut as A; from lib import *; import status as S
F = f"{RAW}/f109_slow"; O = "/tmp/work/f109_slow/out"; os.makedirs(O, exist_ok=True); lib.OUT = A.OUT = O
def rd(f): x = pd.read_csv(f, index_col=0, parse_dates=True, na_values="."); return cut(x)
def fr(s): return pd.to_numeric(rd(f"{F}/fred/{s}.csv").iloc[:, 0], errors="coerce").dropna()
def yy(s): return rd(f"{F}/y/{s}.csv")
def truehold(z, r, cost, hold=5, late=1):
    """z in standard units known at the end of its date; position is the mean of the last `hold` clues, constant risk. Returns gross, net, net at doubled cost, turnover."""
    r = r.fillna(0); z = z.reindex(r.index).ffill(limit=5).clip(-2.5, 2.5); v = (r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5
    h = (z * .10 / 365 ** .5 / v).clip(-1.5, 1.5).fillna(0).rolling(hold, min_periods=1).mean().shift(1 + late).fillna(0); t = h.diff().abs().fillna(0); g = h * r; return g, g - t * cost, g - 2 * t * cost, t
def show(n, x, ppy, L=91): q = res.sr(x, ppy, L); print(f"  {n}: SR {q['sr']:+.3f} ({q['se']:.3f}) p {q['p']:.4f} years {q['years']:.1f}"); return q
def dump(n, d): json.dump(b.clean(d), open(f"{O}/{n}.json", "w"), indent=1)
