"""Review, AFTER THE EVENT sensitivity (not evidence): does the forward-looking bad-tick filter matter; does the 64-shape buffer overflow; looser shapes.
Re-runs panel.one on exam markets with one line changed; group means and trend fit are taken from the frozen panel. usage: chk_variants.py"""
import os, sys, re, tempfile, importlib.util
T = "/home/user/mint/research/tech1/patterns"; sys.path.insert(0, T); os.chdir("/tmp/rev")
from study import *
NOF = ("d = d[~bad].reset_index(drop=True)", "BADN.append(int(bad.sum())); d = d.reset_index(drop=True)")
V = {"frozen": ([], []), "no bad-tick filter": ([NOF], []), "buffer 512 instead of 64": ([], [("np.zeros((64, 12))", "np.zeros((512, 12))"), ("na < 64", "na < 512")]),
     "looser shapes": ([], [("<= .25 * h: cand", "<= .4 * h: cand"), ("- lo <= .3 * H and abs(b - d) <= .4 * H", "- lo <= .45 * H and abs(b - d) <= .6 * H"), ("abs(a - e) <= .35 * H and abs(b - d) <= .4 * H", "abs(a - e) <= .5 * H and abs(b - d) <= .6 * H"), ("abs(dh) <= .2 * H and dl > .25 * H", "abs(dh) <= .3 * H and dl > .15 * H"), ("dh < -.15 * H and dl > .15 * H", "dh < -.1 * H and dl > .1 * H"), ("sh < 1.3 * sl", "sh < 1.1 * sl"), ("pole >= 5 * atr[s]", "pole >= 4 * atr[s]")])}
def work(a):
    nm, items = a; ed, dd = V[nm]; s = open(f"{T}/detect.py").read(); n = 0
    for x, y in dd: assert x in s, x; s = s.replace(x, y)
    s = s.replace("@njit(cache=True)", "@njit"); D = {}; exec(compile(s, "detect_v", "exec"), D); p = open(f"{T}/panel.py").read().split("def build")[0].replace("from detect import *", "")
    for x, y in ed: assert x in p, x; p = p.replace(x, y)
    G = dict(D); G["BADN"] = []; exec(compile(p, "panel_v", "exec"), G); o = [G["one"](i) for i in items]; o = [x for x in o if x]
    return pd.concat([x[0] for x in o]), pd.concat([x[1] for x in o]), sum(G["BADN"])
if __name__ == "__main__":
    P = pd.read_parquet(f"{R}/panel.parquet"); B = trend_fit(P); ga = (P.y10 - P.y10x).groupby([P.grp, P.date]).mean().rename("gm"); del P
    d = load(); d = d[(d.role == "e")]; items = [x for x in d.groupby(["m", "kind", "role"])]; print("exam markets", len(items), "too short (<300 rows) coins", sum(len(g) < 300 for k, g in items if k[1] == "coin"), "of", sum(k[1] == "coin" for k, g in items))
    for nm in (sys.argv[1:] or list(V)):
        with Pool(2) as pool: L = pool.map(work, [(nm, items[i::2]) for i in range(2)])
        Q = pd.concat([x[0] for x in L]); E = pd.concat([x[1] for x in L]); Q["grp"] = Q.kind; Q = Q[split(Q, "exam")].merge(ga, left_on=["grp", "date"], right_index=True, how="left"); Q["y10x"] = Q.y10 - Q.gm; X = np.c_[np.ones(len(Q)), Q[FACTS].fillna(0).values]; Q["y10a"] = 0.
        for g in Q.kind.unique(): j = (Q.kind == g).values; Q.loc[j, "y10a"] = Q.y10x.values[j] - X[j] @ B[g, "y10x"]
        a = attach(Q, E, 2); a = a[(a["pat"] < 16) & (a.brk == 1)]; mo = a.date.dt.strftime("%Y%m").values; net = 100 * (a.dir * a.raw10 - 2 * a.kind.map(COST)); f = lambda t: f"{t['mean']:+.4f} se {t['se']:.4f} p {t['p']:.3f}"; h = holm({NAMES[p]: boot((a.dir * a.y10a)[a["pat"] == p].values, mo[a["pat"] == p], 3000)["p"] for p in range(16)})
        print(f"\n{nm}: dropped-row count {sum(x[2] for x in L)}, n {len(a)}, trend-corrected {f(boot((a.dir * a.y10a).values, mo))} | no corr. {f(boot((a.dir * a.y10x).values, mo))} | net% {f(boot(net.values, mo))} | false breaks {a.false_break.mean():.3f} | smallest Holm {min(h, key=h.get)} {min(h.values()):.2f}", flush=True)
        if nm == "frozen":
            z = a.volume if "volume" in a else a.vol_break
            for q, k in (("AFTER EVENT volume over 1.5x average on breakout day", z > np.log(1.5)), ("volume under average", z < 0), ("quality above median and larger scale", (a.quality > a.groupby("pat").quality.transform("median")) & (a.k == 3)), ("shape of 30+ bars", a.length >= 30), ("break day of 1+ own daily volatility", a.dir * a.r5 * 5 ** .5 > 1)):
                k = k.values; print("   ", q, "n", k.sum(), "| a", f(boot((a.dir * a.y10a).values[k], mo[k])), "| no corr", f(boot((a.dir * a.y10x).values[k], mo[k])), "| net%", f(boot(net.values[k], mo[k])))
