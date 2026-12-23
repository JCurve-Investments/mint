"""CONF-1: headline tests A3-A6, A8, A7 and B4 with headlines. usage: parth.py build | a | text | var | b4h"""
from base4 import *
import parta, partb
LAST = "2025-01-20" if os.environ.get("CONFIRM") else "2023-12-31"     # amendment 2
def build():
    """24-hour news state 2 hours before each 6-hour mark. Only windows fully inside downloaded page runs count."""
    H, C, n = heads(); print("pages", n, "titles", len(H), "runs", len(C)); H["w"] = [W4(x) for x in H.title]; H["b"] = H.title.str.contains(BT); H["good"] = H.title.str.contains(GOOD); H["bad"] = H.title.str.contains(BAD); H["talk"] = H.title.str.contains(TALK); H["un"] = H.title.str.contains(UNSURE); H = H[H.b & (H.w.str.len() > 2)].reset_index(drop=True); ts = H.t.values; W = H.w.values
    inv = {}; first = np.zeros(len(H), int); old = np.zeros(len(H), bool); outl = [set() for _ in range(len(H))]; src = H.source.values; W7 = np.timedelta64(7, "D"); D1 = np.timedelta64(24, "h")     # story clusters: 4+ shared words and 60% of the shorter title, past 7 days
    for i in range(len(H)):
        cnt = {}
        for w in W[i]:
            L = inv.setdefault(w, deque_())
            while L and ts[i] - ts[L[0]] > W7: L.popleft()
            for j in list(L)[-300:]: cnt[j] = cnt.get(j, 0) + 1
            L.append(i)
        m = [j for j, c in cnt.items() if c >= 4 and c >= .6 * min(len(W[i]), len(W[j]))]; first[i] = first[max(m)] if m and ts[i] - ts[first[max(m)]] <= W7 else i; old[i] = bool(m) and ts[i] - ts[min(m)] > D1
    H["first"] = first; H["old"] = old; L = np.log(px6().resample("h").ffill()); T6 = pd.date_range("2019-11-03", LAST, freq="6h"); O = []; cs = np.array([c[0] for c in C]); ce = np.array([c[1] for c in C]); vol = np.log(px6()).diff().ewm(halflife=80).std() * 2; p6 = np.log(px6())
    for t in T6:
        b = np.datetime64(t - LAG2); a = b - D1; k = np.searchsorted(cs, a, "right") - 1
        if k < 0 or ce[k] < b: continue
        i, j = np.searchsorted(ts, a), np.searchsorted(ts, b); x = H.iloc[i:j]
        if len(x) < 5: continue
        y = x[~x.talk]; bal = lambda z: (z.good & ~z.bad).sum() - z.bad.sum(); f = y[~y.old]; g = f.groupby("first").agg(n=("source", "nunique"), good=("good", "max"), bad=("bad", "max")); g = g[g.n >= 2]; fb = ((g.good & ~g.bad).sum() - g.bad.sum()) / max(3, len(g)); mv = p6.get(t, np.nan) - p6.get(t - D, np.nan); priced = np.sign(fb) * mv > .5 * vol.get(t, np.nan); s = y[y.old]; O.append(dict(t=t, n=len(x), balance=bal(y) / max(5, len(y)), fresh=0. if priced else fb, fresh_raw=fb, stale=bal(s) / max(5, len(s)), unsure=x.un.mean(), sources=x.source.nunique(), text=" | ".join(x.title.values[:400])))
    o = pd.DataFrame(O).set_index("t"); o.to_parquet(f"{C1}/state.parquet"); save("h_coverage", dict(pages=n, titles_kept=len(H), decisions_covered=len(o), of=len(T6), by_year={int(y): round(float(len(g) / (1461 if y != 2019 and y != 2025 else {2019: 236, 2023: 1457, 2025: 80}[y])), 2) for y, g in o.groupby(o.index.year)}, repeated_share=float(H.old.mean())))
from collections import deque as deque_
def fr():
    d = parta.frame("btc")["2019-11-03":LAST]; s = pd.read_parquet(f"{C1}/state.parquet"); s = s[s.index.hour == 6]; b = s[["balance", "fresh", "fresh_raw", "stale", "unsure", "n"]].copy()
    for c in ("balance", "fresh", "fresh_raw", "stale"): b[c + "_z"] = zt(b[c])
    b["n_z"] = zt(np.log(b.n)); b["unsure_z"] = zt(b.unsure); return d.join(b), s
def a():
    d, _ = fr(); O = {"days": int(d.balance.notna().sum()), "invested days": int((d.on * d.balance.notna()).sum())}
    for n, c, sg in (("A3 balance", "balance_z", 1), ("A4 fresh, agreed, not priced", "fresh_z", 1), ("shown: fresh and agreed, priced or not", "fresh_raw_z", 1), ("A5 stale", "stale_z", -1)): O[n] = parta.both(d, c, sg)
    z = d[d.fresh != 0]; O["A4 decisions with a value that is not zero"] = int((z.fresh.notna() & (z.on > 0)).sum()); O["A4 on those only"] = parta.both(z, "fresh_z"); O["table balance"] = parta.table(d, "balance_z"); O["table fresh"] = parta.table(d, "fresh_z"); O["headline balance and GDELT tone agree (rank link)"] = float(st.spearmanr(d.balance_z, d.tone, nan_policy="omit")[0]); k = (d.on > 0) & d.balance_z.notna() & d.tone.notna(); X = d[k][parta.CT].values; O["A1 tone on the same days"] = link(clean_rank(d.tone[k].values, X), clean_rank(d.y5[k].values, X)); save("a_headlines", O)
