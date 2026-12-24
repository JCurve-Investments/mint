"""N2 tests on the company panel. Every number: rank link of the clue with the excess return after entry; whole dates kept together in 28-day blocks."""
import sys, re, pickle, warnings; warnings.filterwarnings("ignore"); sys.path[:0] = ["/tmp/work/news", "/home/user/mint/research/resolve153"]
import res, numpy as np, pandas as pd, scipy.sparse as sp; from scipy import stats as st; b = res.b; D = "/tmp/e8/raw/r153_news"; O = {}
from n3 import score, bookSR
A, B = (pd.read_parquet(f"{D}/panel_{k}.parquet").sort_values(["E", "m", "t"]).reset_index(drop=True) for k in "AB")
for d in (A, B): d["z1"], d["z5"], d["zp"] = (d.y1 / d.v).clip(-6, 6), (d.y5 / d.v / 5 ** .5).clip(-6, 6), (d.pre / d.v / np.where(d.during, 2 ** .5, 1)).clip(-8, 8)
def T(nm, d, c, h=1, show=True):
    q = pd.DataFrame(dict(E=d.E.values, m=d.m.values, c=np.asarray(c, float), y=(d.z1 if h == 1 else d.z5).values, v=d.v.values)).replace([np.inf, -np.inf], np.nan).dropna(); q = q[q.c != 0] if nm.endswith("*") else q; g = q.groupby(["E", "m"]).agg(c=("c", "mean"), y=("y", "first"), v=("v", "first")).reset_index().set_index("E"); s = score(g); k = g[g.c != 0]; s["book"] = bookSR(k, h); s["right"] = float((np.sign(k.c) == np.sign(k.y)).mean()); H = g.index < "2015-01-01"
    for a, m in (("2009-2014", H), ("2015-2020", ~H)):
        if m.sum() > 60 and g[m].c.std() > 0: w = score(g[m]); s[a] = [w["link"], w["se"], w["n"]]
    O[nm.strip("*")] = s
    if show: print(f"{nm:58s} link {s['link']:+.4f} ({s['se']:.4f}) n {s['n']} right {100 * s['right']:.1f} gross SR {s['book']['gross']['sr']:+.2f} ({s['book']['gross']['se']:.2f}) net {s['book']['net']['sr']:+.2f}", [np.round(s.get(a, [0])[:2], 3).tolist() for a in ("2009-2014", "2015-2020")], flush=True)
    return s
s = np.sign(A.lb)
print("same time: label with the move so far", b.link(A.lb.values, A.zp.values)["link"])
T("READER-R2 label, next day", A, A.lb); T("LIVE-A strong labels, next day*", A[A.lb.abs() == 2], A[A.lb.abs() == 2].lb); q = A[(s != 0) & (np.sign(A.pre) == s)]; T("LIVE-B label agreeing with the move so far, next day", q, q.lb); q = A[(s != 0) & (np.sign(A.pre) == -s)]; T("labels against the move so far, all", q, np.sign(q.lb)); q = q[q.zp.abs() > .25]; T("NEWS-FADE71 label against a move over a quarter day", q, np.sign(q.lb)); q = A[(s != 0) & (np.sign(A["last"]) == -s)]; T("FOLLOW-R4 label against the last session, next day", q, np.sign(q.lb)); q = A[(s != 0) & (np.sign(A["last"]) == s)]; T("label with the last session, next day", q, np.sign(q.lb))
us = A.assign(a=A.zp.abs()).groupby("lb").a.transform(lambda x: x.expanding(200).median().shift(1)); q = A[A.zp.abs() > 1.5 * us]; T("LIVE-C fade a move over 1.5 times the usual", q, -np.sign(q.zp)); q2 = A[A.zp.abs() <= 1.5 * us]; T("fade ordinary moves (comparison)", q2, -np.sign(q2.zp))
src = open("/home/user/mint/research/p226/teams/news/r_daily.py").read(); LS = re.search(r'^LS = "?f?"?([^"\n]+)"', src, re.M); import importlib.util
sys.argv = ["x"]; spec = importlib.util.spec_from_file_location("rd226", "/home/user/mint/research/p226/teams/news/r_daily.py"); 
try: m_ = importlib.util.module_from_spec(spec); spec.loader.exec_module(m_); G = m_.lists(); print("word lists of Project 226 loaded")
except Exception as e: print("lists failed", repr(e)); G = None
if G:
    for d in (A, B): d["w"] = d.x.str.contains(G["GOOD"], regex=True).astype(int) - d.x.str.contains(G["BAD"], regex=True).astype(int)
    print("share of headlines with a word", float((A.w != 0).mean()), "agrees with the label", float((np.sign(A.w) == s)[(A.w != 0) & (s != 0)].mean())); T("NEWS-RULES words, next day*", A, A.w); T("NEWS-RULES words, set B, next day*", B, B.w)
