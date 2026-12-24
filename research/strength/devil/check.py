"""Devil's Advocate check of STRENGTH-1. Own code; only bench.py / res.py loaders are imported. All rows from 2025-07-01 on are dropped at reading."""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/mint/research/resolve153"); import res; b = res.b
J = "/home/user/raw/jkp/"; END = pd.Timestamp("2025-07-01"); T = 10.2417
S18 = "usa gbr deu fra jpn aus can che swe dnk nor fin esp ita nld bel hkg sgp".split(); BIG = "usa gbr deu fra jpn".split()
G17 = [["usa"], ["gbr"], ["deu"], ["fra"], ["jpn"], ["hkg"], ["ind"], ["bra"], ["aus"], ["can"], ["kor"], ["twn"], ["che"], ["zaf"], ["mex"], ["swe", "dnk", "nor", "fin"], ["esp", "ita", "nld"]]; OLD = sum(G17, [])
RICH = set(S18 + "aut irl nzl isr prt lux isl".split()); TAX = dict(gbr=25, fra=15, ita=5, esp=10, hkg=10, che=7.5, kor=10, twn=15, ind=10, zaf=12.5)
def cost(c, lv, turn=T, tr=None, fee=None):
    r = c in RICH; q = dict(none=(0, 0, 0, 0), base=((.001, .0025)[not r], (.01, .03)[not r], .15, 1), heavy=((.002, .005)[not r], (.025, .06)[not r], .25, 1), light=(.0005, .005, 0, 0))[lv]
    t, f = (q[0] if tr is None else tr), (q[1] if fee is None else fee); return turn * (t + q[3] * TAX.get(c, 0) / 1e4) + f + q[2] * .025
A = pd.read_parquet(J + "all_m.parquet"); A = A[A.date < END]
def fac(n):
    x = A[(A.name == n) & (A.weighting == "vw_cap") & (A.n_stocks_min >= 20)]; p = x.set_index(["date", "location"]).ret.unstack(); p.index = p.index + pd.offsets.MonthEnd(0); return p
def mbook(P):
    z = P / P.rolling(36, min_periods=24).std().shift(1); m = z.mean(axis=1).dropna(); return (m / m.expanding(24).std().shift(1)).dropna() * .1 / 12 ** .5
def sr(x, L=6, B=3000):
    x = x.dropna().values; n = len(x); g = np.random.default_rng(11); k = -(-n // L); i = ((g.integers(0, n, (B, k))[..., None] + np.arange(L)).reshape(B, -1)[:, :n]) % n; y = x[i]; return round(x.mean() / x.std() * 12 ** .5, 2), round(float((y.mean(1) / y.std(1)).std() * 12 ** .5), 2)
R = fac("ret_12_1"); net = lambda P, lv, turn=T: P - pd.Series({c: cost(c, lv, turn) / 12 for c in P})
def grp(P): return pd.DataFrame({i: P[[c for c in g if c in P]].mean(axis=1) for i, g in enumerate(G17)})
NEW = [c for c in R if c not in OLD and R[c].notna().sum() >= 120]
print("1. MONTHLY reward for risk (error): all | 1990+ | 2015+ | Jul 2020+")
for lv in ("none", "base", "heavy"):
    N = net(R, lv)
    for nm, P in (("17 groups", grp(N)), (f"new {len(NEW)}", N[NEW]), ("18 shortable", N[S18]), ("big five", N[BIG]), ("13 small rich", N[[c for c in S18 if c not in BIG]]), ("US", N[["usa"]])): m = mbook(P); print(f"  {lv:5s} {nm:14s}", sr(m), sr(m["1990":]), sr(m["2015":]), sr(m["2020-07":]))
# ---- daily, straight from tercile files
def rd(f, w=("date", "pf", "n", "ret")): x = pd.read_csv(f, parse_dates=["date"], usecols=list(w)); return x[x.date < END]
L3, L1, NN = {}, {}, {}
for c in S18: x = rd(f"{J}pfd/{c}.zip"); r = x.pivot(index="date", columns="pf", values="ret"); n = x.pivot(index="date", columns="pf", values="n"); r = r[(n[1.0] >= 20) & (n[3.0] >= 20)]["2010":]; L3[c], L1[c] = r[3.0], r[1.0]; NN[c] = n["2015":].mean()
L3, L1 = pd.DataFrame(L3), pd.DataFrame(L1); H = L3 - L1
dm = pd.read_parquet(J + "mom_d.parquet"); dm = dm[(dm.date < END) & dm.location.isin(S18)].pivot(index="date", columns="location", values="ret")["2010":]; q = (H[S18] - dm[S18]); print("2. my legs minus their daily factor, max abs:", float(q.abs().max().max()))
ms = H.resample("ME").sum(min_count=10); print("   monthly sum of daily vs monthly factor: correlation", round(ms.stack().corr(R[S18].reindex(ms.index).stack()), 3), "mean gap pct a year (daily minus monthly)", round(float((ms - R[S18].reindex(ms.index)).mean().mean() * 1200), 2))
def dbook(X, sig=None):
    sig = X if sig is None else sig; v = sig.rolling(504, min_periods=250).std().shift(2); mon = X.index.to_period("M"); first = ~mon.duplicated(); live = X.notna().rolling(25, min_periods=1).sum().shift(1) >= 8; w = (1 / v).where(live)[first].fillna(0); w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0); W = w.reindex(X.index).ffill(); s = (W * X.fillna(0)).sum(axis=1)[W.sum(axis=1) > 0]; s.index = s.index.normalize(); return s.reindex(pd.date_range(s.index[0], END - pd.Timedelta(days=1))).fillna(0)
