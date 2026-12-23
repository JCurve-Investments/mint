"""THREE-1 part 1. usage: speed.py s1|s2|s3"""
from base3 import *
def fast():
    """Hourly simulator with version 1's sizing: (signal, size) targets known at hour t trade at the price of hour t+late."""
    c = kl("spot").c.ffill(); d = pd.Series(px6()); full = pd.concat([d[:c.index[0] - pd.Timedelta(hours=1)], c]); full = full[~full.index.duplicated()].resample("h").ffill()
    r2 = {h: (full[full.index.hour == h].pct_change() ** 2) for h in range(24)}; vol = pd.concat([x.ewm(alpha=1 - F.LAM, min_periods=30).mean() ** .5 for x in r2.values()]).sort_index(); return full, vol
def sim(full, vol, sig, late=0, start="2018-01-01"):
    """sig: Series of 0/1 on its own decision times. Same band (0.2), cap, brake and costs as version 1."""
    s = sig[pd.Timestamp(start) - 40 * D:]; px = full.reindex(s.index).values; v = vol.reindex(s.index).values; w = np.clip(.4 / (v * ann), 0, 1); held, eq, pk, last = 0., 1., 1., np.nan; H = np.zeros(len(s)); C = np.zeros(len(s)); prev = 0.
    for i, on in enumerate(s.values):
        if i: eq *= 1 + held * (px[i] / px[i - 1] - 1); pk = max(pk, eq)
        t = min(on * w[i] * (.5 if eq < .85 * pk else 1.), CAP)
        if abs(t - held) > .2 or on != prev: C[i] = abs(t - held) * (.0008 + .02 * v[i]); held = t
        prev = on; H[i] = held
    k = s.index + pd.Timedelta(hours=late); h = pd.Series(H, k).reindex(full.index).ffill().shift(1).fillna(0); q = pd.Series(C, k).reindex(full.index).fillna(0); r = h * full.pct_change().fillna(0) - q - h * .03 / 8760
    return day(r)[start:END - D], int((np.diff(s.values) != 0).sum())
def four(full, vol, late=0, hours=(0, 6, 12, 18), start="2018-01-01"):
    s = (full > full.shift(720)).astype(float); return pd.concat([sim(full, vol, s[s.index.hour == h], late, start)[0] for h in hours], axis=1).mean(axis=1)
def s1():
    full, vol = fast(); X = {l: four(full, vol, l) for l in (0, 1, 3, 6, 12, 24, 48)}; own = books(px6())["2018-01-01":END - D]; a = X[0]; O = dict(check_against_real_engine=dict(correlation=np.corrcoef(own, a)[0, 1], per_year=[100 * 365 * own.mean(), 100 * 365 * a.mean()]))
    for l, x in X.items(): O[f"late {l} h"] = dict(raw_per_year=100 * 365 * x.mean(), sharpe=x.mean() / x.std() * ann, **({} if l == 0 else {"against_on_time": eqgain(a, x)}))
    save("s1_delay", O)
def s2():
    full, vol = fast(); a = four(full, vol); O = dict(all_24_hours_as_books=eqgain(a, four(full, vol, hours=range(24))))
    for n in (720, 660, 780):
        x, k = sim(full, vol, (full > full.shift(n)).astype(float), 1); O[f"check every hour, {n} h"] = dict(**eqgain(a, x), changes_per_year=k / 7.5)
    save("s2_every_hour", O)
def s3():
    d = pd.read_parquet(f"{T3}/btc1m.parquet"); t = d.t.values; ix = np.arange(t[0], t[-1] + 1); l = np.log(pd.Series(d.c.values, t).reindex(ix).ffill()); r15 = l.diff(15); x15 = r15[::15]; sd = np.sqrt((x15 ** 2).rolling(672, min_periods=300).mean()).shift(1).reindex(ix).ffill().shift(15); z = (r15 / sd).values; L = l.values; T = pd.to_datetime(ix, unit="m"); n = len(L); O = {}; st0 = np.searchsorted(T, pd.Timestamp("2020-01-01"))
    for th in (5, 4, 6):
        for lag in (5, 0, 1, 30, 137):
            i, tr = st0, []
            c = np.flatnonzero(np.abs(z) > th); c = c[c >= st0]; free = 0
            for j in c:
                if j < free or j + lag + 1440 >= n: continue
                s = np.sign(z[j]); tr.append((T[j], s, s * r15.values[j], s * (L[j + lag] - L[j]), s * (L[j + lag + 60] - L[j + lag]), s * (L[j + lag + 240] - L[j + lag]), s * (L[j + lag + 1440] - L[j + lag]))); free = j + lag + 1440
            a = pd.DataFrame(tr, columns="t s jump gone h1 h4 h24".split()); net = a.h24 - .001; g = np.random.default_rng(3); m = np.array([net.values[g.integers(0, len(a), len(a))].mean() for _ in range(4000)])
            O[f"threshold {th}, {lag} min late"] = dict(trades=len(a), jump_pct=100 * a.jump.mean(), after_1h_4h_24h_pct=[100 * a[k].mean() for k in ("h1", "h4", "h24")], net_per_trade_pct=100 * net.mean(), se=100 * net.std() / len(a) ** .5, p=float((m - m.mean() >= net.mean()).mean()), up=100 * net[a.s > 0].mean(), down=100 * net[a.s < 0].mean(), size_left_1h_pct=100 * a.h1.abs().mean())
    save("s3_jumps", O)
globals()[sys.argv[1]]()