from sklearn.feature_extraction.text import HashingVectorizer, TfidfTransformer; from sklearn.linear_model import Ridge
hv = HashingVectorizer(n_features=2 ** 16, alternate_sign=False, ngram_range=(1, 2), stop_words="english", norm=None); XA, XB = hv.transform(A.x), hv.transform(B.x)
yr = A.E.dt.year.values; tf = TfidfTransformer(sublinear_tf=True).fit(XA[yr < 2012]); XA, XB = tf.transform(XA), tf.transform(XB); Z = A.z1.values; el = A.e.values; lib = np.full(len(A), np.nan)
for a in range(0, len(A), 500):
    i = np.arange(a, min(a + 500, len(A))); n0 = int(np.searchsorted(el, el[i[0]] - 5))
    if n0 < 5000: continue
    K = (XA[i] @ XA[:n0].T).tocsr()
    for j, r in enumerate(i):
        u, w = K.indices[K.indptr[j]:K.indptr[j + 1]], K.data[K.indptr[j]:K.indptr[j + 1]]
        if len(w) >= 6: k = np.argpartition(-w, 5)[:6]; lib[r] = Z[u[k]].mean() if w[k].min() > .15 else np.nan
A["lib"] = lib; T("NEWS-LIB six most similar earlier headlines, next day", A, A.lib)
T("HEADLINE-BALANCE mean label, 5 sessions", A, A.lb, 5); g = A.groupby("E").agg(l=("lb", "mean"), n=("lb", "size")); g = g[g.n >= 5]
cd = A.groupby(["E", "m"]).lb.transform("mean"); mu = cd.expanding(500).mean().shift(1); sg = cd.expanding(500).std().shift(1); xt = (cd - mu) / sg; q = A[xt.abs() >= 1]; T("S6-H7 extreme tone, followed, 5 sessions", q, np.sign(xt[xt.abs() >= 1]), 5)
wm = np.full(len(A), np.nan)
for Y in range(2013, 2021):
    tr = np.flatnonzero((yr < Y) & np.isfinite(A.z5.values) & (el < el[np.argmax(yr == Y)] - 6)); te = np.flatnonzero(yr == Y); wm[te] = Ridge(alpha=30.).fit(XA[tr], A.z5.values[tr]).predict(XA[te])
T("WORD-MODEL ridge on words, 5 sessions, 2013 on", A, wm, 5)
A["n"] = np.log(A.groupby(["E", "m"]).lb.transform("size")); F = pd.DataFrame(dict(a=A["last"] / A.v, b=A.p5 / A.v, c=A.p20 / A.v, d=np.log(A.v), e=A.zp)).clip(-10, 10).fillna(0).values; N_ = np.c_[A.lb, A.lb.abs(), A.lb * A.zp, A.w if G else A.lb, A.n]; pm, pn = np.full(len(A), np.nan), np.full(len(A), np.nan)
for Y in range(2012, 2021):
    tr = (yr < Y) & (el < el[np.argmax(yr == Y)] - 2); te = yr == Y
    for p, X in ((pm, F), (pn, np.c_[F, N_])): m0, s0 = X[tr].mean(0), X[tr].std(0) + 1e-9; p[te] = Ridge(alpha=100.).fit((X[tr] - m0) / s0, Z[tr]).predict((X[te] - m0) / s0)
