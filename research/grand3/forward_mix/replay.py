"""Test of mix.py on 2020 to June 2025 with the research inputs, against research/grand2/challenger/out/daily.csv and research/grand3/portfolio/out/daily.csv. Nothing dated 1 July 2025 or later is read into a result.
Needs pandas and the research data of this machine. usage: python3 -B replay.py"""
import importlib.util, json, sys, numpy as np, pandas as pd
sys.dont_write_bytecode = True; from datetime import date, timedelta
G = "/home/user/w/r/research/"; S = importlib.util.spec_from_file_location("mix", G + "grand3/forward_mix/mix.py"); M = importlib.util.module_from_spec(S); S.loader.exec_module(M)
sys.path[:0] = [G + "grand/review2"]; import engine as X
S = importlib.util.spec_from_file_location("reg", G + "grand2/review/challenger/code/eng.py"); R = importlib.util.module_from_spec(S); S.loader.exec_module(R); T = pd.Timestamp; END = T("2025-06-30")
A, Z = date(2020, 1, 1), date(2025, 6, 29); M.WARM = (A - date(2017, 12, 12)).days; rd = lambda p: pd.read_csv(p, index_col=0, parse_dates=True)[:END]
def inputs(crash="round2", income=1.):
    rows = []; add = lambda k, key, sym, val, **e: rows.append(dict(kind=k, key=str(key), sym=sym, value="" if val is None or val != val else repr(float(val)), extra=json.dumps(e) if e else ""))
    b = X.btc()["2017-12-12":]; [add("cb", t.strftime("%Y-%m-%dT%H"), "", v) for t, v in b.items()]
    for h in (15, 16): [add("ny", d.date(), str(h), v) for d, v in R.at(h).items()]
    t = R.t3; [add("bill", d.date(), "", 100 * t.get(d, np.nan)) for d in pd.date_range("2017-12-01", END) if d.weekday() < 5]
    f = rd("/home/user/w/run/review2/first.csv"); [(add("v1", d.date(), "", r.mint), add("l2", d.date(), "", r.mint200), add("crashto", d.date(), "", 1)) for d, r in f["2020":].iterrows()]
    p = X.btc()
    for name, ma in ((M.V1["mint"], 0), (M.L2["new"], 200)):
        W = X.btc_hold(ma=ma)
        for h in range(4):
            v = X.ew(np.r_[np.nan, p.values[h::4][1:] / p.values[h::4][:-1] - 1]); I = p.index[h::4]; [add("dec", d.strftime("%Y-%m-%dT%H"), name, w, v=float(s)) for d, w, s in zip(I, W[h][h::4], v) if d >= T("2019-12-01")]
    g = R.gd; wg = X.gold_hold().reindex(g.index).ffill(); vg = X.ew(g.pct_change().values); I = g.index; [add("gold", I[i].date(), "", wg.iloc[i], v=float(vg[i - 1]), note=str(I[i - 1].date())) for i in range(1, len(I)) if I[i] >= T("2019-12-01")]
    ses = [d for d in I if d >= T("2017-12-12")]; day = (R.at(16) * np.exp(-.0025 / 365 * np.arange(len(R.CAL)))).reindex(ses); ib = rd(R.DD + "IBIT.csv").close.reindex(ses); u = T("2024-01-12"); fake = day / day[u] * ib[u]; ibit = ib.where(pd.DatetimeIndex(ses) >= u, fake).ffill()
    e = R.reserve(); biti = 20 * (1 + e.sh.reindex(ses).fillna(0)).cumprod(); sh = rd(R.DD + "SHRIX.csv"); fu = R.fut().reindex(ses)
    for d in ses:
        x = d.date(); add("px", x, "BTC=F", fu[d])
        if d < T("2019-12-31"): continue
        add("px", x, "IBIT", ibit[d]); add("px", x, "FBTC", ibit[d] * 1.6); add("px", x, "BITI", biti[d]); add("px", x, "GLDM", g[d] / 5); add("px", x, "PHYS", g[d] / 13); q = sh.reindex([d]).iloc[0]; add("px", x, "SHRIX", q.close, **({"div": float(q["div"])} if q["div"] else {}))
    c = rd(G + "grand2/forced2/out/daily.csv").b_coin_pairs_unhedged if crash == "round2" else pd.read_csv(G + "grand3/crash/out/daily_bo.csv", index_col=0, parse_dates=True).b_C
    c = c["2020":END]; [add("crash", f"x{d.date()}", "", v * income, day=str(d.date())) for d, v in c.items() if v]
    K = M.Known(); [K.put(r) for r in rows]; days = {d.date() for d in ses}; return K, lambda d: d in days
