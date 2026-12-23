"""V2 family 5, news. usage: news.py build | choose | exam | sample. Headlines are private (CC BY-NC): nothing from them is written into this folder."""
from v2 import *
import faster as fast
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.metrics import roc_auc_score
P0 = pd.Timestamp("2019-11-10"); PV = f"{RAW}/v2/news_hours.pkl"
IRR = re.compile(r"\b(price prediction|best (crypto|coin|altcoin)|presale|casino|airdrop|top \d+|how to|what is|giveaway|sponsored|review|guide)\b", re.I); COIN = re.compile(BT.pattern + r"|\b(crypto|fed|sec|inflation|cpi|etf|exchange|stablecoin|tether|binance|coinbase|ftx|hack|market)", re.I)
def kinds(h):
    """Fixed rules, one column per kind."""
    t = h.title; rel = t.str.contains(COIN) & ~t.str.contains(IRR); talk = t.str.contains(TALK) | t.str.contains(UNSURE) | t.str.contains(r"\?"); good, bad = t.str.contains(GOOD), t.str.contains(BAD); return pd.DataFrame(dict(relevant=rel, talk=talk & rel, event=~talk & rel, good=good & ~bad & rel, bad=bad & ~good & rel))
def repeated(h):
    """Share of a headline's main words already seen in another headline of the last 24 hours (best match)."""
    from collections import defaultdict, Counter
    W = [W4(x) for x in h.title]; t = h.t.values.astype("datetime64[s]").astype(np.int64); ix = defaultdict(list); o = np.zeros(len(h))
    for i, w in enumerate(W):
        c = Counter()
        for q in w:
            L = ix[q]
            for j in reversed(L[-400:]):
                if t[i] - t[j] > 86400: break
                c[j] += 1
            L.append(i)
        if c and len(w): o[i] = c.most_common(1)[0][1] / len(w)
    return o
def build():
    h, C_, _ = heads(); h = h[(h.t >= P0) & (h.t < "2024-01-01")].reset_index(drop=True); print("headlines", len(h), "gaps", [(str(a)[:10], str(b)[:10]) for a, b in C_][:12]); K_ = kinds(h); K_["repeat"] = repeated(h); _, _, _, c = fast.m1("BTC"); c = pd.Series(c, pd.date_range(fast.E0, periods=len(c), freq="min"))[P0 - 40 * D:"2024-01-01"]; r5 = np.log(c[::5]).diff(); v = (r5 ** 2).resample("h", closed="right", label="right").sum(); H = pd.DataFrame(dict(v1=v, v4=v.rolling(4).mean(), v24=v.rolling(24).mean(), v168=v.rolling(168).mean(), y=v.rolling(4).mean().shift(-4), y24=v.rolling(24).mean().shift(-24))); H = np.log(H + 1e-8); lc = np.log(c.reindex(H.index)); H["ret1"] = lc.diff(); H["ret24"] = lc.diff(24); H["up"] = (lc > lc.shift(720)).astype(float); H["price"] = c.reindex(H.index)
    slot = (h.t + pd.Timedelta(minutes=10)).dt.ceil("h"); fresh = K_.repeat < .5; sd = np.exp(H.v24 / 2); mv = (H.ret1.abs() / sd > 1).reindex(slot).values; mv = np.where(pd.isna(mv), False, mv).astype(bool); up = H.up.reindex(slot).fillna(0).values > 0; F_ = pd.DataFrame(dict(all=1, relevant=K_.relevant, fresh=K_.relevant & fresh, stale=K_.relevant & ~fresh, talk=K_.talk, event=K_.event & fresh, good=K_.good & fresh, bad=K_.bad & fresh, agree=fresh & ((K_.good & up) | (K_.bad & ~up)), against=fresh & ((K_.bad & up) | (K_.good & ~up)), not_moved=K_.event & fresh & ~mv)).astype(float); N = F_.groupby(slot.values).sum().reindex(H.index).fillna(0); T_ = h.title[K_.relevant].groupby(slot[K_.relevant].values).agg(" . ".join).reindex(H.index).fillna(""); pd.to_pickle((H, N, T_), PV); save("news_build", dict(headlines=len(h), shares={k: float(K_[k].mean()) for k in K_}, hours=len(H)))
def data(day=False):
    H, N, T_ = pd.read_pickle(PV)
    if day: H["y"] = H.y24
    H = H.drop(columns="y24"); H = H[H.v168.notna() & H.y.notna() & (H.index >= P0 + 8 * D)]; N, T_ = N.reindex(H.index), T_.reindex(H.index); N1_ = np.log1p(N); m = N1_.rolling(720, min_periods=100).mean().shift(1); Z = ((N1_ - m) / (N1_.rolling(720, min_periods=100).std().shift(1) + .1)).fillna(0).clip(-4, 6); Z4 = Z.rolling(4, min_periods=1).mean().add_suffix("_4h"); Z = pd.concat([Z, Z4], axis=1); hr = pd.get_dummies(H.index.hour + 24 * (H.index.weekday >= 5)).values.astype(float); B = np.c_[H[["v1", "v4", "v24", "v168"]].values, np.log(np.abs(H.ret1.values) + 1e-4), hr]; return H, Z, T_, B
