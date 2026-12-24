"""Tests 7 DIR-H1, 8 DIR2-T1, 21 C5-VOL: the trend score judged by money instead of daily hit rate; strength sizing against on/off."""
from lib import *
def score(p, ks):
    lp = np.log(p); s = lp.diff().rolling(60, min_periods=60).std(); return sum((lp.diff(k) / (s * k ** .5)).clip(-3, 3) for k in ks) / len(ks)
def calls(S):
    """DIR-1: sit out the weaker 40% of days (absolute score against its own past, expanding, 250 days at least)."""
    a = S.abs(); return np.sign(S).where(a >= a.expanding(250).quantile(.4).shift(1), 0.).where(S.notna())
def weekly(w, day=0): return w[w.index.dayofweek == day].reindex(w.index).ffill(limit=6)
def book(sig, r, cost, fund=None, ppy=365, cap=1.5, hold=weekly):
    v = ewv(r); u = (.10 / ppy ** .5 / v).clip(upper=cap); w = hold((sig * u).where(r.notna())); live = w.notna() & r.notna(); return {k: pool(money(w, r, cost, fund, k), live, ppy=ppy) for k in (0, 1, 2)}, live
if __name__ == "__main__":
    W = coins(); O = {}; r, f = W["r"], W["f"]; S = score(W["c"], (28, 91, 182)); C = calls(S); short_ok = f.notna()
    C1 = C.where((C >= 0) | short_ok, 0.)                              # short only where a perpetual exists
    fd = f.fillna(0) * (1.)                                            # longs pay, shorts receive; without a perpetual nothing
    P, live = book(C1, r, .0015, fd); O["DIR-H1"] = dict(coins=int(live.any().sum()), net=sr(P[1]), gross=sr(P[0]), doubled=sr(P[2]), mint=mint(P[0], P[1], P[2])); series("DIR-H1", P[1])
    for nm, z in dict(long_only=C.clip(lower=0), every_day_always_in=np.sign(S).where((S >= 0) | short_ok, 0.)).items(): Q, _ = book(z, r, .0015, fd); O["DIR-H1"][nm] = sr(Q[1])
    H = (S.notna() * 1.).where(S.notna()); Q, _ = book(H, r, .0015, fd); O["DIR-H1"]["always_long"] = sr(Q[1]); O["DIR-H1"]["over_always_long"] = eqgain(Q[1], P[1])
    for h, z in (("setA", [c for c in r if half(c) == "A"]), ("setB", [c for c in r if half(c) == "B"])): Q, _ = book(C1[z], r[z], .0015, fd[z]); O["DIR-H1"][h] = sr(Q[1])
    O["DIR-H1"]["by_year"] = {int(y): round(100 * float(x.sum()), 1) for y, x in P[1].groupby(P[1].index.year)}
    B = b.rets().btc["2015-01-01":]; Bp = (1 + B).cumprod(); Sb = score(Bp, (28, 91, 182)); w = weekly(calls(Sb) * (.10 / 365 ** .5 / ewv(B)).clip(upper=1.5)); O["DIR-H1"]["bitcoin_itself_used_history"] = sr(money(w, B, .001)[400:])
    # old years: currencies 1971-2003, indexes to 2003
    inv = {"DEXJPUS", "DEXSZUS", "DEXCAUS", "DEXSDUS", "DEXNOUS", "DEXDNUS", "DEXSFUS", "DEXINUS", "DEXTHUS", "DEXSIUS", "DEXKOUS", "DEXTAUS", "DEXMXUS", "DEXBZUS"}; X = {}
    for s in sorted(inv | {"DEXUSUK", "DEXUSAL", "DEXUSNZ"}): x = fred(s); x = x["1973-04-01":]; X[s] = 1 / x if s in inv else x
    I = {s: yh(s).c for s in "^GSPC ^IXIC ^N225 ^FTSE ^GDAXI ^HSI ^FCHI ^GSPTSE ^AORD ^STI ^KS11 ^TWII ^BSESN ^MXX ^AEX ^SSMI ^KLSE ^JKSE ^DJI ^BFX ^ATX".split()}; I["^GSPC"] = I["^GSPC"]["1950-01-01":]
    def group(G, a, z, ks=(20, 63, 126)):
        p = pd.DataFrame(G); p = p[p.index.dayofweek < 5]; p = p.ffill(limit=5); q = p.pct_change(fill_method=None).clip(-.4, .4); S = score(p, ks); return calls(S)[a:z], S[a:z], q[a:z]
    O["DIR2-T1"] = {}; parts = {}
    for nm, G, a, z in (("currencies 1974-2003", X, "1974-01-01", "2003-12-31"), ("indexes to 2003", I, "1951-01-01", "2003-12-31"), ("currencies 2004 on", X, "2004-01-01", "2025-06-30"), ("indexes 2004 on", I, "2004-01-01", "2025-06-30")):
        c, S, q = group(G, a, z); P, live = book(c, q, .0004, ppy=252, cap=3); P1, _ = book(c.shift(1), q, .0004, ppy=252, cap=3); parts[nm] = P; H, _ = book((S.notna() * 1.).where(S.notna()), q, .0004, ppy=252, cap=3); O["DIR2-T1"][nm] = dict(markets=int(live.any().sum()), net=sr(P[1], 252), gross=sr(P[0], 252)["sr"], doubled=sr(P[2], 252)["sr"], one_day_later=sr(P1[1], 252)["sr"], always_long=sr(H[1], 252)["sr"], over_always_long=eqgain(H[1], P[1], ppy=252))
    mix = lambda k: pd.concat([parts["currencies 1974-2003"][k], parts["indexes to 2003"][k]], axis=1)["1974-01-01":].fillna(0).mean(axis=1)
    O["DIR2-T1"]["PRIMARY new years"] = dict(net=sr(mix(1), 252), doubled=sr(mix(2), 252)["sr"], gross=sr(mix(0), 252)["sr"])
    # the 22 original markets, in money
    import gzip, glob; V = {}
    for g in glob.glob("/tmp/work/f25/dir/*.csv.gz"): x = pd.read_csv(g); t = pd.to_datetime(x.t, utc=True).dt.tz_localize(None).dt.normalize(); s = pd.Series(x.close.values, t); V[os.path.basename(g)[:-7]] = s[~s.index.duplicated()][:END - D]
    if V: c, S, q = group(V, "2004-01-01", "2025-06-30"); P, live = book(c, q, .0004, ppy=252, cap=3); O["DIR2-T1"]["original 22, 2004 on"] = dict(markets=len(V), net=sr(P[1], 252), gross=sr(P[0], 252)["sr"], doubled=sr(P[2], 252)["sr"])
    al = lambda k: parts["currencies 2004 on"][k].add(parts["indexes 2004 on"][k], fill_value=0) / 2; cal = lambda s: s.reindex(pd.date_range("2014-06-01", END - D)).fillna(0); O["DIR2-T1"]["mint"] = mint(cal(al(0)), cal(al(1)), cal(al(2))); series("DIR2-T1", cal(al(1)))
    # C5-VOL: size by strength per unit of risk against on/off, long or flat, equal risk
    O["C5-VOL"] = {}; m30 = np.log(W["c"]).diff(30); on = (m30 > 0).where(m30.notna()) * 1.; st_ = (m30 / (ewv(r) * 30 ** .5)).clip(0, 2.5); B_ = [c for c in r if half(c) == "B"]
    def pair(on, s, r, cost, ppy=365, cap=1.5, fund=None): P, _ = book(on, r, cost, fund, ppy, cap); Q, _ = book(s, r, cost, fund, ppy, cap); return dict(eqgain(P[1], Q[1], ppy=ppy), doubled=eqgain(P[2], Q[2], ppy=ppy)["gain"], onoff_sr=sr(P[1], ppy)["sr"], strength_sr=sr(Q[1], ppy)["sr"])
    O["C5-VOL"]["PRIMARY set B coins"] = pair(on[B_], st_[B_], r[B_], .0015); A_ = [c for c in r if half(c) == "A"]; O["C5-VOL"]["set A coins"] = pair(on[A_], st_[A_], r[A_], .0015)
    for nm, G, a, z in (("currencies 1974-2003 (up only)", X, "1974-01-01", "2003-12-31"), ("indexes to 2003", I, "1951-01-01", "2003-12-31"), ("indexes 2004 on", I, "2004-01-01", "2025-06-30")):
        p = pd.DataFrame(G); p = p[p.index.dayofweek < 5].ffill(limit=5); q = p.pct_change(fill_method=None).clip(-.4, .4); g = p.rolling(50).mean() / p.rolling(200).mean() - 1; z_ = (g / (ewv(q) * 8.)).clip(0, 2.5)[a:z]; O["C5-VOL"][nm] = pair(((g > 0).where(g.notna()) * 1.)[a:z], z_, q[a:z], .0004, 252, 3)
    rng = np.random.default_rng(25001); G_ = []                        # practice worlds: days redrawn one by one, so no trend at all
    for i in range(12): j = rng.integers(400, len(r), len(r)); q = pd.DataFrame(r[B_].fillna(0).values[j], r.index, B_); lp = np.log1p(q).cumsum(); m = lp.diff(30); G_.append(pair((m > 0).where(m.notna()) * 1., (m / (ewv(q) * 30 ** .5)).clip(0, 2.5), q, .0015)["gain"])
    O["C5-VOL"]["shuffled worlds, should be 0"] = [round(float(np.mean(G_)), 3), round(float(np.std(G_) / 12 ** .5), 3)]
    save("trend", O)