def frame(K, live, **k):
    W = list(M.walk(K, A, Z, live, **k)); D = pd.DataFrame(W); D["day"] = pd.to_datetime(D.day); return W, D.pivot(index="day", columns="book", values="return").astype(float), D
def st(x): w = (1 + x).cumprod(); t = X.tbill().reindex(x.index); e = x - t; return [round(v, 2) for v in (100 * (w.iloc[-1] ** (365 / len(x)) - 1), 100 * (1 - w / np.maximum(w.cummax(), 1)).max(), e.std() * 1910.5)]
if __name__ == "__main__":
    O = {}; old = rd(G + "grand2/challenger/out/daily.csv")[str(A):str(Z)]; D5 = rd(G + "grand3/portfolio/out/daily.csv")[str(A):str(Z)]; K, live = inputs(); tb0 = M.TB_FEE
    def compare(name, a, b): a, b = a.align(b, join="inner"); O[name] = dict(program=st(a), research=st(b), link=round(float(a.corr(b)), 4), points_a_year=round(36500 * float((a - b).mean()), 2), largest_day=round(100 * float((a - b).abs().max()), 2)); print(name, O[name], flush=True)
    W, F, D = frame(K, live, warm=date(2018, 7, 1)); assert len(F) == len(old), (len(F), len(old))
    for a, b in (("Best MINT", "MINT"), ("MINT + 200-day", "MINT + 200-day"), ("60% Best MINT + T-bills", "60% MINT + T-bills"), ("GROWTH", "GROWTH"), ("CORE", "CORE")): compare(a, F[a], old[b])
    compare("CORE without SHRIX", F["CORE without SHRIX"], old["CORE"]); D.to_csv("/home/user/w/run/r3/replay_rows.csv", index=False)
    M.TB_FEE = 0.; g = M.GOLD; W2, F2, _ = frame(K, live, warm=date(2018, 7, 1), whole=False); compare("CORE, parts of shares, no T-bill fee", F2["CORE"], old["CORE"]); M.TB_FEE = tb0
    _, F3, _ = frame(K, live); compare("CORE, books start in cash on the first day (as live)", F3["CORE"], old["CORE"]); compare("SPREAD, books start in cash", F3["SPREAD"], D5["D5 (SPREAD)"])
    KC, live = inputs("C", .5 / 100 / 365 / 1); _, F4, D4 = frame(inputs("C", 1.)[0], live, warm=date(2018, 7, 1)); compare("SPREAD, form C as recorded in Round III", F4["SPREAD"], D5["D5 (SPREAD)"])
    zero = inputs()[0]; zero.d["crash"] = {}; _, F5, D_ = frame(zero, live, warm=date(2018, 7, 1)); [compare(f"{b}, crash orders earn nothing", F5[b], old[b.replace(" without SHRIX", "")]) for b in ("CORE without SHRIX", "CORE", "GROWTH")]; compare("SPREAD, crash orders earn nothing", F5["SPREAD"], D5["D5 (SPREAD)"])
    t = X.tbill().reindex(F.index); O["swing"] = {b: round(float((F5[b] - t).std() * 1910.5), 1) for b in F5}; O["link with MINT"] = {b: round(float((F5[b] - t).corr(F5["Best MINT"] - t)), 2) for b in F5}; print(O["swing"], O["link with MINT"])
    # power of the registered comparison, from the replay's own months
    for b in ("CORE without SHRIX", "GROWTH", "CORE", "SPREAD"):
        k = O["swing"][b] / O["swing"]["Best MINT"]; x = F5[b] - t - k * (F5["Best MINT"] - t); m = x.groupby(x.index.to_period("M")).sum(); sd = float(m.std()); from scipy import stats as Q; o = {}
        for gain in (1, 2, 3, 5):
            o[f"{gain} points a year"] = {n: round(float(1 - Q.nct.cdf(Q.t.ppf(1 - M.PASS, n - 1), n - 1, gain / 1200 / sd * n ** .5)), 2) for n in (12, 24, 36)}
        need = {g_: round(((Q.norm.ppf(1 - M.PASS) + .8416) * sd * 1200 / g_) ** 2 / 12, 0) for g_ in (1, 2, 3)}; O[f"power {b}"] = dict(scale=round(k, 3), month_error=round(1200 * sd, 1), chance=o, years_for_80=need); print(b, O[f"power {b}"])
    json.dump(O, open(G + "grand3/forward_mix/out/replay.json", "w"), indent=1)