T("S2-NEWSMKT market features only", A, pm); T("S2-NEWSMKT market and news features", A, pn); k = np.isfinite(pm); e_ = (pd.Series((Z - pm) ** 2 - (Z - pn) ** 2)[k]); g_ = e_.groupby(el[k] // 20).agg(["sum", "size"]); O["S2 gain"] = dict(value=float(e_.mean() / (Z[k] ** 2).mean()), se=float((((g_["sum"] - e_.mean() * g_["size"]) ** 2).sum() ** .5 / k.sum()) / (Z[k] ** 2).mean())); rk = lambda x: pd.Series(x[k]).rank().values / k.sum() - .5; dd = pd.Series((rk(pn) - rk(pm)) * rk(Z) * 12); g_ = dd.groupby(el[k] // 20).agg(["sum", "size"]); O["S2 link gain"] = [float(dd.mean()), float(((g_["sum"] - dd.mean() * g_["size"]) ** 2).sum() ** .5 / k.sum())]; print("S2: share of error removed", O["S2 gain"], "link gain", O["S2 link gain"])
# set B
lab = Ridge(alpha=5.).fit(XA, A.lb.values); B["tone"] = lab.predict(XB); T("set B, tone copied from set A's labels, next day", B, B.tone); T("set B, tone, 5 sessions", B, B.tone, 5); rep = np.zeros(len(B), bool)
for m, i in B.groupby("m").indices.items():
    if len(i) < 2: continue
    K = (XB[i] @ XB[i].T).toarray(); t = pd.DatetimeIndex(B.t.values[i]).as_unit("s").asi8 / 86400; gp = t[:, None] - t[None, :]; rep[i] = ((K > .4) & (gp >= 1) & (gp <= 7)).any(1)
print("repeats", int(rep.sum()), "of", len(B)); T("STALE-NEWS repeats, against the last five sessions, 5 sessions", B[rep], -np.sign(B.p5[rep]), 5); T("new stories, against the last five sessions, 5 sessions", B[~rep], -np.sign(B.p5[~rep]), 5); T("STALE-NEWS repeats, against the story's tone, 5 sessions", B[rep], -np.sign(B.tone[rep]), 5)
yb = B.E.dt.year.values; tn = np.sign(B.tone.values) if False else (B.tone - B.tone.mean()).values / B.tone.std(); W = np.ones(len(B)); eb = B.e.values
for Y in range(2012, 2021):
    te = yb == Y
    if not te.any(): continue
    tr = eb < eb[np.argmax(te)] - 2; x = pd.DataFrame(dict(p=B["pub"].values[tr], g=(tn * B.z1.values)[tr])).groupby("p").g.agg(["mean", "size"]); a = float((tn * B.z1.values)[tr].mean()); w = (x["mean"] * x["size"] + a * 500) / (x["size"] + 500); W[te] = pd.Series(B["pub"].values[te]).map(w).fillna(a).values
m = yb >= 2012; q = B[m]; T("C5-NEWS equal trust, next day", q, tn[m]); T("C5-NEWS learned trust, next day", q, (tn * W)[m]); rk = lambda x: pd.Series(x).rank().values / len(x) - .5; dd = pd.Series((rk((tn * W)[m]) - rk(tn[m])) * rk(q.z1.values) * 12); g_ = dd.groupby(eb[m] // 20).agg(["sum", "size"]); O["C5 link gain"] = [float(dd.mean()), float(((g_["sum"] - dd.mean() * g_["size"]) ** 2).sum() ** .5 / m.sum())]; print("C5 link gain", O["C5 link gain"], "authors", B["pub"].nunique())
# size of the next move
a = np.log(A.z1.abs() + .1); X0 = np.c_[np.ones(len(A)), np.log(A.v), A.zp.abs(), (A["last"] / A.v).abs().clip(0, 10).fillna(0), A.n]; S_ = (A.lb.abs() == 2).astype(float).values
for nm, m in (("2009-2014", yr < 2015), ("2015-2020", yr >= 2015)): 
    X = np.c_[X0, S_][m]; be = np.linalg.lstsq(X, a[m], rcond=None)[0]; u = a[m].values - X @ be; XI = np.linalg.inv(X.T @ X); sc = pd.DataFrame(X * u[:, None]).groupby(el[m] // 20).sum().values; se = np.sqrt(np.diag(XI @ sc.T @ sc @ XI)); raw = [float(A.z1.abs()[m & (S_ == 1)].mean()), float(A.z1.abs()[m & (S_ == 0)].mean())]; O["MAG " + nm] = dict(value=float(be[-1]), se=float(se[-1]), raw=raw, n=int(m.sum())); print("MAG-NEWS strong labels, log size of the next day's move beyond past moves", nm, O["MAG " + nm])
A[["E", "m", "lib", "zp"]].to_parquet(f"{D}/n2_extra.parquet"); pickle.dump(O, open("/tmp/work/news/n2.pkl", "wb"))
