"""Is a check of the cause faster than returns? Bitcoin-like worlds where the trend stops; ten linked coins. Then real coins."""
from lib import *
import worlds
P = 365; YR = 16; ST = 6; T = YR * P; B = 30; nm = T // B; g = "coin"; s0 = float(sys.argv[1]) if len(sys.argv) > 1 else 2.; N = 700; LINK = float(sys.argv[2]) if len(sys.argv) > 2 else .65
@njit(cache=True)
def _ll(q, s, phi, m):
    T = len(q); R = 1 - s * s; Q = s * s * (1 - phi * phi); V = s * s; d = 0.; L = np.zeros(T)
    for u in range(T): S = V + R; e = q[u] - m - d; L[u] = -.5 * (np.log(S) + e * e / S); k = V / S; d = phi * (d + k * e); V = phi * phi * V * (1 - k) + Q
    return L
def one_world(seed, dies, M=10, prem=.5):
    rng = np.random.default_rng([seed, 5]); t4 = lambda *n: rng.standard_t(4, n) / 2 ** .5; y = np.arange(T) / P; s = np.where((y >= ST) & dies, 0., s0); lv = np.zeros((T, M)); f = .5 ** (1 / 60); z = rng.normal(size=(T, M)) * .8 + rng.normal(size=(T, 1)) * .6; lv[0] = .45 * z[0]
    for t in range(1, T): lv[t] = f * lv[t - 1] + .45 * (1 - f * f) ** .5 * z[t]
    r = worlds.gen(t4(T), t4(T, M), lv - .2, rng.normal(size=T), rng.normal(size=(T, M)), np.full((T, M), 40.), s, np.full(T, prem), np.zeros(T), np.zeros(T), LINK); return evid(r, prem)
