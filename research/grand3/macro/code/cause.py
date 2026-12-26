"""Causes and controls for part C3."""
import sys, json
sys.argv = ["c3.py", "final"]; exec(open("c3.py").read().split("O = {}\n")[0])
from clues import spf_daily, surprise_index, past_z, day as day_, IND
from trades import side, usd
O = {}; st = pd.read_parquet(RUN + "c3_final_mk.parquet"); a, b = "2008-01-01", "2025-06-30"
# 1 why does the length forecast pay: cost, or markets, or time?
save = pp.copy(); k0 = k.copy()
g_ = pp.copy(); first = np.r_[True, rid[1:] != rid[:-1]]; lastt = np.r_[rid[1:] != rid[:-1], True]; ww = (.10 / np.maximum(T.v * 252 ** .5, .02)).values; g_[first] += (k * ww).values[rid[first]]; g_[lastt] += (k * ww).values[rid[lastt]]
for n in ("length", "direction", "swing_in"):
    D = st["D" + n].values; r = dict(net=compare(D, a, b)); pp = g_; r["before costs"] = compare(D, a, b); pp = save
    mk = T.m.map(pd.Series(np.where(yr >= 2008, D, np.nan)).groupby(T.m).mean()).values; r["only which market (its average size)"] = compare(mk, a, b); r["only when (size less the market's average)"] = compare(1 + D - mk, a, b)
    r["by class"] = {c: compare(np.where(T.cls == c, D, 0), a, b)["sharpe"] - 0 for c in ("fx", "index", "farm", "ind")}; r["take all by class"] = {c: compare(np.where(T.cls == c, 1., 0), a, b)["sharpe"] for c in ("fx", "index", "farm", "ind")}; O["why " + n] = r; print(n, r, flush=True)
# 2 moved clues: the agreement rule with macro clues taken from other years
z, _ = spf_daily(); s3 = surprise_index(); us2 = day_("DGS2", 10).ffill(); u = past_z(us2 - us2.shift(260), 750); g1, g3, e1, e3 = (z.G + z.I) / 2, (s3.G + s3.I.fillna(0)) / 2, (z.G - z.I) / 2, (s3.G - s3.I.fillna(0)) / 2
KEY = [(c, usd(m.rstrip("~")) * (-1 if "~" in m else 1) if c == "fx" else 0) for m, c in zip(T.m, T.cls)]; ser = {}
for kk in set(KEY):
    c, s_ = kk; p = {"index": (e1, e3, -u), "ind": (g1, g3, 0 * u), "gold": ((z.I - z.B) / 2, -s3.G, -u), "farm": (0 * u, 0 * u, 0 * u), "bond": (-g1, -g3, -u), "fx": (-g1 * s_, -g3 * s_, -u * s_)}[c]; ser[kk] = sum(x.fillna(0) for x in p).values / 3
kid = {kk: n for n, kk in enumerate(ser)}; M = np.stack([ser[kk] for kk in ser]); kn = np.array([kid[x] for x in KEY]); real = T[["A1", "A2", "A3"]].astype(float).fillna(0).mean(axis=1).values; assert np.nanmax(np.abs(M[kn, T.i.values] - real)) < 1e-9
Q = CAL[T.i].to_period("Q").astype(str); ok = (yr >= 2008); f0 = int(np.searchsorted(CAL, pd.Timestamp("1998-01-01"))); n1 = N - f0
def diff(A): d = pd.DataFrame(dict(q=Q[ok], n=T.net.values[ok], s=np.sign(A[ok]))).groupby(["q", "s"]).n.mean().unstack(); return float((d[1.] - d[-1.]).mean())
rng = np.random.default_rng(7); r0, m0 = diff(real), compare(np.where(real > 0, 1.5, np.where(real < 0, .5, 1.)), a, b)["points"]; P = []
for _ in range(200):
    j = int(rng.integers(500, n1 - 500)); ix = f0 + (T.i.values - f0 - j) % n1; A = M[kn, ix]; w = norm(book(np.where(A > 0, 1.5, np.where(A < 0, .5, 1.))))[a:b]; P.append((diff(A), float(w.mean() / w.std() * 252 ** .5)))
P = np.array(P); w = norm(book(np.where(real > 0, 1.5, np.where(real < 0, .5, 1.))))[a:b]; O["C3c moved clues"] = dict(net_R=r0, p=float((1 + (P[:, 0] >= r0).sum()) / 201), sd=float(P[:, 0].std()), mean=float(P[:, 0].mean()), sharpe=float(w.mean() / w.std() * 252 ** .5), p_money=float((1 + (P[:, 1] >= w.mean() / w.std() * 252 ** .5).sum()) / 201), money_mean_sd=[float(P[:, 1].mean()), float(P[:, 1].std())]); print(O["C3c moved clues"], flush=True)
O["C3c by clue"] = {c: dict(net_R=round(diff(T[c].astype(float).fillna(0).values), 3), money=compare(np.where(T[c].fillna(0) > 0, 1.5, np.where(T[c].fillna(0) < 0, .5, 1.)), a, b)) for c in ("A1", "A2", "A3")}; print(O["C3c by clue"])
per = {}
for x, y in (("2000", "2007"), ("2008", "2012"), ("2013", "2017"), ("2018", "2021"), ("2022", "2025")): per[f"{x}-{y}"] = compare(np.where(real > 0, 1.5, np.where(real < 0, .5, 1.)), x + "-01-01", y + ("-06-30" if y == "2025" else "-12-31"))["points"]
O["C3c by period"] = per; print(per)
# 3 controls for the forecasting machine: planted link, and no link
y0 = T.net.copy(); rng = np.random.default_rng(8); hid = pd.Series(rng.normal(size=len(T))); T["r126_"] = T.r126; T["last_result_"] = T.last_result; res = {}
for lk in (0., .03, .06):
    T["last_result"] = hid; T["net"] = pd.Series(rng.permutation(y0.values)) + lk * y0.std() * hid; F, D = forecast("net", XN, 2000, 2025); res[str(lk)] = dict(link=ic(F, "net", 2008, 2025)); print("planted", lk, res[str(lk)], flush=True)
O["planted link in net profit (shuffled trades)"] = res; json.dump(O, open("../out/c3_cause.json", "w"), indent=1, default=float)
