"""RESOLVE-153 shared parts on top of Project 226's bench. Paper research; nothing dated 2025-07-01 or later.
stream()     an income or long/short book beside MINT, correctly sized        book()  translation T1    gate() T2    extreme() T3
sr()         reward for risk with error       worth() what it can be worth to MINT       pool()  own history + new evidence
needed_link() / equivalence()  is a well-measured edge below what costs require?      put()  one checked file per idea"""
import json, os, sys
import numpy as np, pandas as pd
from scipy import stats as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/../p226"); import bench as b
RAW, END, COST = b.RAW, b.END, b.COST; SER = f"{RAW}/r153"

# ---------------------------------------------------------------- reward for risk, worth, pooling
def sr(x, ppy=365, L=91, B=4000, seed=5):
    """Yearly reward for risk (mean over spread) of net returns, block-bootstrap error, one-sided p, 90% range. ppy = observations a year."""
    x = np.asarray(pd.Series(x).dropna(), float); n = len(x); L = max(2, min(int(round(L * ppy / 365)), n // 5)); s = b._sums([x, x * x], L, B, seed); q = s[0] / np.sqrt(np.maximum(s[1] - s[0] ** 2, 1e-18)) * ppy ** .5; v = x.mean() / x.std() * ppy ** .5; e = float(q.std()); return dict(sr=float(v), se=e, p=float(st.norm.sf(v / e)), lo=float(v - 1.645 * e), hi=float(v + 1.645 * e), n=n, years=n / ppy)
def worth(s, link=0.): 
    """Best possible gain, points a year at MINT's risk, of a stream with net reward for risk s and correlation `link` with MINT (perfectly sized; 0 if it does not help)."""
    S, v = 1.88, 14.0; a = (s - link * S) / np.sqrt(max(1 - link * link, 1e-9)); return float(v * (np.sqrt(S * S + a * a) - S)) if a > 0 else 0.
def pool(items, between=.15):
    """items: list of dict(sr, se, own=True/False). Evidence from other markets carries an extra spread `between`. Returns pooled sr, se, p, 90% range and Cochran's Q p-value for disagreement."""
    v = np.array([i["sr"] for i in items], float); s = np.array([np.hypot(i["se"], 0 if i.get("own") else between) for i in items], float); w = 1 / s ** 2; m = float((w * v).sum() / w.sum()); e = float(w.sum() ** -.5); q = float((w * (v - m) ** 2).sum()); return dict(sr=m, se=e, p=float(st.norm.sf(m / e)), lo=m - 1.645 * e, hi=m + 1.645 * e, disagree_p=float(st.chi2.sf(q, len(v) - 1)) if len(v) > 1 else None, parts=items)
def smallest_seen(se, chance=.8): return float((st.norm.isf(.05) + st.norm.ppf(chance)) * se)
def years_needed(gain, se, years, chance=.8): return float(years * (smallest_seen(se, chance) / gain) ** 2) if gain and gain > 0 else None

# ---------------------------------------------------------------- equivalence: is the edge below cost?
def needed_link(cost_side, vol_day, h, rho=0.):
    """Rank link a clue needs with the next h days only to pay its trading. vol_day: daily spread of the market. rho: the clue's own link with itself h days later (a slow clue trades less)."""
    return float(1.13 * np.sqrt(max(1 - rho, 0)) * cost_side / (vol_day * np.sqrt(h)))
def equivalence(value, se, needed):
    """value, se: measured edge; needed: edge required by costs, same unit. below=True answers the question 'cannot pay'. power: chance of seeing an edge of exactly `needed` + 0 had it been there."""
    hi = value + 1.645 * se; return dict(edge=float(value), se=float(se), hi=float(hi), needed=float(needed), below=bool(hi < needed), p_below=float(st.norm.cdf((value - needed) / se)), power=b.power(needed, se))

# ---------------------------------------------------------------- translations
def stream(x, share=.2):
    """MINT plus a book. x: daily return above T-bills after costs (0 on idle days). Size from past days only: the larger of the last 180 days' and the whole past's spread, two days old, so idle books are not blown up; a fixed scale then brings the added risk down to `share` if it still exceeds it (size only, recorded). Returns new account, mean money used, scale."""
    M = b.mint()["best"]; x = x[x.index < END]; s = x.reindex(M.index[(M.index >= x.index[0]) & (M.index <= x.index[-1])]).fillna(0.); m = M[s.index]; v = np.maximum(s.rolling(180, min_periods=60).std(), s.expanding(60).std()).shift(2); vm = m.rolling(365, min_periods=60).std().shift(2); w = (share * vm / v).clip(upper=2.).replace([np.inf, -np.inf], np.nan); k = w.notna(); w = w[k]; d = w * s[k]; q = d.std() / m[k].std(); c = float(min(1., share / q)) if q > 0 else 1.; return m[k] + c * d, float(w.mean() * c), c
def judge(gross, net, net2, late=None, share=.2, **kw):
    """Full record of a separate book given gross, net and doubled-cost daily returns. Same size (from the net book) for all, so the differences are costs only."""
    n, cap, c = stream(net, share); M = b.mint()["best"]; m = M[n.index]; w = ((n - m) / net.reindex(n.index).fillna(0).where(lambda z: z.abs() > 1e-12)).ffill().bfill().fillna(0); f = lambda z: m + w * z.reindex(n.index).fillna(0); r = b.evaluate(n, x2=f(net2), late=None if late is None else f(late), capital=cap, **kw); r["gross_pp"] = b.gain(m, f(gross))["gain"]; r["own"] = sr(net.reindex(n.index).fillna(0)); r["link_with_mint"] = float(np.corrcoef(net.reindex(n.index).fillna(0), m)[0, 1]); r["worth_if_perfectly_sized"] = worth(r["own"]["sr"], r["link_with_mint"]); return r | dict(account=n)
def book(z, r, cost, hold=5, late=0):
    """T1 on one market. z: clue in standard units (Series, known by the end of its date); r: daily returns; the position is the mean of the last `hold`//3 (at least 1) clues, sized to constant risk, traded from the next day (late adds days). Returns gross, net, doubled-cost returns."""
    r = r.fillna(0); z = z.reindex(r.index).ffill(limit=5).clip(-2.5, 2.5); v = ((r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5); q = max(1, hold // 3); h = (z.rolling(q, min_periods=1).mean() * .10 / 365 ** .5 / v).clip(-1.5, 1.5).fillna(0); keep = np.arange(len(h)) % q == 0; h = h.where(keep).ffill().fillna(0).shift(1 + late).fillna(0); t = h.diff().abs().fillna(0); g = h * r; return g, g - t * cost, g - 2 * t * cost
def gate(net, t_min=2., years=2):
    """T2: the book trades only while the t-value of its own past net result (known two days earlier) is above t_min after at least `years` years. 1 or 0 per day."""
    x = net.fillna(0); n = np.arange(1, len(x) + 1); m = x.expanding().mean(); s = x.expanding().std(); t = (m / s * np.sqrt(n)).shift(2); return ((t > t_min) & (n > 365 * years)).astype(float)
def extreme(z, up=1.5, down=.5, q=.1, n=730, mp=250):
    """T3: MINT's holding is multiplied by `up` in the best and `down` in the worst tenth of the clue's own past, else 1. Feed to bench.multiply after shifting (1 day Bitcoin, 3 gold)."""
    p = z.shift(1).rolling(n, min_periods=mp); a, c = p.quantile(1 - q), p.quantile(q); return pd.Series(np.where(z > a, up, np.where(z < c, down, 1.)), z.index).where(a.notna(), 1.)

# ---------------------------------------------------------------- records
CAUSES = ("too little data or power", "weak but possibly real signal", "trading costs", "wrong implementation or assumptions", "market conditions", "trading horizon", "overfitting or unsuitable learner", "forecast not turned into profit")
FAULT = ("the idea", "the testing method", "both", "neither, too little data"); METHODS = ("Shadow Clones", "Return by Death", "Byakugan", "Observation Haki", "Shikamaru", "Pokemon", "First principles")
NEED = ("cause", "fault", "diagnosis", "correction", "methods", "test", "new_data", "result", "missing_evidence", "next_step", "class_proposed", "class_reason")
def put(team, code, series=None, **k):
    """One file per idea. Required: NEED. Optional but wanted: own (dict from evaluate/judge), btc, gold (dicts gain,se or text why not), new_evidence (list of dicts what, sr|link, se, p, n, new=True/False, net=True/False), pooled (from pool), comparison (dict gain,se,lo,hi,p: new part against old part), equivalence (from equivalence), risk (dict worst_fall, twin_worst_fall, tail, twin_tail, p, other_markets_agree), forecast (dict value,se,p,periods), confirm (dict frozen_rule, data, net, p: the reserve test), stand_in (text or None), secondary (list), after_looking (list), shares_test_with."""
    m = [q for q in NEED if k.get(q) in (None, "")]; assert not m, f"{code}: missing {m}"; assert k["cause"] in CAUSES and k["fault"] in FAULT and set(k["methods"]) <= set(METHODS) and k["methods"], (code, "cause, fault or methods"); assert int(k["class_proposed"]) in (1, 2, 3, 4, 5)
    assert code in {a["code"] for a in json.load(open(f"{HERE}/teams/{team}/assignment.json"))}, code
    if isinstance(k.get("own"), dict): k["own"] = {i: v for i, v in k["own"].items() if i != "account"}
    if series is not None: assert series.index.max() < END; os.makedirs(SER, exist_ok=True); pd.DataFrame(dict(r=series)).to_parquet(f"{SER}/{code}.parquet")
    d = f"{HERE}/teams/{team}/entries"; os.makedirs(d, exist_ok=True); json.dump(b.clean(dict(code=code, team=team) | k), open(f"{d}/{code}.json", "w"), indent=1); return k
def old_series(code):
    """Project 226's saved account for this idea (daily, Series), or None."""
    f = f"{RAW}/p226/{code}.parquet"; return pd.read_parquet(f).r if os.path.exists(f) else None
