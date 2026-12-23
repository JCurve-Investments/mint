"""CONF-1 part A. usage: parta.py g | table"""
from base4 import *
def frame(asset):
    """One row a decision day: controls, outcomes, on-flag, GDELT news known at that time."""
    if asset == "btc": p = px6(); q = p[p.index.hour == 6]; news = gdelt("btc"); news.index = news.index + D + pd.Timedelta(hours=6); on = on_signal(q); lead = 0; s0 = "2017-06-01"
    else: q = gold_px()["2016-01-01":]; g = gold_px(); on = pd.Series(gold_on(g), g.index).reindex(q.index).values; news = gdelt("gold"); lead = 1; s0 = "2017-06-01"
    l = np.log(q); r = l.diff(); v = (r ** 2).ewm(halflife=20, min_periods=30).mean() ** .5; d = pd.DataFrame({f"r{n}": (l - l.shift(n)) / (v * n ** .5) for n in (1, 7, 30, 90)}); d["v"] = np.log(v); d["on"] = on; d["y5"] = (l.shift(-5 - lead) - l.shift(-lead)) / (v * 5 ** .5); d["y1"] = (l.shift(-1 - lead) - l.shift(-lead)) / v; d = d.join(news.reindex(d.index)); return d[s0:END - D]
CT = ["r1", "r7", "r30", "r90", "v"]
def both(d, c, sign=1, on=True):
    e = d[(d.on > 0) & d[c].notna()] if on else d[d[c].notna()]; X = e[CT].values; o = {}
    for y in ("y5", "y1"): o[y] = link(clean_rank(e[c].values, X), clean_rank(e[y].values, X), sign=sign)
    r = lambda v: st.rankdata(v, nan_policy="omit"); k = e.y5.notna(); o["plain_link_before_cleaning"] = float(st.spearmanr(e[c][k], e.y5[k])[0]); o["link_with_past_week"] = float(st.spearmanr(e[c], e.r7, nan_policy="omit")[0]); o["by_year"] = {int(t): round(float(st.spearmanr(g[c], g.y5, nan_policy="omit")[0]), 3) for t, g in e.groupby(e.index.year) if len(g) > 40}; return o
def table(d, c):
    """Average next-5-day result when the trend is up and news is bad, neutral, good; and when the trend is down."""
    o = {}
    for lab, e in (("trend up", d[d.on > 0]), ("trend down", d[d.on == 0])):
        z = e[c]; o[lab] = {n: dict(days=int(k.sum()), average_5day_in_vols=e.y5[k].mean(), se=float(e.y5[k].std() / max(1, k.sum() / 5) ** .5), up_pct=100 * float((e.y5[k] > 0).mean())) for n, k in (("bad", z < -.5), ("neutral", z.abs() <= .5), ("good", z > .5))}
    return o
if __name__ == "__main__":
    for a in ("btc", "gold"): d = frame(a); save(f"a_gdelt_{a}", dict(tone=both(d, "tone"), table=table(d, "tone"), other_news_shown={c: both(d, c)["y5"] for c in ("news", "cb", "war", "infl")}))
