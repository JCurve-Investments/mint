"""C1, C2: does a trade-by-trade tax without loss relief favour slower trend rules? Other coins than Bitcoin."""
import numpy as np, pandas as pd, json, sys
STABLE = set("USDC TUSD BUSD PAX USDP FDUSD DAI UST USTC USDS USDSB SUSD EUR GBP AUD TRY AEUR EURI XUSD BFUSD USD1 PAXG WBTC WBETH BTC BNSOL USDE".split())
def load():
    c = pd.read_parquet("/tmp/e8/raw/income/coins.parquet"); c["date"] = pd.to_datetime(c.date); c = c[c.date < "2025-07-01"]; b = c.s.str.replace("USDT$", "", regex=True); c = c[~b.isin(STABLE) & ~b.str.contains(r"(?:UP|DOWN|BULL|BEAR)$")]
    keep = [s for s, g in c.groupby("s") if len(g) >= 730 and g.sort_values("date").qv.iloc[:365].median() > 2e6]; P = c[c.s.isin(keep)].pivot(index="date", columns="s", values="c"); P = P.reindex(pd.date_range(P.index[0], P.index[-1])); L = P.apply(pd.Series.last_valid_index); P = P.ffill();
    for s in P: P.loc[P.index > L[s], s] = np.nan
    return P
def account(R, look, cost=.0015, rate=.312, relief=False, band=.2, cap=.85):
    """R: daily returns [day, coin], nan when not trading. Holding chosen at the close, earns the next day. Returns before-tax and after-tax daily returns."""
    n, m = R.shape; ok = np.isfinite(R); r = np.where(ok, R, 0.); lp = np.cumsum(np.log1p(r), 0); age = np.cumsum(ok, 0); on = np.zeros((n, m), bool); on[look:] = (lp[look:] > lp[:-look]) & (age[look:] > look); lam = .5 ** (1 / 20); v = np.zeros(m); h = np.zeros(m); gain = np.zeros(m); pre = np.zeros((n, m)); tax = np.zeros((n, m)); yl = np.zeros(m); N = 0
    # gain: unrealised profit of the pooled position as a share of today's account
    for t in range(1, n):
        x = h * r[t]; g = 1 + x; pre[t] = x; gain = (gain + x) / g; h = h * (1 + r[t]) / g; v = np.where(age[t] <= 2, r[t] ** 2 + 1e-6, lam * v + (1 - lam) * r[t] ** 2); w = np.where(on[t] & ok[t], np.minimum(.4 / np.sqrt(v * 365 + 1e-9), cap), 0.)
        last = ok[t] & (~ok[t + 1] if t + 1 < n else True); w = np.where(last | ~ok[t], 0., w); new = np.where((np.abs(w - h) > band) | ((w == 0) & (h > 0)), w, h); d = new - h; pre[t] -= np.abs(d) * cost; N += (d != 0)
        sold = np.where(d < 0, -d / np.maximum(h, 1e-12), 0.); real = sold * gain; gain = gain - real
        if relief:                                                    # same rate, net within the calendar-like year of 365 days, loss carried
            yl += real - np.abs(d) * cost
            if t % 365 == 0 or t == n - 1: tax[t] = rate * np.maximum(yl, 0); yl = np.minimum(yl, 0)
        else: tax[t] = rate * np.maximum(real, 0)
        h = new
    return pre, pre - tax, N
def compare(R, a, b, warm=365, **kw):
    """b minus a, b scaled to a's before-tax risk per coin; mean over coins of the daily difference, scored after a coin's first year."""
    pa, ta, na = account(R, a, **kw); pb, tb, nb = account(R, b, **kw); ok = np.isfinite(R) & (np.cumsum(np.isfinite(R), 0) > warm); s = lambda x: np.sqrt(np.nanvar(np.where(ok, x, np.nan), 0)); k = s(pa) / np.maximum(s(pb), 1e-9); use = ok.sum(0) > 180; ok = ok & use; c = ok.sum(1); g = c >= 5
    f = lambda y, x: (np.where(ok, y * k - x, 0).sum(1) / np.maximum(c, 1))[g]; return f(pb, pa), f(tb, ta), dict(coins=int(use.sum()), trades_fast=float(na[use].mean()), trades_slow=float(nb[use].mean()), level_fast_after=36500 * float((np.where(ok, ta, 0).sum(1) / np.maximum(c, 1))[g].mean()), level_fast_before=36500 * float((np.where(ok, pa, 0).sum(1) / np.maximum(c, 1))[g].mean()), days=int(g.sum()), coin_diff=36500 * np.nanmean(np.where(ok, tb * k - ta, np.nan), 0)[use])
