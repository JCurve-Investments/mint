"""Independent rebuild of MINT, the 200-day rule, the funding income book and the mixes. Nothing dated 2025-07-01 or later enters."""
import numpy as np, pandas as pd
R = "/tmp/e8/raw/"; END = pd.Timestamp("2025-07-01"); D0 = pd.Timestamp("2015-07-21"); DAYS = pd.date_range(D0, END - pd.Timedelta(days=1))
def cut(x): x = x[x.index < END]; assert x.index.max() < END; return x
def tbill():
    t = pd.read_csv(R + "t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; t = cut(pd.to_numeric(t, errors="coerce").ffill()); return (t / 36500).reindex(DAYS, method="ffill")
def btc():  # price at every 6-hour mark; the last mark (1 July 00:00) is forbidden, so the last quarter-day earns nothing
    b = cut(pd.read_parquet(R + "dd/btc6.parquet").px); return b.reindex(pd.date_range(D0, END - pd.Timedelta(hours=6), freq="6h")).ffill()
def gld():  # the fund's own closes: its .4% fee is already inside the price
    g = pd.read_csv(R + "y_GLD.csv", parse_dates=["t"]).set_index("t").close; return cut(g)
def ew(r, half=20):
    lam = .5 ** (1 / half); out = np.full(len(r), np.nan); v = np.nan
    for i, x in enumerate(r):
        if x == x: v = x * x if v != v else lam * v + (1 - lam) * x * x
        out[i] = v
    return np.sqrt(out)

# ---- one Bitcoin book: decided at mark t, held from t on
def btc_book(p, target=.4, look=30, band=.2, cap=.85, dd=.15, cutf=.5, ma=0, brake_from=0, roll=False, late=0, skip=None):
    n = len(p); r = np.r_[np.nan, p[1:] / p[:-1] - 1]
    vol = (pd.Series(r).rolling(20).std().values if roll else ew(r)) * 365 ** .5
    avg = pd.Series(p).rolling(ma).mean().values if ma else None
    h = 0.; idx = pk = 1.; H = np.zeros(n); below0 = False
    for t in range(n):
        if t:
            idx *= 1 + h * r[t]; pk = max(pk, idx)
            if t == brake_from: idx = pk = 1.
        sig = t >= look and p[t] > p[t - look]; want = 0.
        below = bool(ma and p[t] < avg[t])
        if sig and vol[t] == vol[t]:
            want = min(target / vol[t], 1.) * (.5 if below else 1.) * (cutf if idx < (1 - dd) * pk else 1.); want = min(want, cap)
        if skip is not None and skip[t]: want = 0.
        if (want == 0 and h > 0) or abs(want - h) > band or (ma and below != below0 and want != h): h = want
        below0 = below; H[t] = h
    return np.r_[np.zeros(late), H[:n - late]] if late else H
def btc_hold(**k):  # four books on the 6-hour grid
    b = btc(); p = b.values; W = np.zeros((4, len(p))); sk = k.pop("skips", None)
    for h in range(4):
        w = btc_book(p[h::4], skip=None if sk is None else sk[h], **k)
        x = np.full(len(p), np.nan); x[h::4] = w; W[h] = pd.Series(x).ffill().fillna(0).values
    return W
def gold_hold(target=.12, band=.2, cap=.85, rule="held", gross=False):
    g = gld(); g = g * np.exp(.004 / 365 * (g.index - g.index[0]).days.values) if gross else g; cal = g.reindex(pd.date_range(g.index[0], DAYS[-1])).ffill(); sig = (cal.rolling(50).mean() > cal.rolling(200).mean()).reindex(g.index).values
    p = g.values; r = np.r_[np.nan, p[1:] / p[:-1] - 1]; vol = ew(r) * 252 ** .5
    i0 = g.index.searchsorted(D0); wish = 0.; held = 0.; idx = pk = 1.; out = np.zeros(len(p))
    for t in range(i0, len(p)):
        real = held; dec_prev = wish
        idx *= 1 + (real if rule == "held" else dec_prev) * r[t]; pk = max(pk, idx)
        held = wish                                   # yesterday's decision fills at today's close
        w = min(target / vol[t], 1.) * (.5 if idx < .85 * pk else 1.) if sig[t] else 0.; w = min(w, cap)
        if (w == 0 and wish > 0) or abs(w - wish) > band: wish = w
        out[t] = held                                 # in force after today's close
    return pd.Series(out, g.index).reindex(DAYS).ffill().fillna(0)

# ---- the account: half and half, both halves and all sizes put back daily, with the cost of doing so
def mint(W, wg, pair="written", fund=.03, upkeep=.01, mult=1., idle_cut=.0025, parts=False):
    p = btc().values; n = len(DAYS); r6 = np.r_[p[1:] / p[:-1] - 1, 0.]; w = W.mean(0)
    v = np.zeros(len(p))
    for h in range(4): v[h::4] = np.nan_to_num(ew(np.r_[np.nan, p[h::4][1:] / p[h::4][:-1] - 1]), nan=.04)
    cb = (.0008 + .02 * v) * mult
    gain = w * r6; trade = np.abs(np.diff(w, prepend=0.)); trade6 = np.abs(w * r6 * (1 - w))      # drift put back each 6 hours
    pairsz = .75 * (1 - w) if pair == "written" else .75 - w
    inc = (pairsz * fund - upkeep) / 1460
    q = lambda x: x.reshape(n, 4).sum(1)
    bh = pd.DataFrame(dict(b_gain=q(gain), b_cost=-q(trade * cb), b_drift=-q(trade6 * cb), b_pair=q(inc)), DAYS)
    g = gld(); cal = g.reindex(DAYS, method="ffill"); rg = cal.pct_change().fillna(0).values; wg = wg.values; pw = np.r_[0., wg[:-1]]
    sg = pd.Series(ew(g.pct_change().values), g.index).reindex(DAYS, method="ffill").values; cg = (.0032 + .02 * sg) * mult
    tb = tbill().values
    gh = pd.DataFrame(dict(g_gain=pw * rg, g_cost=-np.abs(np.diff(wg, prepend=0.)) * cg, g_drift=-np.abs(pw * rg * (1 - pw)) * cg, g_bill=(1 - pw) * np.maximum(tb - idle_cut / 365, 0)), DAYS)
    split = -.5 * np.abs(bh.sum(axis=1) - gh.sum(axis=1)).values * .5 * (cb[::4] * w[::4] + cg * pw)      # moving the gap between the halves back
    X = .5 * pd.concat([bh, gh], axis=1); X["split"] = split
    return X if parts else X.sum(axis=1)

# ---- income book
def income_data():
    f = pd.read_parquet(R + "income/funding.parquet"); f["ts"] = pd.to_datetime(f.t, unit="s"); f = f[f.ts < END]; assert f.ts.max() < END
    d = f.ts.dt.normalize(); F = f.groupby([d.rename("d"), "s"]).f.sum().unstack()
    mid = f[f.t % 86400 < 60]; F00 = mid.groupby([mid.ts.dt.normalize().rename("d"), "s"]).f.sum().unstack()
    o = pd.read_parquet(R + "income/perp.parquet"); o = o[o.date < END]; c = pd.read_parquet(R + "income/coins.parquet"); c = c[c.date < END]; assert max(o.date.max(), c.date.max()) < END
    P, V, PH = (o.pivot(index="date", columns="s", values=k) for k in ("c", "qv", "h")); S = c.pivot(index="date", columns="s", values="c")
    ix = pd.date_range("2019-09-01", END - pd.Timedelta(days=1)); co = P.columns.intersection(S.columns).intersection(F.columns)
    return {k: x.reindex(index=ix, columns=co) for k, x in dict(F=F, F00=F00, P=P, V=V, S=S, PH=PH).items()}
def income(X, enter=.10, top=30, out=45, cost=.0015, use=.75, cap=.10, drift=.25, late=0, midnight=False, fund=1., detail=False, borrow_ok=True, only=None, norm=False, margin=False):
    F, P, V, S = (X[k] for k in ("F", "P", "V", "S")); ix = F.index; tb = tbill().reindex(ix).values
    ok = P.notna() & S.notna() & ((P / S - 1).abs() < .05); med = V.rolling(30, min_periods=30).median().where(ok); rank = med.rank(axis=1, ascending=False).values
    if only: rank = np.where(np.isin(P.columns, only), 1., np.nan) * np.where(med.notna(), 1, np.nan)
    y7 = (F.rolling(7, min_periods=7).sum() * 365 / 7).values
    both = (P.notna() & S.notna()); p = P.where(both).ffill().values; s = S.where(both).ffill().values; bo = both.values   # repaired: common prices only
    f = np.nan_to_num(F.values) * fund; f00 = np.nan_to_num(X["F00"].values) * fund
    lastboth = np.array([np.flatnonzero(bo[:, j])[-1] if bo[:, j].any() else -1 for j in range(bo.shape[1])])
    ph = X["PH"].values; hits = []; N, M = f.shape; a = np.zeros(M); on = np.zeros(M, bool); r = np.zeros(N); T = []; r_s = np.zeros((N, 5)); G = np.zeros(N)
    for t in range(1, N):
        k = t - 1 - late                              # what is known when the day starts
        if k >= 0:
            with np.errstate(invalid="ignore"):
                go = (rank[k] <= top) & (y7[k] > enter); stay = (rank[k] <= out) & (y7[k] >= tb[k] * 365)
            if not only and not bo[k].any(): stay = on
            hole = ~bo[k] & (lastboth > k)            # a missing print in the middle of a life: hold on
            new = (on & (stay | hole)) | (~on & go); m = new.sum(); tgt = np.where(new, min(use / m, cap) if m else 0., 0.)
            chg = (new != on) | (new & (np.abs(a - tgt) > drift * tgt)); b = np.where(chg, tgt, a)
            if norm and b.sum() > use: b = b * use / b.sum()      # never more than the book's own money
            c_ = cost * np.abs(b - a).sum(); b_prev = a; a = b; on = new
        else: c_ = 0.; b_prev = a
        rs = s[t] / s[t - 1] - 1; rp = p[t] / p[t - 1] - 1; rs = np.nan_to_num(rs); rp = np.nan_to_num(rp)
        basis = (a * (rs - rp)).sum()
        fu = (a * f[t]).sum() if not midnight else (a * (f[t] - f00[t])).sum() + (b_prev * f00[t]).sum()
        if margin:                                    # each coin's margin (a third of its short) stands alone, refilled at the close; gone = short closed there, coin kept, pair reopened
            hit = (a > 0) & (np.nan_to_num(ph[t] / p[t - 1] - 1) >= .32); r_s_m = (a * hit * (rp - .32 - f[t] - 2 * cost)).sum(); basis += r_s_m; hits.append(int(hit.sum()))
        idle = max(1 - a.sum() / use, 0) if borrow_ok else 1 - a.sum() / use
        r[t] = basis + fu - c_ + idle * tb[t]; G[t] = a.sum() / use; r_s[t] = basis, fu, -c_, idle * tb[t], on.sum()
        a = a * (1 + rs) / (1 + r[t])
    r = pd.Series(r, ix)
    return (r, pd.DataFrame(r_s, ix, ["basis", "funding", "cost", "bills", "n"]).assign(gross=G)) if detail else r

# ---- numbers
def cagr(r): return (np.prod(1 + np.asarray(r)) ** (365 / len(r)) - 1) * 100
def fall(r): e = np.r_[1., np.cumprod(1 + np.asarray(r))]; return (1 - e / np.maximum.accumulate(e)).max() * 100
def line(r): a = r["2020":]; b = r["2022":]; return dict(ret=cagr(a), fall=fall(a), ret22=cagr(b), fall22=fall(b), years={int(y): float((np.prod(1 + x) - 1) * 100) for y, x in a.groupby(a.index.year)})
def mix(a, b, w=.6, monthly=False, fee=0.):
    if not monthly:
        d = w * (1 - w) * np.abs(a - b); return w * a + (1 - w) * b - 2 * fee * d
    o = []; x, y = w, 1 - w; m = None
    for t, ra, rb in zip(a.index, a.values, b.values):
        c = 0.
        if m is not None and t.month != m: v = x + y; c = 2 * fee * abs(x - w * v); v -= c; x, y = w * v, (1 - w) * v
        m = t.month; v0 = x + y + c; x *= 1 + ra; y *= 1 + rb; o.append((x + y) / v0 - 1)
    return pd.Series(o, a.index)
def gain(a, b, tb, start, B=2000, L=91, seed=7):  # a scaled to b's swing above bills; yearly points, 91-day circular blocks
    a, b, t = (x[start:].values for x in (a, b, tb)); ea, eb = a - t, b - t; n = len(ea); f = lambda i: (ea[i].mean() * eb[i].std() / ea[i].std() - eb[i].mean()) * 36500
    g = np.random.default_rng(seed); z = [f(((g.integers(0, n, n // L + 1)[:, None] + np.arange(L)) % n).ravel()[:n]) for _ in range(B)]; return dict(gain=float(f(np.arange(n))), se=float(np.std(z)))