RULES = {"count only": ["all"], "fresh against stale": ["fresh", "stale"], "sorted kinds": ["fresh", "stale", "talk", "event", "good", "bad", "agree", "against", "not_moved"]}
def predict(H, Z, T_, B, tr, te, how, a):
    """Past-volatility forecast, then the news part fitted to what it got wrong. Returns both forecasts (log variance) for te."""
    y = H.y.values; b = Ridge(1.).fit(B[tr], y[tr]); e = y - b.predict(B); base = b.predict(B[te])
    if how in RULES: X = Z[[c for k in RULES[how] for c in (k, k + "_4h")]].values
    else:
        tv = TfidfVectorizer(min_df=30, max_df=.3, ngram_range=(1, 2), sublinear_tf=True, token_pattern=r"[a-z]{3,}", max_features=20000).fit(T_[tr]); X = tv.transform(T_)
        if how == "words and kinds": X = sparse.hstack([X, sparse.csr_matrix(Z[[c for k in RULES["sorted kinds"] for c in (k, k + "_4h")]].values * .1)]).tocsr()
    n = Ridge(a).fit(X[tr], e[tr]); s2 = e[tr].var(); q = n.predict(X[te]); s3 = (e[tr] - n.predict(X[tr])).var(); return base, base + q, q, s2, s3, n, (tv if how not in RULES else None)
def ql(y, f): d = np.exp(y - f); return d - np.log(d) - 1
def level(y, f): return f + np.log(np.mean(np.exp(y - f)))                          # correct the average level on training errors
def score(H, Z, T_, B, tr, te, how, a):
    base, new, q, *_ = predict(H, Z, T_, B, tr, te, how, a); k = np.flatnonzero(tr)[-4000:]; m = np.zeros(len(H), bool); m[k] = True; t2 = tr & ~m; m[k[:4]] = False; b0, n0, *_ = predict(H, Z, T_, B, t2, m, how, a); yv = H.y.values; cb, cn = np.log(np.mean(np.exp(yv[m] - b0))), np.log(np.mean(np.exp(yv[m] - n0))); base, new = base + cb, new + cn; y = yv[te]; g = pd.Series(ql(y, base) - ql(y, new), H.index[te]); wild = y > np.quantile(yv[tr], .95); return dict(gain=g, base=base, new=new, q=q, wild=wild, auc=[float(roc_auc_score(wild, base)), float(roc_auc_score(wild, new))], mean_loss=float(ql(y, base).mean()))
def splits(H, a): cut = pd.Timestamp(f"{a}-01-01"); return (H.index < cut - pd.Timedelta(hours=6)), (H.index >= cut) & (H.index < pd.Timestamp(f"{a + 1}-01-01") - pd.Timedelta(hours=5))
def choose():
    X = data(); tr, te = splits(X[0], 2022); O = {}
    for how in list(RULES) + ["words", "words and kinds"]:
        for a in ((100., 3000.) if how in RULES else (3., 20., 100.)): r = score(*X, tr, te, how, a); O[f"{how}, {a:g}"] = dict(gain_pct=100 * float(r["gain"].mean()) / r["mean_loss"], p=test(r["gain"], 8760, 24 * 14)["p"], auc=r["auc"])
    f = max(O, key=lambda k: O[k]["gain_pct"]); O["finalist"] = f; json.dump(dict(finalist=f), open("news_finalist.json", "w")); save("news_practice", O)
