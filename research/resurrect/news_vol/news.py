"""Reads the private headline archive and writes measures only (no titles). usage: news.py build. Output: E8_RAW/news_vol/{heads,days,stories}.parquet, outside the repository."""
import os, re, sys, warnings; warnings.filterwarnings("ignore")
from collections import defaultdict, Counter
import numpy as np, pandas as pd
RAW = os.environ.get("E8_RAW", "/tmp/e8/raw"); OUT = f"{RAW}/news_vol"; os.makedirs(OUT, exist_ok=True); D = pd.Timedelta(days=1)
rx = lambda s: re.compile(r"\b(" + s + r")\b", re.I)
COMMON = frozenset("bitcoin crypto cryptocurrency price prices market markets blockchain ethereum token tokens digital after with from this that will says over into more than have what amid here their about your coin coins week today first million billion trading exchange could would news".split())
GOOD = rx(r"approv\w+|greenlight\w*|adopts?|adoption|legal tender|buys?|bought|purchas\w+|acquir\w+|invests?|investment|inflows?|launch\w*|accept\w*|partner\w*|integrat\w+|rate cuts?|cuts? rates?|stimulus|easing|dovish|wins?|raises?|record high|all.time high|surg\w+|soar\w*|rall(?:y|ies)")
BAD = rx(r"hack\w*|exploit\w*|stolen|ban(?:s|ned)?|crackdown|sues?|sued|lawsuit|charg(?:es|ed)|fraud|bankrupt\w*|insolven\w*|collapse\w*|outflows?|liquidat\w+|crash\w*|plung\w+|tumbl\w+|slump\w*|rate hikes?|hawkish|sell.?off|investigat\w+|probe|arrest\w*|reject\w*|halt\w*|freez\w+|suspend\w*")
BTC = rx(r"bitcoins?|btc|satoshi|halving|microstrategy|saylor|grayscale|gbtc|el salvador")
WIDE = rx(r"crypto\w*|digital assets?|stablecoins?|tether|usdt|usdc|sec|cftc|fed|federal reserve|fomc|powell|inflation|cpi|rate (?:cut|hike)s?|interest rates?|blackrock|fidelity|coinbase|binance|ftx|kraken|genesis|celsius|terra|luna|silvergate|treasury|china|exchanges?")
IRR = rx(r"price prediction|best (?:crypto|coin|altcoin)s?|presale|casino|airdrop|top \d+|how to|what is|giveaway|sponsored|review|guide|quiz|games?")
FAM = [("failure", rx(r"hack\w*|exploit\w*|stolen|breach\w*|bankrupt\w*|insolven\w*|chapter 11|collapse\w*|(?:halts?|pauses?|suspends?|freezes?|resumes?) (?:\w+ )?withdrawals?|depeg\w*|rug.?pull|contagion")),
       ("etf", rx(r"etfs?|blackrock|fidelity|grayscale|gbtc|microstrategy|saylor|institution\w*|13f|spot bitcoin|futures fund")),
       ("regulation", rx(r"sec|cftc|regulat\w*|lawsuit|sues?|sued|ban(?:s|ned|ning)?|crackdown|charg(?:es|ed)|court|judge|doj|senat\w+|congress|lawmakers?|bill|legislation|mica|licen[cs]e\w*|sanction\w*|tax\w*|illegal|enforcement|settle(?:s|ment)")),
       ("macro", rx(r"fed|federal reserve|fomc|powell|inflation|cpi|jobs report|payrolls?|rate (?:cut|hike)s?|interest rates?|recession|treasury yields?|stimulus|ecb|central banks?|war|banking crisis|svb|debt ceiling")),
       ("adoption", rx(r"adopts?|adoption|accept\w*|legal tender|partner\w*|payments?|integrat\w+|launch\w*|el salvador|visa|mastercard|paypal|tesla|lightning"))]
TALK = rx(r"price analysis|analysis|predict\w*|forecast\w*|could|may|might|analysts?|why|how|technical|resistance|support|outlook|opinion|should|bulls?|bears?|bullish|bearish|traders?|charts?|eyes?|targets?|here.?s")
AHEAD = rx(r"ahead of|set to|expected|scheduled|upcoming|awaits?|awaiting|looms?|preview|deadline")
W = lambda s: frozenset(w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in COMMON)
def heads():
    a = pd.read_parquet("/mnt/project-files/news_test/news_cd.parquet")[["t", "title", "source", "page"]]; b = pd.read_parquet("/mnt/project-files/news_test/news_cd_part2.parquet"); b["t"] = pd.to_datetime(b.t, utc=True, format="mixed"); a["t"] = pd.to_datetime(a.t, utc=True)
    h = pd.concat([a, b]); h["t"] = h.t.dt.tz_localize(None).astype("datetime64[s]"); return h[(h.t >= "2019-10-31") & (h.t < "2024-01-01")].dropna(subset=["title"]).drop_duplicates(["t", "title", "source"]).sort_values("t").reset_index(drop=True)
