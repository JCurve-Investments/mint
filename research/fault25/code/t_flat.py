"""Test 10 S2-FLAT: twelve trend signals in flat and trending years, chosen on set A, examined on set B and old years, all at equal risk."""
from t_trend import *
from numba import njit
@njit(cache=True)
def latch(up, dn):
    """1 from the day `up` is true until `dn` is true."""
    o = np.zeros(up.shape); s = np.zeros(up.shape[1])
    for t in range(up.shape[0]):
        for j in range(up.shape[1]):
            if up[t, j]: s[j] = 1.
            elif dn[t, j]: s[j] = 0.
            o[t, j] = s[j]
    return o
def signals(p, r, k, slow, L200=200):
    """k: MINT's look-back, slow: the two slower ones. p prices, r returns."""
    lp = np.log(p); L = lambda u, d: pd.DataFrame(latch(u.values, d.values), p.index, p.columns); m = lp.diff(k); v = ewv(r); ok = lp.diff(L200).notna(); a0 = (m > 0) * 1.; eff = m / r.abs().rolling(k).sum(); rw = k ** -.5; S = dict(A0=a0)
    S["A1 three speeds"] = sum((lp.diff(q) > 0) * 1. for q in (k, *slow)) / 3; S["A2 beyond half its noise"] = L(m > .5 * v * k ** .5, m < 0); S["A3 straight path"] = L((eff > rw) & (m > 0), m < 0); S["A4 50-day high, 25-day low"] = L(p >= p.rolling(50).max(), p <= p.rolling(25).min()); S["A5 three equal days"] = L((a0.rolling(3).sum() == 3), a0.rolling(3).sum() == 0); a5 = S["A5 three equal days"]
    S["A6 half when crooked"] = a5 * np.where(eff.abs() < rw, .5, 1.); prac = (a5.shift(1) * r).rolling(120).sum(); S["A8 stop after own losses"] = a5 * (prac >= 0); vr = lp.diff(10).rolling(120).var() / (10 * r.rolling(120).var()); z = vr < .8; S["A9 stand aside in zigzag"] = a5 * ~z; S["A10 buy dips in zigzag"] = a5.where(~z, a5 * (p < p.rolling(20).mean())); S["A11 200-day average"] = (p > p.rolling(L200).mean()) * 1.; S["A12 both 30-day and 200-day"] = a0 * S["A11 200-day average"]; return {n: x.where(ok) for n, x in S.items()}
def perm(s, r, cost, ppy, cap):
    """Every market at 10% swing by its own past; net daily return per market."""
    u = (.10 / ppy ** .5 / ewv(r)).clip(upper=cap); w = s * u; return money(w, r, cost).where(s.shift(2).notna() & r.notna())
def judge_(x, y, r, ppy):
    """y against x at equal risk, market-years split by the market's own year: flat when |year's move| is under half its yearly swing."""
    yr = r.index.year; g = np.log1p(r.fillna(0)).groupby(yr).sum(); s = r.groupby(yr).std() * ppy ** .5; n = r.notna().groupby(yr).sum(); flat = (g.abs() < .5 * s) & (n > .8 * ppy); trend = (g.abs() >= .5 * s) & (n > .8 * ppy); k = x.stack().std() / y.stack().std(); d = y * k - x; F_ = flat.reindex(yr).set_axis(r.index); T_ = trend.reindex(yr).set_axis(r.index); o = {}
    for nm, m in (("flat years", F_), ("other years", T_), ("all", F_ | T_)):
        q = d.where(m); num, c = q.sum(axis=1).values, q.notna().sum(axis=1).values * 1.; B_ = b._sums([num, c], 91 if ppy > 300 else 63, 2000, 7); v = num.sum() / c.sum(); e = (B_[0] / np.maximum(B_[1], 1e-9)).std(); o[nm] = [round(100 * ppy * float(v), 2), round(100 * ppy * float(e), 2)]; o[nm + ", today"] = round(100 * ppy * float(np.nanmean(x.where(m).values)), 2)
    o["market-years"] = [int(flat.sum().sum()), int(trend.sum().sum())]; return o
if __name__ == "__main__":
    W = coins(); r, p = W["r"], W["c"]; O = {}; A = [c for c in r if half(c) == "A"]; B = [c for c in r if half(c) == "B"]; X = {}
    for h, z in (("A", A), ("B", B)): S = signals(p[z], r[z], 30, (91, 182)); X[h] = {n: perm(s, r[z], .0015, 365, 1.5) for n, s in S.items()}; X[h + "2"] = {n: perm(s, r[z], .0030, 365, 1.5) for n, s in S.items()}
    T = {n: judge_(X["A"]["A0"], X["A"][n], r[A], 365) for n in X["A"] if n != "A0"}; O["set A"] = T; good = [n for n in T if T[n]["other years"][0] >= -.5]; pick = max(good or T, key=lambda n: T[n]["flat years"][0]); O["chosen on set A"] = [pick, "qualified" if good else "none kept the other years; best flat year taken"]
    O["set B, all (exploratory except the chosen)"] = {n: judge_(X["B"]["A0"], X["B"][n], r[B], 365) for n in X["B"] if n != "A0"}; e = O["set B, all (exploratory except the chosen)"][pick]; g, s = e["flat years"]; O["PRIMARY set B, flat years"] = dict(gain=g, se=s, p=round(float(st.norm.sf(g / s)), 4), other_years=e["other years"], all=e["all"], doubled=judge_(X["B2"]["A0"], X["B2"][pick], r[B], 365)["all"]); mix = (X["B"]["A0"] + X["B"][pick]) / 2; O["half today, half chosen, set B"] = judge_(X["B"]["A0"], mix, r[B], 365)
    I = {s: yh(s).c for s in "^GSPC ^IXIC ^N225 ^FTSE ^GDAXI ^HSI ^FCHI ^GSPTSE ^AORD ^STI ^KS11 ^TWII ^BSESN ^MXX ^AEX ^SSMI ^KLSE ^JKSE ^DJI ^BFX ^ATX".split()}; q = pd.DataFrame(I)["1951":]; q = q[q.index.dayofweek < 5].ffill(limit=5); rr = q.pct_change(fill_method=None).clip(-.4, .4)
    for nm, a, z in (("old indexes to 2003", "1951", "2003"), ("indexes 2004 on", "2004", "2025")): S = signals(q, rr, 100, (150, 250)); Y = {n: perm(s[a:z], rr[a:z], .0005, 252, 3) for n, s in S.items() if n in ("A0", pick, "A11 200-day average")}; O[nm] = {n: judge_(Y["A0"], Y[n], rr[a:z], 252) for n in Y if n != "A0"}
    save("flat", O)