def exam():
    X = data(); H = X[0]; tr, te = splits(H, 2023); how, a = json.load(open("news_finalist.json"))["finalist"].rsplit(", ", 1); r = score(*X, tr, te, how, float(a)); O = dict(E10=dict(gain_pct=100 * float(r["gain"].mean()) / r["mean_loss"], **test(r["gain"], 8760, 24 * 14)), auc=r["auc"]); w = r["wild"]; g = np.random.default_rng(6); n = len(w); L = 336; df = []
    for _ in range(1500):
        i = (g.integers(0, n - L, n // L)[:, None] + np.arange(L)).ravel()
        if w[i].sum() > 5: df.append(roc_auc_score(w[i], r["new"][i]) - roc_auc_score(w[i], r["base"][i]))
    df = np.array(df); d = r["auc"][1] - r["auc"][0]; O["E11"] = dict(better_by=d, se=float(df.std()), p=float((df - df.mean() >= d).mean()), wild_hours=int(w.sum())); top = lambda f: float(w[f >= np.quantile(f, .95)].mean()); O["warnings_right_when_top_5pct"] = dict(base_rate=float(w.mean()), past=top(r["base"]), with_news=top(r["new"])); cal = lambda f: float(np.corrcoef(f, H.y.values[te])[0, 1]); O["forecast_link"] = [cal(r["base"]), cal(r["new"])]
    base, new, q, *_ = predict(*X, tr, tr, how, float(a)); lim = np.quantile(new, .95); lo = np.quantile(base, .95); T_ = {}; px = H.price[te]; idx = px.index; ret = px.pct_change().shift(-1).fillna(0); up = H.up[te].values; vol = np.exp(H.v168[te].values / 2) * 24 ** .5 * 365 ** .5; day = (idx.hour == 0); pos = pd.Series(np.where(day, up * np.minimum(.4 / vol, .85), np.nan), idx).ffill().fillna(0).values; B_ = {}
    for nm, f, l in (("price warning", r["base"], lo), ("price and news warning", r["new"], lim)): m = np.where(pd.Series(f >= l, idx).rolling(4, min_periods=1).max() > 0, .5, 1.); w_ = pos * m; k = w_.sum() / pos.sum(); c = lambda z: z * ret - .0006 * np.abs(np.diff(z, prepend=0)); A, Bb = (c(pos) * k).resample("D").sum(), c(w_).resample("D").sum(); B_[nm] = Bb; T_[nm] = dict(average_size=k, per_year=[36500 * A.mean(), 36500 * Bb.mean()], test=test(Bb - A, 365), worst_2pct_days=[100 * float(np.sort(z)[:7].mean()) for z in (A, Bb)])
    O["E12"] = T_; O["E12_news_against_price_warning"] = test(B_["price and news warning"] - B_["price warning"], 365); O["by_kind_2023"] = {k: float(st.spearmanr(X[1][k + "_4h"][te], (H.y.values - np.r_[np.zeros(0), Ridge(1.).fit(X[3][tr], H.y.values[tr]).predict(X[3])])[te])[0]) for k in RULES["sorted kinds"]}; save("news_exam", O)
def exam2():
    X = data(True); tr, te = splits(X[0], 2023); tr = tr & (X[0].index < pd.Timestamp("2022-12-30")); r = score(*X, tr, te, "sorted kinds", 100.); save("news_exam2", dict(E10b=dict(gain_pct=100 * float(r["gain"].mean()) / r["mean_loss"], **test(r["gain"], 8760, 24 * 28)), auc=r["auc"]))
def sample():
    h, _, _ = heads(); h = h[(h.t >= "2022-01-01") & (h.t < "2024-01-01")]; s = h[h.title.str.contains(COIN)].sample(150, random_state=11); s.to_pickle(f"{RAW}/v2/label150.pkl")
    for i, t in enumerate(s.title): print(i, t[:110])
def correct():
    """Correction round on 2022: the next 24 hours instead of 4 (news may act slowly), and only words with a strong brake."""
    X = data(True); tr, te = splits(X[0], 2022); tr = tr & (X[0].index < pd.Timestamp("2021-12-30")); O = {}
    for how, a in (("count only", 100.), ("fresh against stale", 100.), ("sorted kinds", 100.), ("sorted kinds", 3000.), ("words", 300.), ("words", 1000.)): r = score(*X, tr, te, how, a); O[f"{how}, {a:g}"] = dict(gain_pct=100 * float(r["gain"].mean()) / r["mean_loss"], p=test(r["gain"], 8760, 24 * 14)["p"], auc=r["auc"])
    save("news_correct", O)
def reading():
    """The fixed rules against 150 headlines labelled by hand, blind (title only, before any score). E event, T talk or forecast, R price already moved, I routine or irrelevant."""
    s = pd.read_pickle(f"{RAW}/v2/label150.pkl"); L = dict(l.split(":") for l in open(os.path.join(H_, "labels150.txt")).read().split()); y = np.array([L[str(i)][0] for i in range(150)]); tone = np.array([L[str(i)][1:] or "0" for i in range(150)]); K_ = kinds(s); big = pd.Series(y).value_counts().to_dict(); ev, tk = K_.event.values, K_.talk.values; pr = lambda a, b: [float((a & b).sum() / max(a.sum(), 1)), float((a & b).sum() / max(b.sum(), 1))]; k = np.isin(tone, ["+", "-"]); g, b = K_.good.values, K_.bad.values; said = k & (g | b); O = dict(labels=big, event_right_and_found=pr(ev, y == "E"), event_or_price_right_and_found=pr(ev, np.isin(y, ["E", "R"])), talk_right_and_found=pr(tk, y == "T"), base_event=float((y == "E").mean()), base_talk=float((y == "T").mean()), tone_judged=int(said.sum()), tone_of=int(k.sum()), tone_right=float(((g & (tone == "+")) | (b & (tone == "-")))[said].mean())); save("news_reading", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
