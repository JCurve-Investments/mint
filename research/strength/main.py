"""Confirmatory tests 1 to 4 and the cost ladder."""
from core import *
sys.path.insert(0, f"{HERE}/../resolve153"); import res
T = json.load(open(f"{OUT}/turnover.json"))["used"]; R = jkp(); O = {}
def net(P, level, per=12): return P - pd.Series({c: yearly_cost(c, level, T) / per for c in P})
cnt = R.notna().sum(); NEW = [c for c in R if c not in USED and cnt[c] >= 120]; same = [c for c in R if c in USED]; O["new_countries"] = NEW; O["turnover_units_a_year"] = T; O["yearly_cost_pct"] = {l: {c: 100 * yearly_cost(c, l, T) for c in ("usa", "gbr", "jpn", "hkg", "ind", "tha")} for l in COSTS}
def pack(x): return dict(all_years=boot_sr(x), to_2014=boot_sr(x[:"2014"]), from_2015=boot_sr(x["2015":]), from_jul_2020=boot_sr(x["2020-07":]), first=str(x.index[0])[:7])
for l in COSTS:
    N = net(R, l); O[l] = dict(same=pack(book(N[same], SAME)), new=pack(book(N[NEW])), shortable=pack(book(N[SHORTABLE])), usa=pack(book(N[["usa"]])), shortable_no_usa=pack(book(N[[c for c in SHORTABLE if c != "usa"]])))
O["same_sign"] = {l: dict(positive=int((net(R, l)[same].T.groupby(lambda c: next(g for g, v in SAME.items() if c in v)).mean().T.mean() > 0).sum()), of=17, new_positive=int((net(R, l)[NEW].mean() > 0).sum()), new_of=len(NEW)) for l in COSTS}
# money beside MINT: daily returns, weights from past months only
D = daily()[SHORTABLE]["2010":]
def dbook(level): return daily_book(D - pd.Series({c: yearly_cost(c, level, T) / 252 for c in D}), D)[0]
def cal(x): x = x.copy(); x.index = pd.DatetimeIndex(x.index).normalize(); x = x.groupby(level=0).sum(); return x.reindex(pd.date_range(x.index[0], END - pd.Timedelta(days=1))).fillna(0)
B = {l: cal(dbook(l)) for l in COSTS}; J = {}
for l, l2 in (("light", "base"), ("base", "heavy"), ("heavy", "heavy")):
    j = res.judge(B["none"], B[l], B[l2], late=B[l].shift(1).fillna(0)); a = j.pop("account"); J[l] = j; M = res.b.mint()["best"][a.index]; J[l]["since_jul_2020"] = res.b.gain(M["2020-07":], a["2020-07":]); J[l]["2020_to_2025"] = res.b.gain(M["2020":], a["2020":])
    pd.DataFrame(dict(account=a, mint=M, book=B[l].reindex(a.index))).to_parquet(f"{RAW}/strength_{l}.parquet")
O["money"] = J; O["confirmatory"] = {k: v for k, v in zip(("1 same groups", "2 new countries", "3 same since 2015", "4 beside MINT"), [O["base"]["same"]["all_years"]["p"], O["base"]["new"]["all_years"]["p"], O["base"]["same"]["from_2015"]["p"], J["base"]["p"]])}; O["holm"] = holm(list(O["confirmatory"].values())); save("main", O)
f = lambda r: f"{r['sr']:.2f} ({r['se']:.2f})"
print("cost", O["yearly_cost_pct"]["base"], "new", len(NEW), NEW)
for l in COSTS: print(l, {k: tuple(f(v[q]) for q in ("all_years", "to_2014", "from_2015", "from_jul_2020")) for k, v in O[l].items()}, O["same_sign"][l])
for l, j in J.items(): print(l, {k: j[k] for k in ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "gross_pp", "capital_share", "sharpe_mint", "sharpe_new", "worst_fall_mint", "worst_fall_new", "link_with_mint", "by_year", "own", "since_jul_2020", "2020_to_2025", "window")})
print(O["confirmatory"], O["holm"])