M = b.mint()["best"]
def beside(x, late=0): a, cap, _ = res.stream(x.shift(late).fillna(0)); m = M[a.index]; g = b.gain(m, a); y = b.gain(m["2020-07":], a["2020-07":]); return a, cap, g, y
def line(nm, x):
    a, cap, g, y = beside(x); o = res.sr(x.reindex(a.index)); print(f"  {nm:52s} {g['gain']:+.2f} ({g['se']:.2f}) p {g['p']:.3f} range {g['lo']:+.2f}..{g['hi']:+.2f} | Jul20+ {y['gain']:+.2f} | own {o['sr']:.2f} money {cap:.2f}"); return a
dn = lambda X, f: X - pd.Series({c: f(c) / 252 for c in X})
print("3. DAILY beside MINT"); keep = {}
for lv in ("none", "light", "base", "heavy"): keep[lv] = dbook(dn(H, lambda c: cost(c, lv)), H); line(lv, keep[lv])
line("base, two days late", keep["base"].shift(2).fillna(0))
SM = [c for c in S18 if c not in BIG]
line("base, big five", dbook(dn(H[BIG], lambda c: cost(c, "base")), H[BIG])); line("base, 13 small rich", dbook(dn(H[SM], lambda c: cost(c, "base")), H[SM]))
sz = lambda c: cost(c, "base", tr=.001 if c in BIG + ["can", "aus", "che"] else .0025, fee=.01 if c in BIG + ["can", "aus", "che"] else .02); line("base, 10 smallest markets at .25% and 2% fee", dbook(dn(H, sz), H))
line("base, trading 13 units", dbook(dn(H, lambda c: cost(c, "base", 13)), H)); line("base plus resizing 3.4 units and .5% finance", dbook(dn(H, lambda c: cost(c, "base", T + 3.4) + .005), H))
print("  total yearly cost at which the 90% top falls to zero (needed for Rejected) and p<.05 (cost ceiling):")
for k in (0, .01, .015, .02, .03, .05, .08, .1): _, _, g, _ = beside(dbook(H - k / 252, H)); print(f"    all-in {100*k:.1f}%: {g['gain']:+.2f} p {g['p']:.3f} top {g['hi']:+.2f}")
print("   shares a side 2015+ (weak, strong):", {c: (int(NN[c][1.0]), int(NN[c][3.0])) for c in S18})
# ---- November 2020
print("4. NOVEMBER 2020 (18 shortable, before costs)"); m = mbook(R[S18])["1990":]; late = m["2020-07":]; pre = m["2015":"2020-06"]
print("  before 2015-06.2020", sr(pre), "without its own worst month", sr(pre.drop(pre.idxmin())), "| Jul20+", sr(late), "without Nov 2020", sr(late.drop(late.idxmin())), "without best and worst", sr(late.drop([late.idxmin(), late.idxmax()])))
print("  before 2015 without worst", sr(m[:"2014"]), sr(m[:"2014"].drop(m[:"2014"].idxmin())), "2010-14", sr(m["2010":"2014"]), "2000-09", sr(m["2000":"2009"]), "2009+", sr(m["2009":]))
w60 = [(z.mean() / z.std(), z.drop(z.idxmin()).mean() / z.drop(z.idxmin()).std()) for z in (m.iloc[i:i + 60] for i in range(0, len(m) - 59))]; g60 = np.array([(y - x) * 12 ** .5 for x, y in w60]); sv = np.array([x for x, _ in w60]) * 12 ** .5
f = lambda z: z.mean() / z.std() * 12 ** .5; me_ = f(late.drop(late.idxmin())) - f(late); print(f"  dropping the worst month adds {me_:.2f} here; in all 60-month windows median {np.median(g60):.2f}, share at least as large {np.mean(g60 >= me_ - 1e-9):.2f}; share of windows with reward no higher than now {np.mean(sv <= f(late) + 1e-9):.2f}")
bn = mbook(net(R, "base")[S18]); l2 = bn["2020-07":]; print("  after base costs: Jul20+", sr(l2), "without Nov", sr(l2.drop(l2.idxmin())), "2015-06.2020", sr(bn["2015":"2020-06"]))
# ---- bought side
print("5. BOUGHT SIDE"); mk = lambda f: rd(J + f, ("date", "location", "ret")).query("date>='2010'").pivot(index="date", columns="location", values="ret").reindex(columns=S18)
VW, CAP = mk("mktdvw.zip"), mk("mktd.zip"); cl = lambda c: T / 2 * (.001 + TAX.get(c, 0) / 1e4) + .15 * .025 + .001; X = {}
ix = L3.index; up = L3 - CAP.reindex(ix); dnm = CAP.reindex(ix) - L1; upv = L3 - VW.reindex(ix)
X["vs index"] = dbook(dn(upv, cl)); X["vs capped market"] = dbook(dn(up, cl)); line("bought less index, base", X["vs index"]); line("bought less capped market, base", X["vs capped market"])
be = (up.rolling(252, min_periods=120).cov(CAP.reindex(ix)) / CAP.reindex(ix).rolling(252, min_periods=120).var()).shift(2); X["market risk removed too"] = dbook(dn((up - be * CAP.reindex(ix)).where(up.notna()), cl)); line("same, own market sensitivity removed (past year)", X["market risk removed too"])
line("sold side alone (capped market less losers), base", dbook(dn(dnm, lambda c: T / 2 * (.001 + TAX.get(c, 0) / 1e4) + .01 + .001))); line("bought less index, 10 smallest markets at .25%", dbook(dn(upv, lambda c: cl(c) + (0 if c in BIG + ["can", "aus", "che"] else T / 2 * .0015)))); line("bought less index, big five", dbook(dn(upv[BIG], cl)))
SZ = dbook(CAP.reindex(ix) - VW.reindex(ix)); MK = CAP.reindex(ix).mean(axis=1); MK.index = MK.index.normalize(); W = pd.DataFrame(dict(size=SZ, market=MK)).resample("ME").sum()
def reg(y, F):
    z = pd.concat([y.rename("y"), F], axis=1).dropna(); a = np.c_[np.ones(len(z)), z.iloc[:, 1:].values]; k, *_ = np.linalg.lstsq(a, z.y.values, rcond=None); e = z.y.values - a @ k; V = np.linalg.inv(a.T @ a); u = a * e[:, None]; se = np.sqrt(np.diag(V @ (u.T @ u) @ V)); return f"alpha {1200*k[0]:+.2f}% a year t {k[0]/se[0]:.1f}; " + ", ".join(f"{c} {v:+.2f} (t {v/s:.1f})" for c, v, s in zip(F.columns, k[1:], se[1:]))
