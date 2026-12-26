"""Shared parts of the news team: MINT's own event code replayed on the headline archive. Titles stay in memory or outside the repository. Nothing on or after 1 July 2025 is kept."""
import glob, json, math, os, re, sys, types, zipfile
import numpy as np, pandas as pd, scipy.sparse as sp
from scipy import stats as st
sys.path.insert(0, "/home/user/mint/research/p226"); import bench as b
RAW = b.RAW; W = f"{RAW}/news"; D = pd.Timedelta(days=1); H = pd.Timedelta(hours=1); END = b.END; CHAL = "/tmp/work/news/old/chal"; STORE = "/home/user/wt/ll06yn/research/timemachine/data/store"
if "feedparser" not in sys.modules: sys.modules["feedparser"] = types.ModuleType("feedparser")
sys.path.insert(0, CHAL)
from predict import predict
from supervisor import key_words, GENERIC, old_event_clues
import forecast as FC
TEAM = "news"; COST = .001

# ------------------------------------------------------------------ prices
def minutes():
    """Bitcoin minute closes as a gap-free array. lo = first minute since 1970."""
    m = pd.read_parquet(f"{RAW}/t3/btc1m.parquet"); lo = int(m.t.min()); p = np.full(int(m.t.max()) - lo + 1, np.nan); p[m.t.values - lo] = m.c.values; assert (lo + len(p)) * 60 <= END.timestamp(); return pd.Series(p).ffill().values, lo
