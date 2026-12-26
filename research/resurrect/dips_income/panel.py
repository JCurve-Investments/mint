"""Every income stream MINT tested that can be rebuilt, with its registered rule. Each is a daily return above T-bills. f(cm, late): cm = cost multiple, late = extra sessions before every trade.
usage: panel.py  -> /tmp/e8/raw/dips_income/streams.parquet (cost x1), streams_x2, streams_late, gross.json"""
import os, sys, json
E = "/home/user/wt/e8/research"; Q = "/home/user/wt/tech/research/tech1/quant"; sys.path[:0] = [f"{E}/clones_v2"]
from v2 import *
import partd, signals as Sg, dips as Dp
T = partd.T; ME = "/tmp/e8/raw/dips_income"; TB = T.TB; Sg.RAW = ME; H0 = lambda ix: pd.Series(ix, ix)
def cal(x): return x.reindex(pd.date_range(x.index[0], END - D)).fillna(0)
def held(ww, o, cost):
    """ww: money held from the open of a session to the next open, known the evening before. Booked on the day the period ends (as in THREE-1)."""
    ro = (o.shift(-1) / o - 1).fillna(0); d = (ww * ro - ww.diff().abs().fillna(0) * cost).shift(1).fillna(0); h = cal(ww.shift(1)).where(lambda s: s.index.isin(ww.index)).ffill().fillna(0); return cal(d) - h * TB.reindex(h.index).ffill().fillna(0), float(ww.mean())
def frozen(o, c, cost, late=0, **k): _, _, w = T.dip(o, c, 0, **k); return held(w.shift(1 + late).fillna(0), o, cost)
def avg(L): X = pd.DataFrame({i: a for i, (a, _) in enumerate(L)}); return X.mean(axis=1), float(np.mean([g for _, g in L]))
def yo(a): return a.open * a.adj / a.close, a.adj
F25 = "EWZ EWC EWP EWQ EWL EWD EWS EWM EWY EWT EWW EWI EWN EWO EWK XLE XLU XLV XLP XLY XLI XLB IYR SMH IBB".split()
def dips_gold(cm, late): return frozen(*T.gold(), .0005 * cm, late)
def dips_btc(cm, late): c = T.btcdays(); x, g = held(T.dip(c.shift(1), c, 0)[2].shift(1 + late).fillna(0), c.shift(1), .0005 * cm); return x.shift(-1).fillna(0), g
def dips_index(cm, late):
    L = []
    for s in ("ESF", "NQF", "FTSE", "GDAXI", "N225", "HSI", "AXJO", "GSPC"): a = yh(s); a = a[a.close > 0].dropna(subset=["open", "close"]); L.append(frozen(a.open.where(a.open > 0, a.close), a.close, .0003 * cm, late))
    return avg(L)
def dips_f11(cm, late): return avg([frozen(*yo(partd.yj(n)["2001-01-01":]), .0003 * cm, late) for n in partd.FUNDS])
def dips_f25(cm, late): return avg([frozen(*yo(a[a.open > 0]["1999-01-01":]), .0003 * cm, late) for a in (ybar(f"k5/y_{n}").dropna() for n in F25)])
def v2rule(L, cm, late):
    O = []
    for p in L:
        if not os.path.exists(f"{RAW}/{p}.json"): continue
        ix, c, o, sig, X, m = Dp.one(p); w = np.zeros(len(c))
        for t, x, _ in Dp.trades(c, o, sig, m): w[t + 1:x] = 1            # held from open t+1 to open x
        O.append(held(pd.Series(w, ix).shift(late).fillna(0), pd.Series(o, ix), .0003 * cm))
    return avg(O)
