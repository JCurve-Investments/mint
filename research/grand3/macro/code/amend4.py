"""Amendment 4: C3d, remedies for A5 and A6m, Fed words, crypto rules."""
import sys, json, warnings
warnings.filterwarnings("ignore"); from clues import *; from scipy.stats import norm as nn
O = {}; R, C, K = load()
# C3d
q = []
for s in ("mk", "sh"): T = pd.read_parquet(RUN + f"trades_{s}.parquet"); q.append(T[(T.year >= 1988) & (T.year <= 1999)].assign(s=s))
T = pd.concat(q); A = T[["A1", "A2", "A3"]].astype(float).fillna(0).mean(axis=1); T["sg"] = np.sign(A); T["net"] = T.net.clip(-4, 4); T["Q"] = CAL[T.i].to_period("Q").astype(str)
def dq(T): d = T.groupby(["Q", "sg"]).net.agg(["mean", "size"]).unstack(); m = (d["mean"].get(1.) - d["mean"].get(-1.))[(d["size"].get(1.) >= 5) & (d["size"].get(-1.) >= 5)].dropna(); return dict(net_R=round(float(m.mean()), 4), se=round(float(m.std() / len(m) ** .5), 4), quarters=len(m), p=round(float(nn.sf(m.mean() / (m.std() / len(m) ** .5))), 3), trades=len(T))
O["C3d"] = dict(all=dq(T), markets=dq(T[T.s == "mk"]), shares=dq(T[T.s == "sh"])); print(O["C3d"])
# A5 remedy
a = fred("WALCL"); a.index = a.index + pd.Timedelta(days=2); l = past_z(np.log(a).diff(13), 100).reindex(CAL.union(a.index)).ffill(limit=8).reindex(CAL); l[:"2008-12-31"] = np.nan
S = pd.DataFrame({m: 0 * l if C[m] == "bond" or m in FARM else l for m in C.index}); t = book(S.loc[:"2016-12-31"].reindex(CAL), R.loc[:"2016-12-31"].reindex(CAL), C, K); O["A5 remedy, Fed assets only, to 2016"] = stat(t, None, "2016-12-31"); print(O["A5 remedy, Fed assets only, to 2016"])
if (O["A5 remedy, Fed assets only, to 2016"]["t"] or 0) >= 1: O["A5 remedy final 2017 on"] = stat(book(S, R, C, K), "2017-01-01"); print(O["A5 remedy final 2017 on"])
# Fed words
s = pit.load(L + "fed_fomc.parquet"); s = s[s.series_id == "fed.fomc_statement"].sort_values("release_time_utc"); HARD = "inflation inflationary elevated firm firming firmed tighten tightening increase increases increased raise raised strong stronger strengthened solid robust upside restrictive".split(); SOFT = "weak weaker weakened slow slowed slowing soft softened ease easing eased accommodative accommodation lower lowered decline declined reduce reduced downside subdued stress strains uncertain moderated".split()
import re
def cnt(t): w = re.findall("[a-z]+", str(t).lower()); return sum(x in HARD for x in w) - sum(x in SOFT for x in w)
import os, difflib
fs = sorted(os.listdir(D + "fed")); tx = [re.findall("[a-z]+", open(D + "fed/" + k).read().lower()) for k in fs]; vv = []
for p, q_ in zip(tx[:-1], tx[1:]):
    ad, rm = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, p, q_, autojunk=False).get_opcodes():
        if op != "equal": rm += p[i1:i2]; ad += q_[j1:j2]
    vv.append(cnt(" ".join(ad)) - cnt(" ".join(rm)))
v = pd.Series(vv, known_day(pd.to_datetime([k[:12] for k in fs[1:]], format="%Y%m%d%H%M").tz_localize("UTC"))).astype(float)
z = past_z(v.groupby(level=0).sum(), 8); D0 = z.reindex(CAL); O["Fed words"] = {"meetings": int(z.notna().sum())}
for h in (20, 40):
    Z = D0.ffill(limit=h).fillna(0); S = pd.DataFrame({m: -Z if C[m] in ("bond", "fx", "index") or m in PM else 0 * Z for m in C.index}); t, cl, _ = book(S, R, C, K, parts=True); O["Fed words"][f"{h} sessions"] = dict(all=stat(t), to2012=stat(t, None, "2012-12-31")["sharpe"], since2013=stat(t, "2013-01-01")["sharpe"], classes={c: stat(cl[c])["sharpe"] for c in cl}); print(h, O["Fed words"][f"{h} sessions"])
