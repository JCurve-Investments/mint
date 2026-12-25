"""MINT's own trades: oracle table, accuracy needed, and what the slow clues reach. Data to June 2025."""
import sys, json, importlib.util, warnings
from clues import *
warnings.filterwarnings("ignore")
sp = importlib.util.spec_from_file_location("eng", "/home/user/w/r/research/grand/review2/engine.py"); E = importlib.util.module_from_spec(sp); sp.loader.exec_module(E)
W0, G0 = E.btc_hold(), E.gold_hold(); base = E.mint(W0, G0); A_, B_ = "2016-01-01", "2025-06-30"; days = base.index; g = np.random.default_rng(4)
def yr(x): return float(np.expm1(np.log1p(x).sum() / (len(x) / 365.25))) * 100
def fall(x): c = (1 + x).cumprod(); return float((1 - c / c.cummax()).max()) * 100
tb = E.tbill().values
def score(x, a=A_): x, b = x[a:B_], base[a:B_]; c = pd.Series(tb, days)[a:B_]; k = (b - c).std() / (x - c).std(); z = (x - c) * k + c; return yr(z) - yr(b), fall(z)      # same swing as MINT
def eps(w): on = np.r_[0, (w > 0).astype(int), 0]; d = np.diff(on); return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))
p = E.btc().values; r6 = np.r_[p[1:] / p[:-1] - 1, 0]; ep = [eps(W0[h]) for h in range(4)]; eg = eps(G0.values); gl = E.gld().reindex(days, method="ffill"); rg = gl.pct_change().fillna(0).values
v6 = pd.Series(p).pct_change().rolling(120, min_periods=60).std().values * 2; vg = pd.Series(rg).rolling(60, min_periods=30).std().values * (365 / 252) ** .5
def targets(path, u): n = path[-1]; w = np.flatnonzero(path >= u), np.flatnonzero(path <= -u); a, b = [x[0] if len(x) else 1e9 for x in w]; return dict(profit=float(n > 0) , net=n / u, updown=(path.max() + path.min()) / u, goes_on=float(a < b), length=len(path), reward=float(n / u > .5), worst=path.min() / u, swing_in=-np.diff(path).std())
rows = []
for h in range(4):
    for a, b in ep[h]: q = np.r_[0, np.cumsum(np.log1p(r6[a:b]))]; u = max(v6[a] if v6[a] == v6[a] else .04, .005) * 21 ** .5; rows.append(dict(leg="b", h=h, a=a, b=b, day=days[a // 4], direction=float(np.log1p(r6[a:a + 84]).sum()), **targets(q - .0016, u)))
for a, b in eg: q = np.r_[0, np.cumsum(np.log1p(rg[a + 1:b + 1]))]; u = max(vg[a] if vg[a] == vg[a] else .01, .004) * 21 ** .5; rows.append(dict(leg="g", h=0, a=a, b=b, day=days[a], direction=float(np.log1p(rg[a + 1:a + 31]).sum()), **targets(q - .0064, u)))
T = pd.DataFrame(rows); print("trades", T.groupby("leg").size().to_dict())
def run(size, norm=True):  # size per trade; average size kept
    W, G = W0.copy(), G0.copy()
    for s, r in zip(size, T.itertuples()):
        if r.leg == "b": W[r.h, r.a:r.b] *= s
        else: G.iloc[r.a:r.b] *= s
    if norm: W *= W0.mean() / max(W.mean(), 1e-9); G *= G0.mean() / max(G.mean(), 1e-9)
    return E.mint(W.clip(0, 1), G.clip(0, 1))
rk = lambda z: T.assign(z=z).groupby("leg").z.rank(pct=True).values; dec = lambda z: np.where(rk(z) <= 1 / 3, 0, np.where(rk(z) > 2 / 3, 1.5, 1.)); O = {"MINT": [round(yr(base[A_:B_]), 1), round(fall(base[A_:B_]), 1)], "trades": T.groupby("leg").size().to_dict()}
from scipy.stats import norm as nn
for t in ["direction", "profit", "net", "updown", "goes_on", "length", "reward", "worst", "swing_in"]:
    z = nn.ppf(np.clip(pd.Series(T[t] + 1e-9 * g.normal(size=len(T))).groupby(T.leg).rank(pct=True), .01, .99)); row = {"perfect": round(score(run(dec(z)))[0], 1)}
    L_, V = [0, .1, .2, .3, .5], [0]
    for rho in L_[1:]: V.append(float(np.mean([score(run(dec(rho * z + (1 - rho ** 2) ** .5 * g.normal(size=len(z)))))[0] for _ in range(12)]))); row[f"link {rho}"] = round(V[-1], 1)
    lo = float(np.mean([score(run(dec(g.normal(size=len(z)))))[0] for _ in range(12)])); row["no knowledge"] = round(lo, 1); V[0] = lo; need = next((L_[i - 1] + (1 - V[i - 1]) * (L_[i] - L_[i - 1]) / (V[i] - V[i - 1]) for i in range(1, 5) if V[i] >= 1), None); row["link needed for 1 point"] = None if need is None else round(need, 2); O[t] = row; print(t, row, flush=True)
# the slow clues on MINT's trades: Bitcoin signed like foreign money, gold like gold
Rr, C, K = load(); SS = {n: pd.read_parquet(RUN + f"S_{n}.parquet") for n in ("A1", "A2", "A3", "A5")}; S = {n: pd.DataFrame(dict(b=(SS[n]["SGD"] if n != "A2" else SS[n]["DGS2"]), g=SS[n]["GC=F"])).reindex(days, method="ffill").shift(1) for n in SS}   # known the day before
S["mean of A1 A2 A3"] = sum(S[n].fillna(0) for n in ("A1", "A2", "A3")) / 3; u = lambda n, r: float(S[n][r.leg].fillna(0).asof(r.day)); O["clues"] = {}
def boot(x, a=A_): d = (np.log1p(x) - np.log1p(base))[a:B_].values; i = g.integers(0, len(d) - 91, (2000, len(d) // 91 + 1)); s = d[(i[..., None] + np.arange(91)).reshape(2000, -1)].mean(1) * 36525; return round(float(d.mean() * 36525), 2), round(float(s.std()), 2)
for n in S:
    c = np.array([u(n, r) for r in T.itertuples()]); x = run(np.where(c > 0, 1.5, np.where(c < 0, .5, 1.))); sc = score(x); r = {"link with net (rank), Bitcoin": round(float(T[T.leg == "b"].net.corr(pd.Series(c)[T.leg == "b"], method="spearman")), 2), "gold": round(float(T[T.leg == "g"].net.corr(pd.Series(c)[T.leg == "g"], method="spearman")), 2), "points at same swing": round(sc[0], 1), "fall": round(sc[1], 1), "raw difference (error)": boot(x), "since 2020": round(score(x, "2020-01-01")[0], 1)}
    for leg in "bg": s_ = np.where(T.leg == leg, np.where(c > 0, 1.5, np.where(c < 0, .5, 1.)), 1.); r["only " + leg] = round(score(run(s_))[0], 1)
    O["clues"][n] = r; print(n, r, flush=True)
json.dump(O, open("../out/mint_val.json", "w"), indent=1, default=float)
