"""Price-only size rules: SPIKE-CUT, GOLD-CALM, MI1-E-CONF, MI1-E-REGIME, WARNING-CUT; real history, other markets, made-up prices (lab_price). usage: sizes.py <names>"""
from fcast import *
SD = lambda d, hl: np.sqrt((d.r ** 2).ewm(halflife=hl, min_periods=20, adjust=False).mean())
def spike(d): return pd.Series(np.where(SD(d, 5) > 1.8 * SD(d, 60), 0., 1.), d.index)
def med(d, n): s = SD(d, 20); return s, s.rolling(n, min_periods=100).median()
def calm(d, n=250): s, m = med(d, n); return pd.Series(np.where(s < m, 1., 0.), d.index).where(m.notna())
def regime(d, n): s, m = med(d, n); return pd.Series(np.where(s > m, .5, 1.), d.index).where(m.notna())
def conf(d, T, ppy, H=5):
    """Old constants (decide.py): 5-session results over 20-day risk, last 750, 5% mark adjusted by .01 x miss. Returns size / today's size."""
    s = SD(d, 20) * H ** .5; f = np.expm1(d.r.rolling(H).sum().shift(-H)); z = (f / s).values; n = len(z); al = .05; q = np.full(n, np.nan); pend = {}; sc = []
    for i in range(n):
        j = i - H
        if j >= 0 and np.isfinite(z[j]):
            sc.append(z[j])
            if j in pend: al = float(np.clip(al + .01 * (.05 - (z[j] < pend[j])), .005, .2))
        if len(sc) > 250: pend[i] = q[i] = np.quantile(sc[-750:], al)
    new = (1.645 * T * (H / ppy) ** .5 / (np.maximum(-q, .2) * s)).clip(upper=1); old_ = (T / (SD(d, 20) * ppy ** .5)).clip(upper=1); return (new / old_).clip(0, 2)
def warn(d, iv=None, start=None):
    y = target(d, 5); X = base_x(d)
    if iv is not None: X["iv"] = 2 * np.log(iv.reindex(d.index).ffill(limit=3)); k = X.iv.notna().values; X, y = X[k], y[k]
    f = wf(X, y, 5, first=250); hi = f > f.expanding(60).quantile(.9).shift(1); return pd.Series(np.where(hi, .5, 1.), f.index).where(f.notna())
def panel(rule, lag=2):
    """Always long on every market; rule against its own average size so far; equal-risk Sharpe difference."""
    P, U = {}, {}
    for m in names():
        d = mkt(m)
        if len(d) < 1500: continue
        w = rule(d).shift(lag); k = w.notna(); r = np.expm1(d.r)[k]; w = w[k]; x = w * r - w.diff().abs().fillna(0) * .0005; y = w.expanding(60).mean().shift(1).bfill() * r; P[m] = x / x.std() - y / y.std(); U[m] = P[m].mean() * 252 ** .5
    z = pd.DataFrame(P)["1990":].mean(axis=1); e = mean_se(z, 60); return dict(markets=len(P), sharpe_gain=e["gain"] * 252 ** .5, se=e["se"] * 252 ** .5, better=int(sum(v > 0 for v in U.values())), periods={f"{a}-{c}": [mean_se(z[a:c])[q] * 252 ** .5 for q in ("gain", "se")] for a, c in (("1990", "1999"), ("2000", "2009"), ("2010", "2019"), ("2020", "2025"))})
# ---- the same rules on made-up prices: factor on MINT's own holding
def Lsd(R, hl):
    a = 1 - .5 ** (1 / hl); v = np.full_like(R, 1e-4); v[:, 1] = R[:, 0] ** 2 + 1e-6
    for t in range(2, R.shape[1]): v[:, t] = (1 - a) * v[:, t - 1] + a * R[:, t - 1] ** 2
    return np.sqrt(v)
def own(R, asset): h = b.rule(R, R); return h[0] if asset == "btc" else h[1]
def Lmed(s, n=365): return pd.DataFrame(s.T).rolling(n, min_periods=100).median().bfill().values.T
def Lhar(R):
    """HAR on squared daily moves with the exam's own first 260 days left as warm-up: fixed equal thirds in logs of 5-, 22- and 60-day averages (no fitting in the lab)."""
    c = np.cumsum(np.c_[np.zeros(len(R)), R ** 2], 1); f = lambda k: np.c_[np.full((len(R), k), 1e-4), (c[:, k:-1] - c[:, :-k - 1]) / k]; return np.sqrt(np.exp((np.log(f(5) + 1e-9) + np.log(f(22) + 1e-9) + np.log(f(60) + 1e-9)) / 3))