# Bitcoin's next-week swing: own past, VIX, crypto rules
b = pd.read_parquet("/home/user/w/data/raw/dd/btc6.parquet").px; b = b[b.index < END]; r = np.log(b).diff(); d2 = (r ** 2).resample("D").sum().iloc[:-1]; lg = lambda k: np.log(d2.rolling(k).mean()); vx = np.log(fred("VIXCLS").reindex(d2.index, method="ffill")).shift(1)
f = pit.load(L + "federal_register.parquet"); f = f[f.series_id.isin(["fedreg.Rule", "fedreg.Proposed_Rule"]) | f.series_id.eq("fedreg.Presidential_Document")]; fd = pd.Series(1., pd.DatetimeIndex(f.release_time_utc.dt.tz_localize(None).dt.normalize())).groupby(level=0).sum().reindex(d2.index).fillna(0); print("crypto rules since 2015", fd.sum())
X = pd.DataFrame(dict(w=lg(7), m=lg(30), q=lg(90), vix=vx, dvix=vx.diff(7), rules=fd.rolling(14).sum())); y = np.log(d2.rolling(7).mean().shift(-7)); P = pd.concat([X, y.rename("y")], axis=1).dropna().iloc[::7]; Xm = np.c_[np.ones(len(P)), P[X.columns].values]; w, *_ = np.linalg.lstsq(Xm, P.y.values, rcond=None); e = P.y.values - Xm @ w; I = np.linalg.inv(Xm.T @ Xm); V = I @ (Xm.T * e ** 2) @ Xm @ I; O["Bitcoin next-week swing"] = {c: [round(float(w[i + 1]), 3), round(float(V[i + 1, i + 1] ** .5), 3)] for i, c in enumerate(X.columns)} | {"weeks": len(P)}; print(O["Bitcoin next-week swing"])
F = pd.concat([X, y.rename("y")], axis=1); pred = {}
for n, cols in (("own", ["w", "m", "q"]), ("vix", ["w", "m", "q", "vix", "dvix"])):
    p = pd.Series(np.nan, d2.index)
    for yr in range(2017, 2026): tr = F[:f"{yr-1}-12-20"].dropna(); G = np.c_[np.ones(len(tr)), tr[cols]]; w = np.linalg.lstsq(G, tr.y, rcond=None)[0]; te = F.loc[str(yr), cols].dropna(); p[te.index] = np.c_[np.ones(len(te)), te] @ w + .15
    pred[n] = np.exp(p / 2) * 365 ** .5
import importlib.util
sp = importlib.util.spec_from_file_location("eng", "/home/user/w/r/research/grand/review2/engine.py"); E = importlib.util.module_from_spec(sp); sp.loader.exec_module(E); W0, G0 = E.btc_hold(), E.gold_hold(); base = E.mint(W0, G0); now = (d2.ewm(halflife=20).mean() ** .5 * 365 ** .5); tb = pd.Series(E.tbill().values, base.index)
def sc(x, a="2017-02-01"):
    x, y, c = x[a:], base[a:], tb[a:]; k = (y - c).std() / (x - c).std(); x = (x - c) * k + c; f = lambda r: (round(float(np.expm1(np.log1p(r).sum() / (len(r) / 365.25)) * 100), 1), round(float((1 - (1 + r).cumprod() / (1 + r).cumprod().cummax()).max() * 100), 1)); return f(x)
O["MINT, Bitcoin sized by forecast swing"] = {"MINT": sc(base)}
for n in pred:
    m = (now / pred[n]).clip(.6, 1.5).shift(1).reindex(base.index).fillna(1.); m = (np.round(m * 5) / 5).values; W = np.clip(W0 * np.repeat(m, 4)[None, :W0.shape[1]], 0, 1); W *= W0.mean() / W.mean(); O["MINT, Bitcoin sized by forecast swing"][n] = sc(E.mint(np.clip(W, 0, 1), G0))
print(O["MINT, Bitcoin sized by forecast swing"]); json.dump(O, open("../out/amend4.json", "w"), indent=1, default=float)