def dips_f32(cm, late): return v2rule(Dp.NEWF, cm, late)
def dips_s72(cm, late): return v2rule(Dp.SHARE, cm, late)
def dips_coins(cm, late):
    A = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); A = A[~A.s.str.contains("USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI")]; C = A.pivot_table(index="date", columns="s", values="c", aggfunc="last").asfreq("D"); V = A.pivot_table(index="date", columns="s", values="qv", aggfunc="last").reindex(C.index); U = (V.rolling(30, min_periods=20).median().rank(axis=1, ascending=False) <= 40).resample("MS").first().reindex(C.index, method="ffill"); W, R = {}, C.pct_change(fill_method=None)
    for n in C.columns[U.any()]:
        c = C[n].dropna()
        if len(c) >= 230: W[n] = T.dip(c.shift(1).shift(-1), c, 0)[2]
    W = pd.DataFrame(W).reindex(C.index).fillna(0); W = W.where(U[W.columns].fillna(False).astype(bool), 0) / 40; H = W.shift(2 + late).fillna(0); return (H * R[W.columns].fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .001 * cm - H.sum(axis=1) * TB.reindex(H.index).fillna(0), float(H.sum(axis=1).mean())
def funding_coins(cm, late, cap=1., filt=False):
    C, Q_, Fu, S, SQ = T.panel(); Fu = Fu * cap; ok = (SQ.rolling(30, min_periods=20).median() > 2e7) & C.notna() & S.notna(); r = lambda x: x.pct_change(fill_method=None)
    if filt: ok &= ((C / S - 1).abs() < .05) & (r(C).rolling(30, min_periods=20).corr(r(S)) > .9)
    a = (Fu.rolling(7, min_periods=7).sum() * 365 / 7).where(ok); W = ((a.rank(axis=1, ascending=False, method="first") <= 10) & (a > .1)).astype(float).where(H0(C.index).dt.dayofweek == 6, np.nan); W.iloc[0] = 0; H = (W.ffill() * .075).where(C.notna() & S.notna(), 0).shift(1 + late).fillna(0); return ((H * (r(S) - r(C) + Fu).fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .0015 * cm - H.sum(axis=1) / .75 * TB.reindex(H.index).fillna(0))["2020-02-01":], float(2 * H.sum(axis=1).mean())
def rel(score, frac, cm, late, wk):
    C, V, Fu, _, _ = T.panel(); s = score(np.log(C)).where((V.rolling(30, min_periods=20).median().rank(axis=1, ascending=False) <= 50) & C.notna()); r = s.rank(axis=1, pct=True); f = lambda k: k.astype(float).div(k.sum(axis=1), axis=0).fillna(0); W = .5 * f(r > 1 - frac) - .5 * f(r <= frac)
    if wk: W = W.where(H0(W.index).dt.dayofweek == 6, np.nan); W.iloc[0] = 0; W = W.ffill()
    H = W.shift(1 + late).fillna(0); return ((H * C.pct_change(fill_method=None).fillna(0)).sum(axis=1) - (H * Fu.fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .001 * cm)["2020-03-01":], float(H.abs().sum(axis=1)["2020-06-01":].mean())
def rel_coins(cm, late): return rel(lambda l: l - l.shift(28), .2, cm, late, True)
def rel_losers(cm, late): return rel(lambda l: -(l - l.shift(1)), .1, cm, late, False)
def rel_goldsilver(cm, late):
    X = pd.concat([yh("GLD").adj, yh("SLV").adj], axis=1).dropna(); X.columns = ["g", "s"]; R = X.pct_change().fillna(0); ex = H0(X.index).diff().dt.days.fillna(1); l = np.log(X.g / X.s); z = (l - l.rolling(250).mean()) / l.rolling(250).std(); w = (-z / 2).clip(-1, 1).fillna(0); k = w.where(H0(w.index).dt.isocalendar().week.diff().fillna(1) != 0).ffill().shift(late); return cal(k.shift(2).fillna(0) * (R.g - R.s) - 2 * k.shift(1).diff().abs().fillna(0) * .0005 * cm - k.shift(2).abs().fillna(0) * .005 / 365 * ex), float(2 * k.abs().mean())
def rel_funds(cm, late):
    P = pd.read_csv(f"{RAW}/etf22.csv", index_col=0, parse_dates=True)[:END - D].ffill(); R = P.pct_change(fill_method=None); v = R.rolling(60, min_periods=40).std(); ex = H0(P.index).diff().dt.days.fillna(1); s = (np.log(P.shift(21)) - np.log(P.shift(252))) / v; r = s.rank(axis=1, pct=True); w = (r > 2 / 3) / v; q = (r <= 1 / 3) / v; W = .5 * w.div(w.sum(axis=1), axis=0).fillna(0) - .5 * q.div(q.sum(axis=1), axis=0).fillna(0); e = pd.Series(W.index.month, W.index).diff().fillna(1) != 0; W = W.where(e, np.nan).ffill().fillna(0); H = W.shift(2 + late).fillna(0); return cal((H * R.fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .0005 * cm - H.abs().sum(axis=1) / 2 * .005 / 365 * ex), float(H.abs().sum(axis=1).mean())
def tech():
    sys.path[:0] = [Q]; import run as R; R.T1R = ME; import qlib; qlib.T1R = ME; return R
def rel_value(cm, late): R = tech(); m = {k: c for k, c in R.markets("e").items() if R.group_(k) != "fx"} | {f"ccy{k}": s.dropna() for k, s in R.ccy()[R.G10].items()}; m = {k: c.shift(late).dropna() for k, c in m.items()} if late > 9 else m; return cal(R.xs(m, cost=cm)[0]), float("nan")
def prem_carry(cm, late): return cal(tech().carry(cost=cm)), float("nan")
def prem_vix(cm, late):
    x, a, b = partd.yj("VIXY"), yh("VIX").close, ybar("v2/y_VIX3M").close; r = x.adj.pct_change(); v = r.rolling(60, min_periods=40).std().shift(1) * 252 ** .5; w = (.1 / v).clip(upper=.3) * ((a / b).reindex(x.index).ffill(limit=2) < 1).astype(float); h = w.shift(2 + late).fillna(0); return cal(-h * r.fillna(0) - h.diff().abs().fillna(0) * .001 * cm - h * .03 / 252)["2011-06-01":], float(h.mean())
def turn(ix):
    m = ix.to_period("M"); k = pd.Series(np.arange(len(ix)), ix).groupby(m).transform(lambda z: np.arange(len(z))); n = pd.Series(1, ix).groupby(m).transform("sum"); return (((n - k) <= 1) | (k < 3)).astype(float)
def cal_turn(c, cost, late): w = turn(c.index).shift(late).fillna(0); r = c.pct_change().fillna(0); t = TB.reindex(c.index).ffill().fillna(0) * H0(c.index).diff().dt.days.fillna(1); return cal(w * (r - t) - w.diff().abs().fillna(0) * cost), float(w.mean())
def turn_shares(cm, late): return cal_turn(yh("SPY").adj["2000-06-01":], .0003 * cm, late)
def turn_btc(cm, late): return cal_turn(T.btcdays(), .001 * cm, late)
def turn_gold(cm, late): return cal_turn(yh("GLD").adj, .0005 * cm, late)
def monthend(bn, cm, late):
    d = pd.DataFrame(dict(s=ybar("v2/y_SPY").adj, b=ybar(f"v2/y_{bn}").adj)).dropna(); r = d.pct_change().fillna(0); w = pd.Series(0., d.index)
    for m, g in d.groupby(d.index.to_period("M")):
        j, e = d.index.get_loc(g.index[0]), d.index.get_loc(g.index[-1])
        if len(g) < 15 or j == 0: continue
        z = e - 4; w.iloc[z + 1:e + 1] = np.sign((d.s.iloc[z] / d.s.iloc[j - 1]) - (d.b.iloc[z] / d.b.iloc[j - 1]))
    w = w.shift(late).fillna(0); return cal(w * (r.b - r.s) - w.diff().abs().fillna(0) * .0006 * cm), float(2 * w.abs().mean())
def monthend_tlt(cm, late): return monthend("TLT", cm, late)
def monthend_ief(cm, late): return monthend("IEF", cm, late)
def fed_dates():
    f = f"{ME}/fomc.json"
    if not os.path.exists(f): import faster; faster.RAW = "/tmp/e8/raw/dips_income/fed"; os.makedirs(f"{faster.RAW}/v2", exist_ok=True); a = [str(x.date()) for x in faster.meetings()]; b = [str(x.date()) for x in store("e_fomc_release", "hhmm_ny").index]; json.dump(sorted({x for x in a if x < "2019-11-01"} | {x for x in b if x >= "2019-11-01"}), open(f, "w"))
    return pd.DatetimeIndex(json.load(open(f)))
def fed_night(cm, late):
    a = ybar("v2/y_SPY"); x = (a.open / a.close.shift(1) - 1); k = x.index.isin(fed_dates()); w = pd.Series(k * 1., x.index); return cal(w * (x - .0006 * cm - TB.reindex(x.index).ffill().fillna(0))), float(w.mean())          # a later trade would miss the night: no late form
def bonds_after(cm, late):
    C = "US DE GB FR IT JP CA AU".split(); rd = lambda s: pd.to_numeric(pd.read_csv(f"{ME}/fred/{s}.csv", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()[:"2025-05-31"]; W, R = {}, {}
    for c in C: d = pd.DataFrame(dict(y=rd(f"IRLTLT01{c}M156N"), s=np.log(rd(f"SPASTT01{c}M661N")).diff(), sr=rd(f"IR3TIB01{c}M156N"))).dropna(); x = -(d.s / d.s.rolling(36, min_periods=24).std()).clip(-3, 3); y0 = d.y / 100; Dn = (1 - (1 + y0 / 2) ** -20) / y0.clip(lower=.001); r = -Dn.shift(1) * y0.diff() + (d.y.shift(1) - d.sr.shift(1)) / 1200; W[c] = x.shift(2 + late) / r.rolling(36, min_periods=24).std().shift(2); R[c] = r
    W, R = pd.DataFrame(W), pd.DataFrame(R); k = R.notna() & W.notna(); W = W.where(k).fillna(0).div(k.sum(axis=1).clip(lower=1), axis=0) * .1 / 12 ** .5; x = ((W * R.fillna(0)).sum(axis=1) - .0002 * cm * W.diff().abs().sum(axis=1))["2002-01":"2025-05"]; x.index = x.index + pd.offsets.MonthEnd(0); return cal(x), float(W["2002":].abs().sum(axis=1).mean())
_P = {}
def futures(name, cm, late):                                            # V2 kept "all votes" as its finalist, so the learned stream is its plain yearly fit
    if not _P: _P["x"] = Sg.panel()
    P, Y, V = _P["x"]; f = "all learned" if name == "learned" else name; o = pd.DataFrame(Sg.scores(f, P, Y)).shift(late).values; Sg.COST = .0004 * cm; r, s = Sg.book(o, Y, V, "2001-01-01", "2025-06-30"); u = s.abs().stack().groupby(level=0).mean().expanding(26).mean().shift(1).reindex(s.index); w = (s.div(u, axis=0)).clip(-2, 2) * .1 / 52 ** .5 / 21 ** .5 * 1.6 / V; r = r[r.ne(0).cumsum() > 0]; r.index = r.index + 6 * D; r = r[r.index < END]; return cal(r), float(w.abs().sum(axis=1)["2006":].mean())     # a week's result is booked at its end
def fut_votes(cm, late): return futures("all votes", cm, late)
def fut_learned(cm, late): return futures("learned", cm, late)
def trend_funds(cm, late):
    P = pd.read_csv(f"{RAW}/etf22.csv", index_col=0, parse_dates=True)[:END - D].ffill(limit=5); r = P.pct_change(fill_method=None); m = P.rolling(200).mean(); on = (P.rolling(50).mean() > m) & m.notna(); iv = 1 / r.rolling(60).std().where(m.notna()); w = (iv.div(iv.sum(axis=1), axis=0) * on).fillna(0); h = w.shift(2 + late).fillna(0); ex = H0(P.index).diff().dt.days.fillna(1); return cal((h * r.fillna(0)).sum(axis=1) - h.diff().abs().sum(axis=1).fillna(0) * .001 * cm - h.sum(axis=1) * TB.reindex(P.index).ffill().fillna(0) * ex)["2004-01-01":], float(h.sum(axis=1).mean())
def trend_coins(cm, late):
    A = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); A = A[~A.s.str.contains("USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI")]; C = A.pivot_table(index="date", columns="s", values="c", aggfunc="last").asfreq("D"); V = A.pivot_table(index="date", columns="s", values="qv", aggfunc="last").reindex(C.index); old_ = C.notna().cumsum() >= 200; U = (V.rolling(90, min_periods=90).median().where(old_).rank(axis=1, ascending=False) <= 30).shift(1).resample("MS").first().reindex(C.index, method="ffill").fillna(False).astype(bool); W = (((C > C.shift(30)) & U) / 30.); H = W.shift(2 + late).fillna(0); return ((H * C.pct_change(fill_method=None).fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .0015 * cm - H.sum(axis=1) * TB.reindex(H.index).fillna(0))["2018-06-01":], float(H.sum(axis=1)["2018-06":].mean())
GROUP = dict(dips="dips_gold dips_btc dips_coins dips_index dips_f11 dips_f25 dips_f32 dips_s72", funding="funding_coins", relative="rel_goldsilver rel_coins rel_funds rel_losers rel_value", calendar="turn_shares turn_btc turn_gold monthend_tlt monthend_ief fed_night", premium="prem_vix prem_carry", links="bonds_after fut_votes fut_learned", trend="trend_funds trend_coins")
GROUP = {s: g for g, v in GROUP.items() for s in v.split()}
START = dict(dips_gold="2006-01-01", dips_btc="2016-01-01", dips_index="2002-01-01", dips_f11="2002-01-01", dips_f25="2001-01-01", dips_f32="2001-01-01", dips_s72="2000-01-01", dips_coins="2018-06-01", funding_coins="2020-06-01", rel_goldsilver="2008-01-01", rel_coins="2020-09-01", rel_funds="2008-01-01", rel_losers="2020-09-01", rel_value="2005-01-01", turn_shares="2000-06-01", turn_btc="2017-09-01", turn_gold="2005-01-01", monthend_tlt="2002-08-01", monthend_ief="2002-08-01", fed_night="2000-01-01", prem_vix="2011-06-01", prem_carry="2005-01-01", bonds_after="2002-01-01", fut_votes="2002-01-01", fut_learned="2004-01-01", trend_funds="2005-01-01", trend_coins="2018-06-01")   # the start each study registered or, where none, first full year
def build(cm=1, late=0, only=None):
    X, G = {}, {}
    for s in (only or GROUP):
        try: x, g = globals()[s](cm, late if s not in ("fed_night", "rel_value", "prem_carry") else 0); X[s] = x[START[s]:END - D]; G[s] = g
        except Exception as e: print("MISSING", s, repr(e)[:150], flush=True)
    return pd.DataFrame(X), G
if __name__ == "__main__":
    os.makedirs(ME, exist_ok=True)
    for n, k in dict(streams=(1, 0), streams_x2=(2, 0), streams_late=(1, 1)).items():
        X, G = build(*k); assert X.index.max() < END; X.to_parquet(f"{ME}/{n}.parquet"); print(n, X.shape)
        if n == "streams": json.dump(G, open(f"{ME}/gross.json", "w")); f = lambda x: x.mean() / x.std() * 365 ** .5; print(pd.DataFrame({s: dict(first=str(X[s].dropna().index[0])[:10], pa=36500 * X[s].mean(), vol=100 * X[s].std() * 365 ** .5, sharpe=f(X[s].dropna()), gross=G[s]) for s in X}).T.to_string())