def evid(r, prem=.5):
    """monthly evidence [month, coin, kind]"""
    T, M = r.shape; o = np.zeros((T // B, M, 7))
    for i in range(M):
        W = holds(r[:, i], g, arms=[(1, 20)])[:, 0].astype(float); x = money(W, r[:, i], g) / (.4 / P ** .5); v = np.maximum(ewsd(r[:, i]), 1e-6); q = np.r_[0, np.clip(r[1:, i] / v[:-1], -4, 4)]; q /= q[100:].std(); on = W > 0; st = np.flatnonzero(on[1:] & ~on[:-1]) + 1; en = np.flatnonzero(~on[1:] & on[:-1]) + 1; c = np.r_[0, np.cumsum(q)]; t = np.arange(T); past = np.where(t >= 30, c[t] - c[np.maximum(t - 30, 0)], 0) / 30 ** .5
        A = P ** .5; phi = .5 ** (1 / 40); m = prem / A
        def ll(s): return _ll(q, s / A, phi, m)
        for j, a in enumerate((x, None, None, q * past, ll(s0) - ll(0.), np.abs(q * 0) + (past ** 2 - 1) / 30, None)):
            if a is not None: o[:, i, j] = a[:T // B * B].reshape(-1, B).sum(1)
        np.add.at(o[:, i, 1], np.minimum(st // B, T // B - 1), 1.); last = 0
        for e in en: a = st[st < e]; d = e - (a[-1] if len(a) else 0); o[min(e // B, T // B - 1), i, 2] += d < 12; o[min(e // B, T // B - 1), i, 6] += min(d, 90)
    return o
KEY = ["return of the rule", "number of trades", "trades under 12 days", "memory of prices (30 days)", "likelihood of a trend model", "length of 30-day moves", "days in finished trades"]
if __name__ == "__main__":
    good = np.stack([one_world(k, False) for k in range(N)]); bad = np.stack([one_world(5000 + k, True) for k in range(N)]); a = ST * P // B; w0 = 12; O = {}; Z0 = good[:N // 2, w0:]; Z1 = bad[:N // 2, a + 2:]; g2, b2 = good[N // 2:], bad[N // 2:]
    def run(lab, f):
        """f: evidence -> [world, month, features]; weights by linear discriminant on training worlds; CUSUM; mark: 63% of good test worlds alarmed in ten years"""
        A, B_ = f(Z0), f(Z1); A, B_ = A.reshape(-1, A.shape[-1]), B_.reshape(-1, B_.shape[-1]); m0, m1 = A.mean(0), B_.mean(0); S = np.atleast_2d(np.cov(A.T) + np.cov(B_.T)) / 2; w = np.linalg.solve(S, m1 - m0); L = lambda Z: (f(Z) - (m0 + m1) / 2) @ w
        def cs(Y):
            G = np.zeros(len(Y)); o = np.zeros_like(Y)
            for t in range(Y.shape[1]): G = np.maximum(0, G + Y[:, t]); o[:, t] = G
            return o
        c0, c1 = cs(L(g2[:, w0:])), cs(L(b2[:, w0:])); mark = np.quantile(c0[:, :120].max(1), 1 - .632); k = a - w0; ok = c1[:, :k].max(1) <= mark; h = c1[ok, k:] > mark; q = np.where(h.any(1), h.argmax(1) + 1, 999); sep = float(((m1 - m0) @ w) ** .5 * 12 ** .5); O[lab] = dict(separation_per_root_year=sep, months=[None if x > 900 else float(x) for x in np.quantile(q, [.25, .5, .75])], within_1_2_3_years=[float((q <= y * 12).mean()) for y in (1, 2, 3)]); print(f"{lab:55s}", clean(O[lab]))
    for j, k in enumerate(KEY): run(k + ", one coin", lambda Z, j=j: Z[:, :, 0, j:j + 1])
    run("number, short trades and length together, one coin", lambda Z: Z[:, :, 0][..., [1, 2, 6]]); run("everything but returns, one coin", lambda Z: Z[:, :, 0, 1:]); run("return of the rule, average of ten coins", lambda Z: Z[..., 0].mean(2)[..., None]); run("likelihood of a trend model, ten coins", lambda Z: Z[..., 4].mean(2)[..., None]); run("number, short trades and length, ten coins", lambda Z: Z[..., [1, 2, 6]].mean(2)); run("return of the rule and ten coins' likelihood", lambda Z: np.concatenate([Z[:, :, 0, :1], Z[..., 4].mean(2)[..., None]], -1))
    x = good[:, 12:, :, 0]; O["truth"] = dict(good=float(x.mean() * 365 / 30 / 365 ** .5 / (x[:, :, 0].std() * (365 / 30) ** .5 / 365 ** .5)), bad=float(bad[:, a + 2:, :, 0].mean() * 365 / 30 / 365 ** .5 / (bad[:, a + 2:, 0, 0].std() * (365 / 30) ** .5 / 365 ** .5))); print(O["truth"])
    # real coins: next quarter of a coin (and of Bitcoin) on the trend reward so far, own and others'
    MK = dev(); C = {k: v for k, v in MK.items() if v[1] == "coin"}; b = pd.read_parquet(f"{RAW}/dd/btc6.parquet").px; b = b[b.index.hour == 0]; b.index = b.index - pd.Timedelta(days=1); b = b[b.index < END].pct_change().dropna(); C["BTC"] = (b["2017-08-17":], "coin", "coin"); G = prepare(C)["coin"]; X = G["X"][..., F0] * yr("coin"); n = len(X); ib = G["names"].index("BTC"); Rw = []
    for t in range(12, n - 3, 3):
        p = X[t - 12:t]; f = X[t:t + 3]; cp = np.isfinite(p).sum(0) >= 9; cf = np.isfinite(f).sum(0) == 3; own = np.where(cp, np.nanmean(p, 0), np.nan); fut = np.where(cf, np.nanmean(f, 0), np.nan); tot = np.nansum(own); k = np.isfinite(own).sum(); oth = (tot - np.nan_to_num(own)) / np.maximum(k - np.isfinite(own), 1)
        for i in range(X.shape[1]):
            if np.isfinite(own[i]) and np.isfinite(fut[i]) and k > 5: Rw.append((t, i, own[i], oth[i], fut[i]))
    D = pd.DataFrame(Rw, columns="t i own oth fut".split()); rng = np.random.default_rng(2)
    def reg(D, cols):
        U = D.t.unique(); f = lambda d: np.linalg.lstsq(np.c_[np.ones(len(d)), d[cols].values], d.fut.values, rcond=None)[0][1:]; g_ = {u: d for u, d in D.groupby("t")}; bs = []
        for _ in range(300): k = rng.integers(0, len(U) - 2, len(U) // 3 + 1); bs.append(f(pd.concat([g_[U[a + j]] for a in k for j in range(3)])))
        return dict(zip(cols, zip(f(D).tolist(), np.std(bs, 0).tolist()))) | dict(quarters=len(U))
    O["real coins: next quarter's reward on the last year's"] = dict(all_coins=reg(D, ["own", "oth"]), bitcoin=reg(D[D.i == ib], ["own", "oth"])); print(O["real coins: next quarter's reward on the last year's"]); print("link of Bitcoin's monthly reward with the average of other coins", float(pd.Series(X[:, ib]).corr(pd.Series(np.nanmean(np.delete(X, ib, 1), 1))))); O["link"] = float(pd.Series(X[:, ib]).corr(pd.Series(np.nanmean(np.delete(X, ib, 1), 1))))
    save("cause" + ("" if s0 == 2 else f"_{s0:g}") + ("" if LINK == .65 else "_loose"), O)
