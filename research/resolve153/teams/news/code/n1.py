"""N1 scoring: links and right-rates of the AI vote, next 24 hours."""
from trades import *; sys.path.insert(0, "/home/user/mint/research/resolve153"); import res
r = pd.read_parquet(f"{RAW}/r153_news/ev_ai.parquet"); q = r[r.ai.notna() & r.d1.notna()].sort_values("i").reset_index(drop=True); q["y"] = q.d1 / q.sigma; q["bl"] = q.i // 7200; q["w"] = np.where(q.alert0, 1., (len(r) - r.alert0.sum()) / (~q.alert0).sum())
def stat(x, y, w, bl):
    """Weighted link (side against result in volatility units; ordinary correlation with a rank version of the result), error by 5-day blocks; right-rate and its error."""
    y = st.rankdata(y) / len(y); mx, my = np.average(x, weights=w), np.average(y, weights=w); a, c = x - mx, y - my; sx, sy = np.average(a * a, weights=w) ** .5, np.average(c * c, weights=w) ** .5; z = a * c / sx / sy; v = np.average(z, weights=w); g = pd.DataFrame(dict(b=bl, s=w * (z - v))).groupby("b").s.sum(); return float(v), float((g ** 2).sum() ** .5 / w.sum())
def hit(side, d, w, bl): h = (np.sign(d) == side).astype(float); m = np.average(h, weights=w); g = pd.DataFrame(dict(b=bl, s=w * (h - m))).groupby("b").s.sum(); up = np.average(d > 0, weights=w); s = np.average(side > 0, weights=w); return round(100 * m, 2), round(100 * float((g ** 2).sum() ** .5 / w.sum()), 2), round(100 * (s * up + (1 - s) * (1 - up)), 2), round(100 * max(up, 1 - up), 2)
O = {}
def show(nm, m, c="side", y="y"):
    x = q[m & (q[c] != 0)]; w = x.w.values.astype(float); v, e = stat(x[c].values.astype(float), x[y].values, w, x.bl.values); O[nm] = dict(link=v, se=e, n=len(x), hit=hit(x[c].values, x.d1.values, w, x.bl.values)); print(f"{nm:46s} link {v:+.3f} ({e:.3f}) n {len(x)} right/err/chance/const {O[nm]['hit']}")
al = q.alert0; T = np.ones(len(q), bool)
q["pre"] = q.trend / q.sigma
for c, nm in (("ai", "AI alone"), ("side", "AI + veto"), ("kw", "keyword call, same events")): show(nm + ", same past 24 h (reading check)", T, c, "pre"); show(nm + ", all", T, c); show(nm + ", alerts", al, c)
show("AI important", q.big.astype(bool), "ai"); show("AI where keyword disagrees", (q.ai != q.kw) & (q.kw != 0), "ai")
show("fresh <=60 min", q.age <= 60); show("against last 24 h", np.sign(q.trend) != q.side); show("with last 24 h", np.sign(q.trend) == q.side); show("prob>=.65", q.prob >= .65)
show("against pre-move > .25 day", (q.react.abs() > .25 * q.sigma) & (np.sign(q.react) != q.side)); done = q.side * q.react; show("gates", (q.age <= 60) & (done < .5 * q.mid) & (q.mid >= q.sig_win) & (q.mid >= .8))
for a, z in ((2019, 2023), (2024, 2025)): show(f"AI+veto {a}-{z}", q.made.dt.year.between(a, z))
top = q.groupby("bl").y.apply(lambda s: s.abs().max()).nlargest(10).index; show("AI+veto without the 10 wildest 5-day blocks", ~q.bl.isin(top))
json.dump(b.clean(O), open("/tmp/work/news/n1.json", "w"), indent=1); D_ = q.groupby(q.made.dt.floor("D")).size(); print("days", len(D_)); mv = q.d1.abs(); print("average |24 h move| %", mv.mean(), "needed right rate single trade", 50 + 100 * .2 / 2 / mv.mean()); s = b.rets().btc["2019-11":"2025-02"].std(); rb = b.rets().btc["2015-07-20":].std(); print("needed link T1 h1", res.needed_link(.001, s, 1), res.needed_link(.001, rb, 1), "side-trade", .2 / 100 / s)
P_ = pd.read_csv("/home/user/mint/research/resolve153/teams/news/code/blind_answers.csv").set_index("row").part; z = r.reset_index().merge(P_.rename("part"), left_on="index", right_index=True); pt = z.set_index("i").part; pt = pt[~pt.index.duplicated()]; g3 = (q.i.map(pt) == 3).values; q["w"] = 1.; print("--- unweighted"); show("part 3 only (non-alerts), AI alone", g3, "ai"); show("part 3 only, AI + veto", g3); show("part 3 only, keyword", g3, "kw"); show("non-alerts all, AI alone", (~q.alert0).values, "ai"); show("non-alerts all, AI + veto", (~q.alert0).values)
json.dump(b.clean(O), open("/tmp/work/news/n1.json", "w"), indent=1)