avg = lambda n: fac(n).reindex(columns=S18).mean(axis=1); F = W.assign(small=avg("market_equity"), cheap=avg("be_me"))["2012":]; F = F[["market", "size", "small", "cheap"]]
for nm in ("vs index", "vs capped market"): print("  gross exposure", nm, reg(dbook(upv if nm == "vs index" else up).resample("ME").sum()["2012":], F))
print("  currency: strong less market vs dollar move is within one currency; not tested by regression")
# ---- buried leads
print("6. BURIED LEADS monthly, base costs unless said: 1990-2014 | 2015+ | Jul20+")
Z = fac("resff3_12_1").reindex(columns=S18); V = fac("be_me").reindex(columns=S18); P = R[S18]; t3 = lambda P: (sr(mbook(P)["1990":"2014"]), sr(mbook(P)["2015":]), sr(mbook(P)["2020-07":]))
cc = lambda t, lv="base": pd.Series({c: cost(c, lv, t) / 12 for c in S18}); print("  spread of own-strength / plain, median:", round(float((Z.std() / P.std()).median()), 2))
for t in (0, 8, 11.8, 15): print(f"  own strength, {t} units" , t3(Z - cc(t)), "same fee/tax, plain rule at 10.2:", t3(P - cc(T)) if t == 0 else "")
print("  own strength no costs", t3(Z), "plain no costs", t3(P)); vs = V - cc(5.3)
k1, k2 = 1 / P.rolling(36, min_periods=24).std().shift(1), 1 / V.rolling(36, min_periods=24).std().shift(1); ms_ = (P - cc(T)); print("  strength+value equal risk", t3((k1 * ms_ + k2 * vs) / (k1 + k2)), "equal money", t3(.5 * ms_ + .5 * vs), "value alone", t3(vs))
def mon(P): x = mbook(P); g = M.resample("ME").sum(); i = g.index.intersection(x["2015-10":].index); g, x = g[i], x[i]; n = g + .2 * g.std() / x.std() * x; return {k: round(v, 2) for k, v in b.gain(g, n, ppy=12, L=3).items()}
for nm, P_ in (("plain", ms_), ("own strength 11.8", Z - cc(11.8)), ("own strength no cost", Z), ("strength+value", .5 * ms_ + .5 * vs)): print("  beside MINT, monthly:", nm, mon(P_))
print("7. FOLLOW-UPS (after looking)")
gi = dbook(upv).resample("ME").sum()["2012":]; print("  bought less index gross: pct a year", round(gi.mean() * 1200, 2), "t", round(gi.mean() / gi.std() * len(gi) ** .5, 1)); print("  size part (capped less value-weighted market) pct a year:", round(float(W["size"]["2012":].mean() * 1200), 2))
Fm = pd.concat([F, avg("ret_12_1").rename("full strength")], axis=1); print("  with full strength added:", reg(gi, Fm)); print("  bought only on market and size:", reg(gi, F[["market", "size", "small"]]))
bl = (H.rolling(252, min_periods=120).cov(CAP.reindex(ix)) / CAP.reindex(ix).rolling(252, min_periods=120).var()).shift(2); line("plain rule, market sensitivity removed, base", dbook(dn((H - bl * CAP.reindex(ix)).where(H.notna()), lambda c: cost(c, "base"))))
a1, a2 = beside(X["vs index"])[0], beside(keep["base"])[0]; i = a1.index.intersection(a2.index); print("  bought-less-index account against plain account, equal risk:", {k: round(v, 2) for k, v in b.gain(a2[i], a1[i]).items()})
a3 = beside(X["market risk removed too"])[0]; i = a3.index.intersection(a1.index); print("  market-removed account against bought-less-index account:", {k: round(v, 2) for k, v in b.gain(a1[i], a3[i]).items()})
import json
def px(m, raw=False):
    j = json.load(open(f"/home/user/raw/etf/{m}.json"))["chart"]["result"][0]; s = pd.Series(np.array(j["indicators"]["adjclose"][0]["adjclose"], float), pd.to_datetime(j["timestamp"], unit="s").normalize()); s = s[(s.index < END)].dropna(); return s[~s.index.duplicated()], j["meta"].get("currency")