L_ = {"SPIKE-CUT": lambda a: lambda R: own(R, a) * (Lsd(R, 5) <= 1.8 * Lsd(R, 60)), "GOLD-CALM": lambda a: lambda R: own(R, a) * (Lsd(R, 20) < Lmed(Lsd(R, 20))), "MI1-E-REGIME": lambda a: lambda R: own(R, a) * np.where(Lsd(R, 20) > Lmed(Lsd(R, 20)), .5, 1), "S4-VOLTGT": lambda a: lambda R: np.minimum(own(R, a) * np.clip(Lsd(R, 20) / Lhar(R), 0, 2), .85)}
def Lwarn(a):
    def f(R): s = Lhar(R); q = pd.DataFrame(s.T).expanding(60).quantile(.9).shift(1).bfill().values.T; return own(R, a) * np.where(s > q, .5, 1.)
    return f
def Lconf(a):
    def f(R): s = Lsd(R, 20); c = np.cumsum(np.c_[np.zeros(len(R)), R], 1); z = np.c_[np.zeros((len(R), 6)), (c[:, 5:-1] - c[:, :-6])][:, :R.shape[1]] / (np.c_[np.full((len(R), 5), .03), s[:, :-5]] * 5 ** .5); q = pd.DataFrame(z.T).rolling(750, min_periods=250).quantile(.05).fillna(-1.645).values.T; return np.minimum(own(R, a) * np.clip(1.645 / np.maximum(-q, .2), 0, 2), .85)
    return f
L_["WARNING-CUT"], L_["MI1-E-CONF"] = Lwarn, Lconf
def lab(code, asset): r = b.lab_price(L_[code](asset), asset); r["note"] = "MINT's own rule on made-up prices is the baseline; this rule changes only its size"; return r
def go(code, mb, mg, asset, pan=None, **k):
    real, n = money(mb, mg, start=b.START if code != "WARNING-CUT" else None); keep(code, real, n); parts = {q: [r_[x] for x in ("eq_pp", "se")] + [r_["over_twin"]["gain"], r_["over_twin"]["se"]] for q, r_ in ((q, money(**{q: m}, start=b.START)[0]) for q, m in (("mb", mb), ("mg", mg)) if m is not None)}
    r = save(code, dict(real=real, parts=parts, panel=panel(pan) if pan else None, lab=lab(code, asset), **k)); print("##", code); show(real, "eq_pp", "se", "lo", "hi", "twin_pp", "x2cost_pp", "late_pp", "without_best_year_pp", "worst_fall_mint", "worst_fall_new", "average_multiple", "turnover_per_year", "kept_best_months"); print(parts, r["panel"], {a: (v["gain"], v["se"]) for a, v in r["lab"]["results"].items()}, b.clean(k), flush=True)
def spikecut(): go("SPIKE-CUT", spike(B), spike(G), "btc", spike, days_out={"btc": float((spike(B) == 0).mean()), "gold": float((spike(G) == 0).mean())}, old_coins=[-1.44, .67])
def goldcalm(): go("GOLD-CALM", None, calm(G), "gold", calm)
def regime_(): go("MI1-E-REGIME", regime(B, 365), regime(G, 250), "btc", lambda d: regime(d, 250))
def conf_(): c, g = conf(B, .40, 365), conf(G, .12, 252); go("MI1-E-CONF", c, g, "btc", None)
def warning():
    atm = None
    try: atm = pd.read_csv(f"{VR}/skew_BTC.csv", index_col=0, parse_dates=True).atm; atm.index = atm.index - D
    except FileNotFoundError: pass
    k = {}
    if atm is not None: r = money(warn(B, atm), None)[0]; k["with_option_prices"] = {q: r[q] for q in ("eq_pp", "se", "window")} | dict(over_twin=r["over_twin"])
    r = money(None, warn(G))[0]; k["gold_half"] = {q: r[q] for q in ("eq_pp", "se")} | dict(over_twin=r["over_twin"]); go("WARNING-CUT", warn(B), None, "btc", warn, days_warned=float((warn(B) == .5).mean()), **k)
def s4lab(): r = load("S4-VOLTGT"); r["lab"] = lab("S4-VOLTGT", "btc"); save("S4-VOLTGT", r); print({a: (v["gain"], v["se"]) for a, v in r["lab"]["results"].items()})
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