def text():
    """A6: ridge on word counts, trained on earlier years only."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import Ridge
    d, s = fr(); e = d[d.balance.notna()].copy(); e["text"] = s.text.reindex(e.index); e["c5"] = clean_rank(e.y5.values, e[parta.CT].values); e["p"] = np.nan; O = {}; top = {}
    for y in range(2021, 2026):
        tr = (e.index < pd.Timestamp(f"{y}-01-01") - 6 * D) & e.y5.notna(); te = e.index.year == y
        if te.sum() == 0: continue
        z = e[tr]; c = clean_rank(z.y5.values, z[parta.CT].values); v = TfidfVectorizer(min_df=15, max_df=.8, sublinear_tf=True, token_pattern=r"[a-z]{3,}", max_features=4000); A = v.fit_transform(z.text.str.lower()); m = Ridge(alpha=5).fit(A, c); e.loc[te, "p"] = m.predict(v.transform(e.text[te].str.lower())); w = np.argsort(m.coef_); f = np.array(v.get_feature_names_out()); top[y] = [list(f[w[-8:]]), list(f[w[:8]])]
    O["A6"] = parta.both(e[e.p.notna()], "p"); O["all days, trend on or off"] = parta.both(e[e.p.notna()], "p", on=False)["y5"]; O["words for a rise, words for a fall"] = top; save("a_text", O)
def var():
    """A7, A8: news volume and uncertainty for next-day variance beyond past volatility and option prices; yearly refits, 2021-."""
    d, s = fr(); c = kl("spot").c; r2 = np.log(c).diff() ** 2; rv = r2.rolling(24).sum(); g = pd.DataFrame(index=d.index); g["y"] = np.log(rv.reindex(d.index + D).values); g["h1"] = np.log(rv.reindex(d.index).values); g["h5"] = np.log(r2.rolling(120).mean().reindex(d.index).values); g["h22"] = np.log(r2.rolling(528).mean().reindex(d.index).values); m = d.index.normalize(); g["iv"] = np.log(partb.at(iv1d(), m, 3)); g["atm"] = np.log(partb.at(skew().atm, m, 3)); g["gd"] = d.news.values; g["un"] = d.unsure_z.values; g["n"] = d.n_z.values; B = ["h1", "h5", "h22", "iv", "atm"]; O = {}
    for nm, x in (("A7 GDELT news volume", ["gd"]), ("A8 uncertainty words", ["un"]), ("shown: number of headlines", ["n"])):
        e = g[B + x + ["y"]].dropna(); f = {}
        for k, cols in (("b", B), ("n", B + x)):
            p = pd.Series(np.nan, e.index)
            for y in range(2021, 2026):
                tr = e.index < pd.Timestamp(f"{y}-01-01") - 2 * D; te = e.index.year == y
                if te.sum() == 0: continue
                A = np.c_[np.ones(tr.sum()), e[cols][tr]]; b = np.linalg.lstsq(A, e.y[tr], rcond=None)[0]; p[te] = np.exp(np.c_[np.ones(te.sum()), e[cols][te]] @ b + (e.y[tr] - A @ b).var() / 2)
            f[k] = p.dropna()
        Y = np.exp(e.y.reindex(f["b"].index)); ql = lambda q: (Y / q - np.log(Y / q) - 1).values; O[nm] = loss_stats(ql(f["b"]), ql(f["n"]))
    save("a_variance", O)
def b4h():
    s = pd.read_parquet(f"{C1}/state.parquet"); p = px6(); O = {}; a0, b0 = "2020-02-01", pd.Timestamp(LAST); cut = lambda x: x[:b0]; base = cut(btc_books(p)[0])
    def f(col, sg=1, th=.5, k=.25):
        def g(h, q): z = zt(s[s.index.hour == h][col]); return partb.lvl(sg * z.reindex(q.index).fillna(0).values, th, k)
        return g
    def c(x): g = gain_stats(base[a0:], x[a0:], base[a0:].index); return {k: g[k] for k in ("gain", "se", "p", "halves", "years_better", "per_year", "sharpe", "worst_fall")}
    O["B4 with headline balance"] = c(cut(btc_books(p, f("balance"))[0])); O["neighbours"] = {n: c(cut(btc_books(p, f("balance", *v))[0]))["gain"] for n, v in {"any side": (1, 0., .25), "strong only": (1, 1., .25), "strength 0.1": (1, .5, .1), "strength 0.5": (1, .5, .5)}.items()}; O["shown: fresh, agreed, not priced"] = c(cut(btc_books(p, f("fresh"))[0])); O["shown: opposite rule"] = c(cut(btc_books(p, f("balance", -1))[0])); O["shown: less risk when uncertainty is high"] = c(cut(btc_books(p, lambda h, q: np.where(zt(s[s.index.hour == h].unsure).reindex(q.index).fillna(0).values > 1, .5, 1.))[0])); save("b4_headlines", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