def hourly():
    f = f"{W}/btc1h.parquet"
    if os.path.exists(f): return pd.read_parquet(f)
    L = []
    for z in sorted(glob.glob(f"{RAW}/spot/BTCUSDT-1h-*.zip")):
        q = zipfile.ZipFile(z); x = pd.read_csv(q.open(q.namelist()[0]), header=None)
        if isinstance(x.iloc[0, 0], str): x = x.iloc[1:].astype(float)
        L.append(x)
    x = pd.concat(L); t = x[0].astype("int64"); t = np.where(t > 1e14, t // 1000, t); o = pd.DataFrame(dict(o=x[1].values, h=x[2].values, l=x[3].values, c=x[4].values, v=x[5].values, buy=x[9].values), pd.to_datetime(t, unit="ms")).astype(float).sort_index(); o = o[~o.index.duplicated()][:END - H]; o.to_parquet(f); return o
def funding_daily():
    x = pd.read_csv(f"{STORE}/b_btc_funding_8h_v.csv.gz"); c = [k for k in x if "rate" in k][0]; t = pd.to_datetime(x.t).dt.tz_localize(None); s = pd.Series(x[c].astype(float).values, t); s = s[s.index < END]; return s.groupby(s.index.floor("D")).sum()

# ------------------------------------------------------------------ headlines
def heads():
    a = pd.read_parquet("/mnt/project-files/news_test/news_cd.parquet")[["t", "title", "source"]]; c = pd.read_parquet("/mnt/project-files/news_test/news_cd_part2.parquet")[["t", "title", "source"]]; L = [a.assign(t=pd.to_datetime(a.t, utc=True)), c.assign(t=pd.to_datetime(c.t, utc=True, format="mixed"))]; R = []
    for f in glob.glob(f"{W}/cd/*.json"): R += json.load(open(f))
    if R: x = pd.DataFrame(R, columns=["t", "title", "source"]); L.append(x.assign(t=pd.to_datetime(x.t, utc=True, format="mixed")))
    h = pd.concat(L); h["t"] = h.t.dt.tz_localize(None).astype("datetime64[s]"); h = h[(h.t >= "2019-10-31") & (h.t < END)].dropna(subset=["title"]); h["title"] = h.title.astype(str).str.strip(); return h[h.title != ""].drop_duplicates(["t", "title", "source"]).sort_values("t").reset_index(drop=True)
def gold_heads():
    x = pd.DataFrame(json.load(open(f"{W}/gold_heads.json"))); t = pd.to_datetime(x.Dates.astype(str).str[:10], format="mixed", dayfirst=True, errors="coerce"); h = pd.DataFrame(dict(t=t, title=x.News.astype(str).str.strip(), source="")).dropna(subset=["t"]); return h.drop_duplicates(["t", "title"]).sort_values("t").reset_index(drop=True)
KW = {f["id"]: re.compile(r"\b(" + "|".join(re.escape(k) for k in f["keywords"]) + r")\b", re.I) for f in json.load(open(f"{CHAL}/factors.json"))["factors"] if f.get("keywords")}
CO = re.compile(r"\b(bitcoins?|btc|crypto\w*)\b", re.I); EX = re.compile(r"\b(bitcoins?|btc|crypto\w*|exchanges?|binance|coinbase|kraken|bitfinex|kucoin|ftx)\b", re.I)
def factor_of(t, asset):
    """MINT's search words and its check that a headline really is about the factor. Most matching words wins; ties go to the stronger factor."""
    F = ("B2", "B1", "B4") if asset == "Bitcoin" else ("G2", "G1", "G3", "G4", "G5"); n = {f: len({m.lower() if isinstance(m, str) else m[0].lower() for m in KW[f].findall(t)}) for f in F}
    if asset == "Bitcoin":
        if not CO.search(t): n["B1"] = n["B4"] = 0
        if not EX.search(t): n["B2"] = 0
    f = max(F, key=lambda k: n[k]); return f if n[f] else None

# ------------------------------------------------------------------ events: many websites, one story (supervisor.py's rules)
def events(h, asset):
    F = [factor_of(t, asset) for t in h.title]; h = h.assign(f=F); h = h[h.f.notna()].reset_index(drop=True); win = np.timedelta64(48 if asset == "Bitcoin" else 72, "h"); tv = h.t.values; E = []; ix = {}; wt = lambda s: sum(.3 if w in GENERIC else 1. for w in s)
    for i, (t, ti, f, s) in enumerate(zip(tv, h.title, h.f, h.source)):
        w = key_words(ti)
        if not w: continue
        cand = {}
        for q in w:
            if q in GENERIC: continue
            L = ix.get(q, [])
            for j in reversed(L):
                if t - E[j]["t"] > win: break
                cand[j] = cand.get(j, 0) + 1
        best, bs = None, 0
        for j, n in cand.items():
            e = E[j]; sc = wt(w & e["w"]) / (min(wt(w), wt(e["w"])) or 1); need = .5 if e["f"] == f else .65
            if sc >= need or (e["f"] == f and n >= 2 and t - e["t"] <= np.timedelta64(12, "h")):
                if sc > bs: best, bs = j, sc
        if best is None:
            E.append(dict(t=t, title=ti, f=f, w=w, src=[(t, s)])); best = len(E) - 1
            for q in w - GENERIC: ix.setdefault(q, []).append(best)
        else: E[best]["src"].append((t, s))
    now = lambda t: pd.Timestamp(t).to_pydatetime()
    for e in E: e["old"] = bool(old_event_clues(e["title"], now(e["t"])))
    return E

# ------------------------------------------------------------------ MINT's call: rules, library, size, window, likelihood
class Lib:
    """library.find_similar on sparse matrices. Same scores, thresholds and bonuses; only entries whose 1-day result was known count."""
    def __init__(s, E, asset, start):
        s.E = E; s.asset = asset; A = [(x["title"], x["factor"], pd.Timestamp(x["date"])) for x in start]; T = [a[0] for a in A] + [e["title"] for e in E]; s.f = np.array([a[1] for a in A] + [e["f"] for e in E]); K = [key_words(t) for t in T]; V = {}; [V.setdefault(w, len(V)) for k in K for w in k]; wt = np.array([.3 if w in GENERIC else 1. for w in V]); r = np.repeat(np.arange(len(K)), [len(k) for k in K]); c = np.array([V[w] for k in K for w in k]); s.B = sp.csr_matrix((np.ones(len(r)), (r, c)), (len(K), len(V))); s.BW = sp.csr_matrix(s.B.multiply(wt)).T.tocsr(); s.BN = sp.csr_matrix(s.B.multiply(wt == 1.)).T.tocsr(); s.w = np.asarray(s.B @ wt).ravel(); s.cause = np.array([predict(f, t, asset)["direction"] for t, f in zip(T, s.f)]); s.low = np.array([t.strip().lower() for t in T]); s.n0 = len(A); s.day = np.array([a[2] for a in A] + [pd.Timestamp(e["t"]).normalize() for e in E], "datetime64[ns]")
    def similar(s, i, known, d1):
        """Rows of the most similar past events of event i. known: when each row's 1-day result was public."""
        k = s.n0 + i; sh = np.asarray((s.B[k] @ s.BW).todense()).ravel(); nn = np.asarray((s.B[k] @ s.BN).todense()).ravel(); sc = np.round(sh / np.maximum(np.minimum(s.w, s.w[k]), 1e-9), 2); ok = known & np.isfinite(d1) & (s.low != s.low[k]) & (sc < .85); same = s.f == s.f[k]; c = s.cause; sc = sc + .25 * same
        if c[k] != "unclear": ok &= (c == "unclear") | (c == c[k]); sc = sc + .2 * (c != "unclear")
        else: sc = sc - .1 * (c != "unclear")
        ok &= (sc >= .45) & ((nn >= 1) | same); j = np.where(ok)[0]; j = j[np.lexsort((s.day[j], -sc[j]))][:6]; return j, sc[j]
def call(rule, d1, sc, w=1.5):
    up = sc[d1 >= .1].sum() + w * (rule == "up"); dn = sc[d1 <= -.1].sum() + w * (rule == "down"); return 0 if up == dn else 1 if up > dn else -1
def size(sign, d1, peak, sigma, votes, pool):
    """forecast.make_forecast through the original function."""
    sims = [dict(d1=float(a), peak_hours=None if not np.isfinite(p) else float(p)) for a, p in zip(d1, peak)][:5]; ev = dict(asset="A", factor="F", prediction=dict(direction="up" if sign > 0 else "down", similar=sims)); FC.MIN_THRESHOLD["A"] = .6; ms = dict(lenses=dict(A={k: dict(vote=v, ok=True, text="") for k, v in votes.items()})); r = FC.make_forecast(ev, float(sigma), ms, [dict(asset="A", factor="F", d1=float(x)) for x in pool]); return abs(r["mid"]), r["window_hours"], r["probability"]

# ------------------------------------------------------------------ the replayed Bitcoin forecasts
def delays(n, seed=226):
    """Minutes between the first headline and MINT's decision: median 9, three quarters within 97, none over a day."""
    return np.clip(np.exp(math.log(9) + math.log(97 / 9) / .6745 * np.random.default_rng(seed).standard_normal(n)), 1, 1439)
def votes(h1):
    """market.py's volume vote and buyer/seller vote (taker share and up-hours share; the order book is not in the archive), at each closed hour."""
    v = h1.v.rolling(24).sum(); n = h1.v.shift(24).rolling(480, min_periods=120).mean() * 24; ch = h1.c / h1.o.shift(23) - 1; vol = np.where((v / n >= 1.25) & (ch.abs() >= .002), np.sign(ch), 0); tk = h1.buy.rolling(24).sum() / v; up = (h1.v * (h1.c > h1.o)).rolling(24).sum(); dn = (h1.v * (h1.c < h1.o)).rolling(24).sum(); bp = up / (up + dn); sv = lambda x, a: np.where(x >= a, 1, np.where(x <= 1 - a, -1, 0)); a, c = sv(tk, .53), sv(bp, .56); bs = np.where(a * c < 0, 0, np.sign(a + c)); return pd.DataFrame(dict(volume=vol, buy_sell=bs), h1.index + H)
def build_btc(h=None, seed=226, tag="btc"):
    h = heads() if h is None else h; E = events(h, "Bitcoin"); p, lo = minutes(); h1 = hourly(); V = votes(h1); lr = np.log(h1.c).diff(); s30 = (lr.rolling(720, min_periods=48).std() * 24 ** .5 * 100); s8 = (lr.rolling(191, min_periods=48).std() * 24 ** .5 * 100); s30.index = s8.index = h1.index + H
    M = lambda t: (np.asarray(t, "datetime64[s]").astype("int64") // 60 - lo).astype(int); t0 = np.array([e["t"] for e in E], "datetime64[s]"); dl = delays(len(E), seed); made = t0 + (dl * 60).astype("timedelta64[s]"); o = np.argsort(made, kind="stable"); E = [E[i] for i in o]; t0, made, dl = t0[o], made[o], dl[o]; i0, im = M(t0), M(made); N = len(p); keep = (i0 > 1441) & (im + 1 < N); E = [e for e, k in zip(E, keep) if k]; t0, made, dl, i0, im = (x[keep] for x in (t0, made, dl, i0, im)); n = len(E)
    L = Lib(E, "Bitcoin", [e for e in json.load(open(f"{CHAL}/starter_library.json"))["events"] if e["asset"] == "Bitcoin" and e["date"] < "2025-07-01"]); dc = h1.c.resample("D").last(); st_d1 = []
    for e in L.day[:L.n0]: e = pd.Timestamp(e); st_d1.append(100 * (dc[e] / dc[e - D] - 1))
    at = lambda i: np.where(i < N, p[np.minimum(i, N - 1)], np.nan); d1 = np.r_[st_d1, 100 * (at(im + 1440) / p[im] - 1)]; known_t = np.r_[(L.day[:L.n0] + np.timedelta64(1, "D")).astype("datetime64[s]"), made + np.timedelta64(1, "D")]; pk = np.full(L.n0 + n, np.nan); hr = np.arange(0, 168) * 60; R = []
    hx = np.searchsorted(s30.index.values, made, "right") - 1; cause = {"up": 1, "down": -1, "unclear": 0}
    for i, e in enumerate(E):
        kn = known_t <= made[i]; j, sc = L.similar(i, kn, d1); rule = L.cause[L.n0 + i]; side = call(rule, d1[j], sc); lib = call("", d1[j], sc); row = dict(rule=cause[rule], lib=lib, side=side, nsim=len(j)); mg = side if side else (lib or cause[rule] or -1); vt = V.iloc[hx[i]]; sg = s30.iloc[hx[i]]; q = pk[j].copy(); q[known_t[j] + np.timedelta64(6, "D") > made[i]] = np.nan
        pool = d1[:L.n0 + i][(L.f[:L.n0 + i] == e["f"]) & kn[:L.n0 + i] & np.isfinite(d1[:L.n0 + i])][-400:] if not (np.sign(d1[j]) == mg).any() else []; row["mid"], row["win"], row["prob"] = size(mg, d1[j], q, sg, dict(vt.astype(int)), pool); row["vol_vote"], row["bs_vote"] = vt.values
        path = 100 * (at(im[i] + hr) / p[im[i]] - 1); path = path[np.isfinite(path)]; a = int(np.argmax(mg * path)); pk[L.n0 + i] = a if mg * path[a] > 0 and np.sign(path[a]) == np.sign(d1[L.n0 + i]) else np.nan
        S = e["src"]; row |= dict(f=e["f"], old=e["old"], n_made=len({s for t, s in S if t <= made[i]}), n_24h=len({s for t, s in S if t <= t0[i] + np.timedelta64(1, "D")}), n_all=len({s for t, s in S})); R.append(row)
    r = pd.DataFrame(R); r["t0"], r["made"], r["age"], r["i"] = t0, made, dl, im; r["d1"] = d1[L.n0:]; r["sigma"] = s8.values[hx]; r["sig_win"] = r.sigma * np.sqrt(r.win.clip(lower=1) / 24); r["trend"] = 100 * (p[im] / p[im - 1440] - 1); r["react"] = 100 * (p[im] / p[i0] - 1); r["n_known"] = [int((known_t <= m).sum()) for m in made]; r.to_parquet(f"{W}/ev_{tag}.parquet"); return r
def build_gold():
    """Gold: day-stamped headlines, GLD daily bars from Nov 2004. Call at the end of the day, entry at the next session's open."""
    y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", filters=[("m", "==", "GLD")]).set_index("date").sort_index(); y = y[y.index < END]; g = y.adj / y.c; O_, C_ = (y.o * g).values, y.adj.values; hi, lw = (y.h * g).values, (y.l * g).values; ix = y.index.values; lr = pd.Series(np.log(C_)).diff(); sg = (lr.rolling(30, min_periods=20).std() * 100).values; vr = (y.v / y.v.shift(1).rolling(20, min_periods=10).mean()).values; ch = np.r_[np.nan, C_[1:] / C_[:-1] - 1]
    E = events(gold_heads(), "Gold"); t0 = np.array([e["t"] for e in E], "datetime64[ns]"); k0 = np.searchsorted(ix, t0, "right") - 1; keep = (k0 > 40) & (k0 + 2 < len(ix)); E = [e for e, k in zip(E, keep) if k]; t0, k0 = t0[keep], k0[keep]; n = len(E); L = Lib(E, "Gold", []); d1 = 100 * (C_[k0 + 1] / C_[k0] - 1); known = ix[k0 + 1]; cause = {"up": 1, "down": -1, "unclear": 0}; R = []
    for i, e in enumerate(E):
        kn = known <= ix[k0[i]]; j, sc = L.similar(i, kn, d1); rule = L.cause[i]; side = call(rule, d1[j], sc); lib = call("", d1[j], sc); mg = side or lib or cause[rule] or 1; k = k0[i]; vv = int(np.sign(ch[k])) if vr[k] >= 1.25 and abs(ch[k]) >= .002 else 0; f = d1[:i][(L.f[:i] == e["f"]) & kn[:i]][-400:] if not (np.sign(d1[j]) == mg).any() else []; mid, win, pr = size(mg, d1[j], np.full(len(j), np.nan), sg[k], dict(volume=vv, buy_sell=0), f); R.append(dict(rule=cause[rule], lib=lib, side=side, nsim=len(j), mid=mid, win=win, prob=pr, f=e["f"], old=e["old"], k=k, sigma=sg[k], sig_win=sg[k] * max(win / 24, 1) ** .5, trend=100 * ch[k], d1=d1[i], next=100 * (C_[k + 1] / O_[k + 1] - 1)))
    r = pd.DataFrame(R); r["t0"] = t0; r.to_parquet(f"{W}/ev_gold.parquet"); pd.DataFrame(dict(o=O_, h=hi, l=lw, c=C_), y.index).to_parquet(f"{W}/gld.parquet"); return r
if __name__ == "__main__" and sys.argv[1:] == ["gold"]:
    r = build_gold(); print(len(r), r.f.value_counts().to_dict(), r.t0.min(), r.t0.max()); print(r[["mid", "win", "prob", "nsim", "sig_win", "rule", "lib", "side"]].describe().round(2))
if __name__ == "__main__" and sys.argv[1:] == ["build"]:
    import time; t = time.time(); r = build_btc(); print(len(r), time.time() - t); print(r.f.value_counts().to_dict(), r.old.mean(), r.groupby(r.made.dt.year).size().to_dict()); print(r[["mid", "win", "prob", "nsim", "n_24h", "sig_win", "age"]].describe().round(2)); print(r[["rule", "lib", "side"]].apply(lambda s: s.value_counts(normalize=True)).round(2)); print("alerts", ((r.f != "B4") & ~r.old & (r.prob >= .55) & (r.side != 0)).sum())