for u, v in (("IEFM.L", "IMEU.L"), ("IWMO.L", "IWDA.L"), ("MTUM", "SPY"), ("IMTM", "EFA"), ("XMMO", "MDY")):
    (p, c1), (q_, c2) = px(u), px(v); r = pd.concat([p, q_], axis=1).dropna().resample("ME").last().pct_change().dropna(); r.columns = ["a", "c"]; d = pd.concat([p, q_], axis=1).dropna().pct_change().dropna(); print("  fund currency", u, c1, v, c2, "monthly link", round(r.corr().iloc[0, 1], 2), "daily link", round(d.corr().iloc[0, 1], 2), "largest daily gaps", (d.iloc[:, 0] - d.iloc[:, 1]).abs().nlargest(3).round(3).to_dict())
p = pd.concat([px("IMTM")[0].rename("IMTM"), px("EFA")[0].rename("EFA")], axis=1).dropna(); r = p.pct_change(); print(r["2015-02-10":"2015-02-18"].round(3)); w = p.resample("ME").last().pct_change().dropna(); d = w.IMTM - w.EFA; print("  IMTM less EFA first months", d.head(3).round(3).to_dict(), "pct a year with/without first month", round(d.mean() * 1200, 2), round(d.iloc[1:].mean() * 1200, 2))