def boot(x, L=91, B=4000, seed=1, shift=0.):
    n = len(x); C = np.r_[0, np.cumsum(x)]; i = np.random.default_rng(seed).integers(0, n - L + 1, (B, n // L)); s = 36500 * (C[i + L] - C[i]).sum(1) / (n // L * L); m = 36500 * x.mean() + shift; s -= s.mean(); return dict(est=m, se=float(s.std()), lo=m - float(np.quantile(s, .95)), hi=m - float(np.quantile(s, .05)), p=float((s >= m).mean()))
if __name__ == "__main__":
    P = load(); R = (P / P.shift(1) - 1).clip(-.95, 5).values; O = dict(coins_loaded=P.shape[1], ended_before_june_2025=int((P.iloc[-1].isna()).sum()), first=str(P.index[0])[:10], last=str(P.index[-1])[:10])
    # control: a hand-worked account
    z = np.full((120, 1), 0.); z[40:60] = .02; z[60:80] = -.02; pre, aft, N = account(z, 30, cost=0.); O["hand check"] = dict(trades=int(N[0]))
    p0, t0, i0 = compare(R, 30, 90); cd = i0.pop("coin_diff"); O["C1"] = boot(t0) | i0 | dict(coins_better=float((cd > 0).mean())); O["C2"] = boot(t0 - p0); O["before tax, 90 minus 30"] = boot(p0)
    print({k: O[k] for k in O})
    for b in (60, 120, 150): p, t, i = compare(R, 30, b); O[f"{b} minus 30"] = dict(after=boot(t), before=boot(p), shift=boot(t - p))
    p, t, i = compare(R, 30, 90, cost=.003); O["doubled costs"] = dict(after=boot(t), before=boot(p), shift=boot(t - p)); p, t, i = compare(R, 30, 90, relief=True); O["same rate with yearly netting"] = dict(after=boot(t), before=boot(p), shift=boot(t - p), level_fast_after=i["level_fast_after"]); O["C2, part due only to refusing loss relief (strict minus netting)"] = boot(t0 - t)
    for nm, a in (("first half", slice(0, len(t0) // 2)), ("second half", slice(len(t0) // 2, None))): O["C1 " + nm] = boot(t0[a])
    # controls: days shuffled jointly within the sample
    g = np.random.default_rng(3); A, Z, Q = [], [], []; W = 60 if len(sys.argv) < 2 else int(sys.argv[1])
    for j in range(W):
        X = R.copy()
        i = g.permutation(np.arange(1, len(R))); ok = np.isfinite(R); Y = np.where(ok, np.nan, np.nan)
        for q in range(R.shape[1]): v = R[i, q]; v = v[np.isfinite(v)]; Y[np.flatnonzero(ok[:, q]), q] = v                    # each coin keeps its own dates; nearly joint order
        p, t, _ = compare(Y, 30, 90); A.append(t); Z.append((36500 * p.mean(), 36500 * t.mean()))
    Z = np.array(Z); m = Z[:, 1].mean(); Q = np.array([boot(t, B=1000, shift=-m)["p"] for t in A]); O["no-trend worlds"] = dict(worlds=W, before=Z[:, 0].mean(), after=m, after_spread=Z[:, 1].std(), shift=(Z[:, 1] - Z[:, 0]).mean(), found_at_true_0=float((Q < .05).mean()), **{f"found_at_{d}": float(np.mean([boot(t, B=1000, shift=-m + d)["p"] < .05 for t in A])) for d in (2, 5, 10)})
    json.dump(O, open("/tmp/work/taxcost/coins.json", "w"), default=float)
    for k, v in O.items(): print(k, v)
