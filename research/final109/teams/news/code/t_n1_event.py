"""After looking: the AI calls netted over the 24 hours each one covers, hourly book, size by volatility. Costs after netting."""
from trades import *; sys.path.insert(0, "/home/user/mint/research/resolve153"); import res, pickle
r = pd.read_parquet(f"{RAW}/f109_news/ev_true.parquet"); q = r[r.ai.notna()].sort_values("i"); c = P[::60]; H0 = np.arange(len(c)); SER = {}; O = {}
def run(nm, side, w, late=0):
    e = np.ceil((q.i.values + 1) / 60).astype(int) + late; S = np.zeros(len(c) + 30); N_ = np.zeros(len(c) + 30)
    for a, s, k in zip(e, side, w):
        if a + 24 < len(c): S[a:a + 24] += s * k; N_[a:a + 24] += k
    pos = np.where(N_ > 0, S / np.maximum(N_, 1e-9), 0)[:len(c)]; lr = np.r_[0, c[1:] / c[:-1] - 1]; v = pd.Series(lr ** 2).ewm(halflife=480, min_periods=240).mean().values ** .5; w_ = np.clip(pos * .10 / 8760 ** .5 / v, -1.5, 1.5); w_ = np.nan_to_num(w_); h = np.r_[0, w_[:-1]]; t = np.abs(np.diff(h, prepend=0)); d = pd.to_datetime((H0 * 60 + LO) * 60, unit="s").floor("D"); f = lambda cm: pd.Series(h * lr - t * COST * cm).groupby(d).sum()["2020-06-01":"2025-02-06"]; return f(0.), f(1.), f(2.)
w1 = np.where(q.alert0, 1., 6908 / 1000)
for nm, s in (("AI alone", q.ai.values), ("AI + veto", q.side.values), ("AI minus quarter lean", (q.ai - q.groupby(q.made.dt.to_period("Q")).ai.transform("mean")).values)):
    g, n, n2 = run(nm, s, w1); J = res.judge(g, n, n2, late=run(nm, s, w1, 24)[1]); SER[nm] = J.pop("account"); O[nm] = J; print(nm, {k: round(J[k], 2) for k in ("gross_pp", "eq_pp", "se", "lo", "hi", "x2cost_pp", "late_pp")}, {k: round(v, 2) for k, v in J["own"].items()}, res.sr(g), J["by_year"])
pickle.dump((O, SER), open("/tmp/work/f109_news/n1_event.pkl", "wb"))