def releases():
    s = "/home/user/wt/ll06yn/research/timemachine/data/store"; L = []
    for k in ("cpi", "nfp", "fomc"): x = pd.read_csv(f"{s}/e_{k}_release.csv.gz", usecols=["t"]).t; L.append(pd.DataFrame(dict(t=pd.to_datetime(x[x < "2025-07-01"]).dt.tz_localize(None), kind=k)))
    return pd.concat(L).sort_values("t").reset_index(drop=True)
def build():
    h = heads(); T = h.title; hit = lambda r: T.str.contains(r.pattern, flags=re.I, regex=True).values; irr = hit(IRR); h["rel"] = np.where(irr, 0, np.where(hit(BTC), 2, np.where(hit(WIDE), 1, 0)))
    talk = hit(TALK) | T.str.contains(r"\?").values; fam = np.full(len(h), "other", object)
    for n, r in FAM[::-1]: fam[hit(r)] = n
    fam[(fam == "other") & talk] = "commentary"; fam[talk & np.isin(fam, ["adoption", "macro", "etf"])] = "commentary"; h["fam"] = fam; h["good"], h["bad"] = hit(GOOD) & ~hit(BAD), hit(BAD) & ~hit(GOOD)
    rl = releases().t.values.astype("datetime64[s]"); tv = h.t.values; i = np.searchsorted(rl, tv, side="right") - 1; near = (tv - rl[i]) < np.timedelta64(3 * 3600, "s"); h["sched"] = ((h.fam == "macro") & near) | hit(AHEAD)
    ws = [W(x) for x in T]; ts = tv.astype(np.int64); ix = defaultdict(list); best = np.zeros(len(h)); par = np.arange(len(h)); src = h.source.values    # novelty: 1 - best overlap with the last 72 hours
    for k, w in enumerate(ws):
        if len(w) < 2: best[k] = 1; continue
        c = Counter()
        for q in w:
            for j in reversed(ix[q][-600:]):
                if ts[k] - ts[j] > 3 * 86400: break
                c[j] += 1
            ix[q].append(k)
        if c:
            j, n = c.most_common(1)[0]; best[k] = n / len(w)
            if n / len(w) >= .5 and n >= 2: par[k] = par[j]
    h["novelty"] = 1 - best; h["story"] = par; h["fresh"] = h.novelty > .5; first = h.t.values[par]; h["age_h"] = (h.t.values - first) / np.timedelta64(3600, "s")
    e = h[(h.rel > 0) & (h.age_h <= 24)]; s = e.groupby("story").agg(t=("t", "min"), sources=("source", "nunique"), n=("t", "size"), rel=("rel", "max"), good=("good", "mean"), bad=("bad", "mean"), sched=("sched", "first")); s["fam"] = h.fam.values[s.index]
    srt = h[(h.rel > 0) & (h.age_h <= 24)].drop_duplicates(["story", "source"]).sort_values("t").groupby("story").t.nth(1); q = pd.Series(srt.values, h.story.values[srt.index]); s["t2"] = q.reindex(s.index)         # when a second outlet had it
    s = s[s.sources >= 2].reset_index(drop=True); h.drop(columns=["title", "page", "source"]).to_parquet(f"{OUT}/heads.parquet"); s.to_parquet(f"{OUT}/stories.parquet")
    k = (h.t + pd.Timedelta(minutes=10)).dt.floor("D") + D; r = h[h.rel > 0].assign(d=k[h.rel > 0]); g = r.groupby("d"); f = r[r.fresh]; F = f.groupby("d"); d = pd.DataFrame(dict(n=g.size(), fresh=F.size())); d["good"], d["bad"] = F.good.sum(), F.bad.sum()
    for n in [x[0] for x in FAM] + ["commentary"]: d[n] = f[f.fam == n].groupby("d").size()
    s2 = s.dropna(subset=["t2"]); s2 = s2[s2.fam.isin([x[0] for x in FAM])]; d["confirmed"] = s2.groupby((s2.t2 + pd.Timedelta(minutes=10)).dt.floor("D") + D).size(); d = d.asfreq("D").fillna(0); d["contradiction"] = 2 * np.minimum(d.good, d.bad) / (d.good + d.bad).clip(lower=1) * (d.good + d.bad >= 4); d.to_parquet(f"{OUT}/days.parquet")
    print(len(h), h.rel.value_counts().to_dict(), h[h.rel > 0].fam.value_counts().to_dict()); print("fresh", h.fresh.mean(), "sched", h.sched.mean(), "stories", len(s), s.fam.value_counts().to_dict()); y = d.index.year; print(d.groupby(y).median()); print("contradictory >=.8 share by year", (d.contradiction >= .8).groupby(y).mean().to_dict(), "no confirmed story", (d.confirmed == 0).groupby(y).mean().to_dict(), s.sources.describe())
if __name__ == "__main__": globals()[sys.argv[1]]()
