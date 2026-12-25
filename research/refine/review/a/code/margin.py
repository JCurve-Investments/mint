"""Step 3 c, d: the money at the exchange, hour by hour, at hourly highs and lows. Window from 1 January 2020 (Binance BTCUSDT) and from October 2015 (Coinbase first).
Coins C, short S, exchange dollars U (own custody: margin only). Losses of the short are paid out of U at once. Top-ups come from the broker `delay` hours after U is found out of its zone at a 6-hour mark."""
import sys; sys.path.insert(0, "/home/user/mint/research/refine/review/a/code")
from ledger import *
M = dd.real(); c = dd.mint(M); r, st, _ = refined(M, c); 
a = pd.read_csv("/tmp/ext/coinbase_btcusd_1h.csv", index_col=0, parse_dates=True); z = pd.read_csv("/tmp/ext/binance_btcusdt_1h.csv", index_col=0, parse_dates=True); h = pd.concat([a[a.index < z.index[0]], z]).astype(float); h.index = h.index.floor("h"); h = h[~h.index.duplicated(keep="last")]; h = h[h.index < CUT]
ix = pd.date_range(M.t6[0], CUT - pd.Timedelta("1h"), freq="h"); h = h.reindex(ix); h["close"] = h.close.ffill(); pv = h.close.shift(1).fillna(h.close); bad = h.low < .6 * np.minimum(pv, h.close); h.loc[bad, "low"] = np.minimum(pv, h.close)[bad]; hi = h.high.fillna(h.close).values; lo = h.low.fillna(h.close).values; cl = h.close.values
@njit
def path(p6, hi, lo, C, S, E, f6, own, target, zone, delay, hair, start, mm):
    """returns per mark: worst ratio (exchange equity / contract value), lowest U; plus count of transfers, forced closings. All in shares of the account at the mark."""
    n = len(C); out = np.full((n, 3), np.nan); U = target * E[start]; due = -1; tr = 0; close = 0; bor = 0.; mv = 0.
    for t in range(start, n):
        e = E[t]
        if t > start:
            r = p6[t] / p6[t - 1] - 1; U += -S[t - 1] * r + S[t - 1] * f6[t - 1]
            if not own: U -= C[t] - C[t - 1] * (1 + r)            # buying coins takes exchange dollars, selling gives them
        if due < 0 and abs(U - target * e) > zone * e: due = t + delay
        if due >= 0 and t >= due: tr += 1; mv += abs(target * e - U) / e; U = target * e; due = -1
        w = 9.; 
        for k in range(6 * t, 6 * t + 6):
            for px in (hi[k], lo[k]):
                q = px / p6[t]; eq = U - S[t] * (q - 1) + (0. if own else C[t] * q * (1 - hair)); not_ = abs(S[t]) * q
                if not_ > .005 * e: w = min(w, eq / not_)
        if w < mm: close += 1; U = max(U, 0.) if own else U
        if w < mm: due = -1; U = target * e                      # closed and refilled; counted once
        out[t, 0] = w; out[t, 1] = U / e; bor += max(-U, 0.) / e; out[t, 2] = max(-U, 0.) / e
    return out, tr, close, bor / (n - start), mv
O = {}; C, S, E = st[:, 0], st[:, 1], st[:, 4]; f6 = np.repeat(M.fund, 4) / 1460; t6 = M.t6[:-1]
for y in ("2020-01-01", "2015-10-01"):
    s0 = int(np.searchsorted(t6.values, np.datetime64(y))); yrs = (len(C) - s0) / 1460
    for own, nm, tg in ((False, "collateral", .025), (True, "own custody", .125)):
        for hr in ((0., .05, .1, .3, .5) if not own else (0.,)):
            for dl, dn in ((0, "same mark"), (4, "1 day late"), (8, "2 days late"), (12, "3 days late"), (28, "7 days late")):
                if not own and hr not in (0., .5) and dl: continue
                o, tr, cl_, bor, mv = path(M.p6, hi, lo, C, S, E, f6, own, tg, .02 if own else .025, dl, hr, s0, .01); v = pd.Series(o[:, 0], t6).iloc[s0:]; u = pd.Series(o[:, 1], t6).iloc[s0:]
                O[f"{y[:4]} | {nm} | haircut {hr:.0%} | {dn}"] = dict(worst_equity_over_contract=float(v.min()), when=str(v.idxmin()), forced_closings=cl_, transfers_a_year=tr / yrs, moved_a_year=mv / yrs, lowest_dollars=float(u.min()), when_lowest=str(u.idxmin()), borrowed_average=float(bor), share_of_time_borrowing=float((u < 0).mean()), cost_of_borrowing_at_10pct=100 * .10 * bor)
        o, tr, cl_, bor, mv = path(M.p6, hi, lo, C, S, E, f6, own, tg, 99., 0, 0., s0, -9.); u = pd.Series(o[:, 1], t6).iloc[s0:]; O[f"{y[:4]} | {nm} | never topped up"] = dict(lowest_dollars=float(u.min()), when=str(u.idxmin()), first_below_0=str(u.index[(u < 0).values][0]) if (u < 0).any() else None, share_of_time_borrowing=float((u < 0).mean()), borrowed_average=bor, cost_of_borrowing_at_10pct=10 * bor)
    # number of coin and contract trades a year, own custody means moving coins for each
    k = slice(s0, None); rr = np.r_[0., np.diff(M.p6)][:-1] / np.r_[1., M.p6[:-2]]; dC = np.abs(C[1:] - C[:-1] * (M.p6[1:-1] / M.p6[:-2])) / E[1:]; O[f"{y[:4]} | coin trades a year, share moved"] = [float((dC[s0:] > 1e-9).sum() / yrs), float(dC[s0:].sum() / yrs)]
# fast rises inside any window: how far the hourly high went above a price up to H hours earlier
for H in (6, 24, 48, 72, 168):
    m = pd.Series(cl, ix).rolling(H).min().shift(1).values; x = pd.Series(hi / m - 1, ix)["2020":]; O[f"largest rise to an hourly high within {H} h, since 2020"] = [100 * float(x.max()), str(x.idxmax())]
gt = [float((np.diff(np.asarray(c["wg"], float)["2020" < M.days.astype(str)]) != 0).sum() / 5.5), float((np.diff(np.asarray(c["wb"], float)) != 0)[7000:].sum() / ((len(C) - 7000) / 1460))]; O["gold and bitcoin trend trades a year"] = gt
save("margin", O)
for k, v in O.items(): print(k, rnd(v))
