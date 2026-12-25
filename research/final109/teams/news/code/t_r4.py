"""T1 for the call-selection ideas: the 24-hour netted book fed only with the calls each idea trades (AI + veto; and AI alone, secondary)."""
from trades import *; sys.path.insert(0, "/home/user/mint/research/resolve153"); import res, pickle
r = pd.read_parquet(f"{RAW}/f109_news/ev_true.parquet"); q0 = r[r.ai.notna()].sort_values("i").reset_index(drop=True); c = P[::60]; H0 = np.arange(len(c)); SER = {}; O = {}; d_ = pd.to_datetime((H0 * 60 + LO) * 60, unit="s").floor("D")
lr = np.r_[0, c[1:] / c[:-1] - 1]; v = pd.Series(lr ** 2).ewm(halflife=480, min_periods=240).mean().values ** .5
def run(q, side, late=0):
    e = np.ceil((q.i.values + 1) / 60).astype(int) + late; w = np.where(q.alert0, 1., 6.908); S = np.zeros(len(c) + 30); N_ = np.zeros(len(c) + 30)
    for a, s, k in zip(e, side, w):
        if a + 24 < len(c): S[a:a + 24] += s * k; N_[a:a + 24] += k
    pos = np.where(N_ > 0, S / np.maximum(N_, 1e-9), 0)[:len(c)]; w_ = np.nan_to_num(np.clip(pos * .10 / 8760 ** .5 / v, -1.5, 1.5)); h = np.r_[0, w_[:-1]]; t = np.abs(np.diff(h, prepend=0)); f = lambda cm: pd.Series(h * lr - t * COST * cm).groupby(d_).sum()["2020-06-01":"2025-02-06"]; return f(0.), f(1.), f(2.)
al = (q0.f != "B4") & ~q0.old & (q0.prob >= .55); dn = q0.side * q0.react; one = lambda x: pd.Series(True, x.index)
M = dict(ALERTS=al, C65=al & (q0.prob >= .65), R3=q0.age <= 60, GATES=(q0.age <= 60) & (dn < .5 * q0.mid) & (q0.mid >= q0.sig_win) & (q0.mid >= .8), FADE71=(q0.react.abs() > .25 * q0.sigma) & (np.sign(q0.react) != q0.side))
for nm in ("ALERTS", "C65", "R3", "R4", "GATES", "FADE71", "R4 AI alone"):
    sd = q0.ai if "alone" in nm else q0.side; m = (np.sign(q0.trend) != sd) if nm.startswith("R4") else M[nm]; m &= sd != 0; q = q0[m]; g, n, n2 = run(q, sd[m].values); J = res.judge(g, n, n2, late=run(q, sd[m].values, 24)[1]); SER[nm] = J.pop("account"); y = (q.d1 / q.sigma).clip(-4, 4); k = y.notna(); L = b.link(sd[m][k].values, y[k].values, L=20); O[nm] = dict(real=J, link=[L["link"], L["se"], L["n"]]); print(nm, len(q), "link", np.round(O[nm]["link"], 3), {k: round(J[k], 2) for k in ("gross_pp", "eq_pp", "se", "lo", "hi", "x2cost_pp", "late_pp")}, "own SR", round(J["own"]["sr"], 2), round(J["own"]["se"], 2), "gross", round(res.sr(g)["sr"], 2), J["by_year"])
pickle.dump((O, SER), open("/tmp/work/f109_news/r4.pkl", "wb"))
m = pickle.load(open("/tmp/work/f109_news/n1_money.pkl", "rb"))[0]
for k in ("FOLLOW-R4", "LIVE-C", "NEWS-FADE71", "C65"): print(k, m[k]["gross"], m[k]["trades"], m[k]["right"], m[k]["needed_right"])
