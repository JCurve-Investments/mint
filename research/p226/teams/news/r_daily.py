"""Bitcoin news clues by day: the replay's calls, Claude's labels, headline balance, repeats, words, importance, the combined model. usage: r_daily.py [part...]"""
from common_out import *
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler
NEW = "2024-01-01"; R = b.rets().btc; h1 = hourly()
def ev(): return pd.read_parquet(f"{W}/ev_btc.parquet")
def by_day(r, x): d = r.made.dt.floor("D"); s = x.groupby(d.values).mean(); return s
def lean(s):
    """Average call of the day minus its own past lean; days without a call = 0."""
    ix = pd.date_range(s.index[0], s.index[-1]); z = s.shift(1).rolling(365, min_periods=30); q = ((s - z.mean()) / z.std().clip(lower=.2)).clip(-3, 3).dropna(); return q.reindex(ix[ix >= q.index[0]]).fillna(0)
def calls():
    r = ev(); o = {}
    f24 = r.d1 / r.sigma                                                     # next 24 hours from the decision
    for code, c in (("NEWS-DIR", "side"), ("NEWS-RULES", "rule"), ("NEWS-LIB", "lib")):
        q = r[r[c] != 0]; z = lean(by_day(q, q[c].astype(float))); k = q.d1.notna(); hit = (np.sign(q[c]) == np.sign(q.d1))[k]; g = q[k].assign(w=hit.values, dn=(q.d1[k] < 0).values, bl=(q.i[k] // 7200).values); per = {}
        for nm, m in (("all", g.made > "2000"), ("to 2023", g.made < NEW), ("2024 on", g.made >= NEW)):
            e = g[m]
            if not len(e): continue
            const = max(e.dn.mean(), 1 - e.dn.mean()); lean_ = e[c].gt(0).mean(); same = lean_ * (1 - e.dn.mean()) + (1 - lean_) * e.dn.mean(); u = e.groupby("bl").agg(s=("w", "sum"), n=("w", "size")); v = u.s - e.w.mean() * u.n; per[nm] = dict(n=len(e), blocks=len(u), hit=100 * e.w.mean(), se=100 * float((v ** 2).sum() ** .5 / len(e)), best_constant=100 * const, always_down=100 * e.dn.mean(), same_mix_by_chance=100 * same)
        clue(code, z, "btc", "direction", split=NEW, lab=dict(h=1, halflife=.5, active=round(float((z != 0).mean()), 2)), hits=per); print("   hits", json.dumps(b.clean(per)))
def reader():
    """Reader A's cards: number i of the shuffled list is the i-th key of reader_b.json. A card covers the 24 h ending 2 h before the first buy of its 12-hour slot; its position is taken at the slot's end."""
    I = "/home/user/wt/e8/research/ideal/news/out"; K = list(json.load(open(f"{I}/reader_b.json"))["btc_2"]); B = json.load(open(f"{I}/reader_b.json"))["btc_2"]; A = {}
    for l in open(f"{I}/reader_a_btc.txt"):
        for x in l.split(): i, v = re.match(r"(\d+)([RBP]K?)$", x).groups(); A[int(i)] = v
    d = pd.DataFrame(dict(g=[int(K[i]) for i in A], v=list(A.values()))); d["w"] = [bool(B[K[i]]) for i in A]; d["t"] = pd.to_datetime((d.g + 1) * 43200, unit="s"); d = d[d.t < "2025-01-01"].sort_values("t").reset_index(drop=True); c = h1.c.copy(); c.index = c.index + H; lc = np.log(c); at = lambda t: lc.reindex(pd.DatetimeIndex(t), method="ffill").values; v = lc.diff().rolling(720, min_periods=100).std() * 24 ** .5; s = v.reindex(pd.DatetimeIndex(d.t), method="ffill").values
    d["same"] = (at(d.t - 12 * H) - at(d.t - 36 * H)) / s; d["next"] = (at(d.t + D) - at(d.t)) / s; d["let"] = d.v.str[0]; d["known"] = d.v.str.endswith("K"); forced = np.where(d.let == "R", 1, -1); free = np.where(d.known, 0, d.let.map(dict(R=1, B=-1, P=0))); words = np.where(d.w, 1, -1); mk = lambda x: pd.Series(x, d.t).astype(float).groupby(lambda t: (t - pd.Timedelta(seconds=1)).floor("D")).mean()
    T = {k: [int(len(x)), float(x.same.mean()), float(x.same.std() / len(x) ** .5), float(x.next.mean()), float(x.next.std() / len(x) ** .5), float((x.next > 0).mean())] for k, x in d.groupby("let")} | {"recognised": float(d.known.mean())}; sc = d.let.map(dict(R=1, B=-1, P=0)).astype(float); z4 = dict(h=1, halflife=.5)
    za = lean(mk(forced)); clue("NEWS-AI", za, "btc", "direction", split=NEW if (za.index >= NEW).sum() > 100 else None, lab=dict(z4, active=round(float((za != 0).mean()), 2)), table=T)
    zr = mk(free); zr = zr[zr != 0]; zr = lean(mk(free)); zr = zr.where(mk(free).reindex(zr.index).fillna(0) != 0, 0.); clue("READER-R2", zr, "btc", "direction", split=NEW if (zr.index >= NEW).sum() > 100 else None, lab=dict(z4, active=round(float((zr != 0).mean()), 2)), table=T, calls=int((free != 0).sum()), hit=float((np.sign(d.next)[free != 0] == free[free != 0]).mean()), up_share=float((d.next[free != 0] > 0).mean()))
    a = b.link(sc.values, d.same.values, L=30); w = b.link(np.where(d.w, 1., 0.), d.same.values, L=30); nk = b.link(sc[~d.known].values, d.same[~d.known].values, L=30); g = np.random.default_rng(1); rk = lambda x: (st.rankdata(x) - len(x) / 2) / np.std(st.rankdata(x)); X = np.c_[rk(sc) * rk(d.same), rk(d.w.astype(float)) * rk(d.same)]; n = len(X); i = (g.integers(0, n - 30, (2000, n // 30))[:, :, None] + np.arange(30)).reshape(2000, -1); df = X[i, 0].mean(1) - X[i, 1].mean(1); hf = d.t < d.t.iloc[n // 2]; parts = [dict(name=nm, value=k["link"], se=k["se"], n=k["n"]) for nm, k in (("first half", b.link(sc[hf].values, d.same[hf].values, L=30)), ("second half", b.link(sc[~hf].values, d.same[~hf].values, L=30)))]
    f = b.link(sc.values, d.next.values, L=30); keep("READER-R1", validity=dict(claude=a, words=w, not_recognised=nk, better_than_words=[float(X[:, 0].mean() - X[:, 1].mean()), float(df.std())], parts=parts), forecast=f | dict(periods=[dict(name=nm, value=k["link"], se=k["se"], n=k["n"]) for nm, k in (("first half", b.link(sc[hf].values, d.next[hf].values, L=30)), ("second half", b.link(sc[~hf].values, d.next[~hf].values, L=30)))]), table=T); print("reader same-day", a, "words", w, "not known", nk, X.mean(0), df.std(), T)
def model():
    """Stage 2's combined classifier: market state and news at each call, next 24 hours, yearly refits on the past."""
    r = ev(); r = r[(r.d1.notna())].reset_index(drop=True); c = h1.c.copy(); c.index = c.index + H; lc = np.log(c); v = lc.diff().rolling(720, min_periods=100).std() * 24 ** .5; F = pd.DataFrame({f"r{n}": (lc - lc.shift(n)) / (v * (n / 24) ** .5) for n in (4, 24, 168, 720)}); F["vol"] = np.log(v); F["volchg"] = np.log(lc.diff().rolling(24).std() / lc.diff().rolling(720, min_periods=100).std()); F["gap200"] = (lc - lc.rolling(4800, min_periods=1000).mean()) / v; F["hour"] = np.sin(2 * np.pi * F.index.hour / 24); X = F.reindex(pd.DatetimeIndex(r.made), method="ffill").reset_index(drop=True); M = list(X); X["side"], X["rule"], X["lib"] = r.side, r.rule, r.lib; X["big"] = np.log1p(r.n_made); X["prob"] = (r.prob - .5) * r.side; X["age"] = np.log(r.age); X["pre"] = r.react / r.sigma * r.side; X["vol_vote"], X["bs"] = r.vol_vote, r.bs_vote; NW_ = [q for q in X if q not in M]; ok = X.notna().all(axis=1); r, X = r[ok].reset_index(drop=True), X[ok].reset_index(drop=True); y = (r.d1 > 0).astype(int).values; P_ = {k: np.full(len(r), np.nan) for k in ("market", "news", "both", "base")}; yr = r.made.dt.year.values
    for Y in range(2021, 2026):
        te = yr == Y; tr = (r.made < pd.Timestamp(f"{Y}-01-01") - 2 * D).values
        if te.sum() == 0: continue
        P_["base"][te] = y[tr].mean()
        for k, col in (("market", M), ("news", NW_), ("both", M + NW_)): sc = StandardScaler().fit(X[col][tr]); m = LogisticRegression(C=.1, max_iter=500).fit(sc.transform(X[col][tr]), y[tr]); P_[k][te] = m.predict_proba(sc.transform(X[col][te]))[:, 1]
    k = np.isfinite(P_["both"]); e = {n: (p[k] - y[k]) ** 2 for n, p in P_.items()}; bl = (r.i.values[k] // 7200); per = lambda m: {n: float(1 - e[n][m].mean() / e["base"][m].mean()) for n in ("market", "news", "both")}; ne = (r.made.values[k] >= np.datetime64(NEW)); q = pd.DataFrame(dict(d=e["market"] - e["both"], bl=bl)).groupby("bl").d.agg(["sum", "size"]); mu = q["sum"].sum() / q["size"].sum(); se = float(((q["sum"] - mu * q["size"]) ** 2).sum() ** .5 / q["size"].sum()); S = dict(skill=per(np.ones(k.sum(), bool)), old=per(~ne), new=per(ne), both_minus_market=[float(mu / e["base"].mean()), se / e["base"].mean()], hit=float(((P_["both"][k] > .5) == y[k]).mean()), up=float(y[k].mean()), n=int(k.sum()), episodes=int(len(q)))
    p = pd.Series(P_["both"][k], r.made[k].values); s = p.groupby(p.index.floor("D")).mean(); z = lean(s - .5) if False else None; x = s; q = x.shift(1).rolling(365, min_periods=30); zz = ((x - q.mean()) / q.std()).clip(-3, 3).dropna(); ix = pd.date_range(zz.index[0], zz.index[-1]); zz = zz.reindex(ix).fillna(0); lb = dict(h=1, halflife=.5); clue("S2-NEWSMKT", zz, "btc", "direction", split=NEW, lab=dict(lb, active=round(float((zz != 0).mean()), 2)), skill=S); a = zz.abs().where(zz != 0); hi = a.shift(1).rolling(365, min_periods=30).quantile(2 / 3).ffill(); zs = zz.where(a >= hi, 0.).fillna(0); clue("S2-ABSTAIN", zs, "btc", "direction", split=NEW, lab=dict(lb, active=round(float((zs != 0).mean()), 2)), kept=float((zs != 0).sum() / (zz != 0).sum()))
    y1 = nxt().reindex(zz.index); w = zz != 0; h = np.sign(zz) == np.sign(y1); H_ = dict(all=[int(w.sum()), float(h[w].mean())], kept=[int((zs != 0).sum()), float(h[zs != 0].mean())], old=[float(h[w & (w.index < NEW)].mean()), float(h[(zs != 0) & (zs.index < NEW)].mean())], new=[float(h[w & (w.index >= NEW)].mean()), float(h[(zs != 0) & (zs.index >= NEW)].mean())]); a0 = pd.read_pickle(f"{R_}/S2-NEWSMKT.pkl"); a1 = pd.read_pickle(f"{R_}/S2-ABSTAIN.pkl"); j = a1["series"].index; keep("S2-ABSTAIN", hits=H_, against_all_calls=b.gain(a0["series"].reindex(j).fillna(0), a1["series"])); print("   skill", json.dumps(b.clean(S)), H_)
# ------------------------------------------------------------------ headline states by day
LS = "/home/user/wt/e8/research/confidence/base4.py"
def lists():
    s = open(LS).read(); g = dict(re=re); [exec(m, g) for m in re.findall(r"^(?:GOOD|BAD|TALK|BT) = .*$", s, re.M)]; g["COMMON"] = eval(re.search(r'^COMMON = (.*)$', s, re.M).group(1)); return g
def zt(s, days=90, m=30): q = s.shift(1).rolling(f"{days}D", min_periods=m); return ((s - q.mean()) / q.std()).clip(-3, 3)
def states():
    from collections import deque
    g = lists(); h = heads(); h = h[h.title.str.contains(g["BT"])].reset_index(drop=True); h["good"], h["bad"], h["talk"] = (h.title.str.contains(g[k]) for k in ("GOOD", "BAD", "TALK")); w4 = [frozenset(w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in g["COMMON"]) for s in h.title]; ts = h.t.values.astype("datetime64[s]").astype("int64"); inv = {}; n = len(h); old = np.zeros(n, bool); first = np.arange(n)
    for i, w in enumerate(w4):
        if len(w) < 3: continue
        cnt = {}
        for q in w:
            L = inv.setdefault(q, deque())
            while L and ts[i] - ts[L[0]] > 7 * 86400: L.popleft()
            for j in list(L)[-300:]: cnt[j] = cnt.get(j, 0) + 1
            L.append(i)
        m = [j for j, c in cnt.items() if c >= 4 and c >= .6 * min(len(w), len(w4[j]))]
        if m: first[i] = first[max(m)]; old[i] = ts[i] - ts[min(m)] > 86400
    h["old"], h["first"] = old, first; k = (h.t + pd.Timedelta(minutes=10)).dt.floor("D"); y = h[~h.talk]; bal = lambda x: x.groupby(k[x.index]).apply(lambda z: (z.good & ~z.bad).sum() - z.bad.sum(), include_groups=False); o = pd.DataFrame(dict(n=h.groupby(k).size())); m = y.groupby(k[y.index]).size(); o["balance"] = bal(y) / m.clip(lower=5).reindex(bal(y).index); s = y[y.old]; o["stale"] = (bal(s) / s.groupby(k[s.index]).size().clip(lower=5)); o["n_stale"] = s.groupby(k[s.index]).size(); fr = h[~h.old]; src = fr.groupby([k[fr.index], "first"]).source.nunique(); o["outlets"] = src.groupby(level=0).max(); o["stories3"] = (src >= 3).groupby(level=0).sum(); o = o.asfreq("D"); o.loc[o.n < 5, ["balance", "stale", "outlets"]] = np.nan; o.to_parquet(f"{W}/states.parquet"); h["k"] = k; return o, h
def balance():
    o, _ = states(); ly = nxt("btc", 5); z = zt(o.balance.dropna()).dropna(); z = z.reindex(pd.date_range(z.index[0], z.index[-1])).fillna(0); clue("HEADLINE-BALANCE", z, "btc", "size", y=ly, split=NEW); on = b.mint().h_btc.shift(-1).reindex(z.index) > 0; keep("HEADLINE-BALANCE", trend_in=fc(z[on], ly.reindex(z.index)[on], NEW), days_covered=int(o.balance.notna().sum()))
    x = o.stale.fillna(0.).where(o.n >= 5).dropna(); zs = -zt(x).dropna(); zs = zs.reindex(pd.date_range(zs.index[0], zs.index[-1])).fillna(0); clue("STALE-NEWS", zs, "btc", "size", y=ly, split=NEW); keep("STALE-NEWS", trend_in=fc(zs[on.reindex(zs.index)], ly.reindex(zs.index)[on.reindex(zs.index)], NEW), stale_days=int((o.n_stale > 0).sum()))
    # importance of the day's biggest new story against the size of the next day's move beyond past volatility
    q = np.log(o.outlets.dropna()); zi = zt(q, 60, 20).dropna(); lr = np.log1p(R); c = np.log(h1.c).diff() ** 2; rv = c.groupby(c.index.floor("D")).sum(); L = np.log(rv + 1e-8); X = pd.DataFrame(dict(h1=L, h5=np.log(rv.rolling(5).mean()), h22=np.log(rv.rolling(22).mean()))); y1 = L.shift(-1); e = pd.concat([X, y1.rename("y")], axis=1).dropna(); res = pd.Series(np.nan, e.index)
    for Y in range(2020, 2026): tr = e.index < f"{Y}-01-01"; te = e.index.year == Y; A = np.c_[np.ones(tr.sum()), X.loc[e.index][tr]]; bb = np.linalg.lstsq(A, e.y[tr], rcond=None)[0]; res[te] = e.y[te] - np.c_[np.ones(te.sum()), X.loc[e.index][te]] @ bb if te.sum() else res[te]
    zi = zi.reindex(pd.date_range(zi.index[0], zi.index[-1])).fillna(0); clue("MAG-NEWS", -zi, "btc", "derisk", y=-res, split=NEW); keep("MAG-NEWS", raw_bigger=fc(zi, y1.reindex(zi.index), NEW), big_days=int((zi > 1).sum()))
def words():
    o, h = states(); MONTH = "january february march april may june july august september october november december jan feb mar apr jun jul aug sep sept oct nov dec monday tuesday wednesday thursday friday saturday sunday week month year daily today".split(); COINS = "bitcoin btc ethereum eth ether xrp ripple doge dogecoin shib shiba inu solana sol cardano ada bnb litecoin ltc polkadot dot chainlink link avalanche avax tron trx stellar xlm luna terra matic polygon uniswap uni aave monero eos tezos pepe bonk sui aptos toncoin ton near filecoin cosmos atom algorand".split()
    from sklearn.feature_extraction.text import TfidfVectorizer
    T = h.groupby("k").title.apply(lambda x: " | ".join(x.str.lower().head(400))); T = T[o.n.reindex(T.index) >= 5]; r = R; l = np.log1p(r.fillna(0)); v = (r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5; C = pd.DataFrame({f"r{n}": l.rolling(n).sum() / (v * n ** .5) for n in (1, 7, 30, 90)}); C["v"] = np.log(v); y = nxt("btc", 5); p = pd.Series(np.nan, T.index); top = {}
    for Y in range(2021, 2026):
        tr = T.index[(T.index < pd.Timestamp(f"{Y}-01-01") - 6 * D)]; te = T.index[T.index.year == Y]; tr = tr[y.reindex(tr).notna()]
        if not len(te): continue
        A = np.c_[np.ones(len(tr)), C.reindex(tr).fillna(0)]; yy = y[tr].clip(-3, 3); t = yy - A @ np.linalg.lstsq(A, yy, rcond=None)[0]; vz = TfidfVectorizer(min_df=15, max_df=.8, sublinear_tf=True, token_pattern=r"[a-z]{3,}", max_features=4000, stop_words=MONTH + COINS); M_ = vz.fit_transform(T[tr]); m = Ridge(alpha=5).fit(M_, t); p[te] = m.predict(vz.transform(T[te])); wd = np.array(vz.get_feature_names_out()); a = np.argsort(m.coef_); top[Y] = [list(wd[a[-6:]]), list(wd[a[:6]])]
    z = zt(p.dropna()).dropna(); z = z.reindex(pd.date_range(z.index[0], z.index[-1])).fillna(0); clue("WORD-MODEL", z, "btc", "size", y=y, split=NEW, words=top); print(top)
if __name__ == "__main__":
    for f in sys.argv[1:] or ("calls", "reader", "model", "balance", "words"): globals()[f]()
