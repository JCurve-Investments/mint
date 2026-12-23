"""NEWS-1 (PREREG_NEWS1.md). usage: news1.py cards | words | score   (raw headlines stay in data/, not committed)"""
import collections, csv, glob, json, math, os, pickle, re, sys, datetime as dt
import numpy as np
from scipy import stats as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "filter")); U = dt.timezone.utc; T = lambda *a: dt.datetime(*a, tzinfo=U).timestamp(); H, DAY = 3600, 86400
STOP = set("the a an of to in on for and as at is by with from its it that this after over be are has have will says say s new amid into up down bitcoin btc crypto gold price prices".split())
def words(t): return frozenset(w for w in re.findall(r"[a-z]{3,}", t.lower()) if w not in STOP)
MON = r"\b(january|february|march|april|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b\.?"
def mask(t): return re.sub(r"\d[\d,.]*", "#", re.sub(MON, "~", re.sub(r"\s+", " ", t), flags=re.I))[:105]
BT = re.compile(r"\b(bitcoins?|btc|crypto\w*|digital assets?|stablecoins?|tether|usdt|etfs?|sec|fed|federal reserve|powell|inflation|cpi|rate (?:cut|hike)s?|microstrategy|saylor|blackrock|grayscale|coinbase|binance|ftx|miners?|halving|treasury|china|trump|biden)\b", re.I)

def heads(a):
    if a == "btc":
        R = set()
        for f in glob.glob(f"{HERE}/data/cd/*.json"):
            for t, x, s in json.load(open(f)):
                if t and isinstance(x, str) and x: R.add((dt.datetime.fromisoformat(t).replace(tzinfo=U).timestamp(), x.strip(), s))
        return sorted(R)
    O = json.load(open(f"{HERE}/data/gold.json")); R = set()
    for d, x in O:
        for f in ("%d-%m-%Y", "%Y-%m-%d"):
            try: R.add((dt.datetime.strptime(str(d)[:10], f).replace(tzinfo=U).timestamp(), x.strip(), "")); break
            except ValueError: pass
    return sorted(R)

def buys(a):
    q = [s for s in pickle.load(open(f"{HERE}/data/sig.pkl", "rb"))[a] if s["r"] != "mom302h"]; return sorted((s for s in q if a == "gold" or T(2019, 11, 1) <= s["t0"] < T(2025, 1, 1)), key=lambda s: s["t0"])

def pick(a, h, ts, t0, lag):
    """Headlines MINT would have had, as merged stories: [(outlets, last time, title)]"""
    if a == "btc": hi, lo = t0 - lag, t0 - lag - DAY
    else: d = t0 // DAY * DAY; hi, lo = d - DAY + 1, d - 3 * DAY  # days d-3 .. d-1
    w = h[np.searchsorted(ts, lo):np.searchsorted(ts, hi)]; n = len(w); w = [x for x in w if a == "gold" or BT.search(x[1])]; C = []
    for t, x, s in reversed(w):
        k = words(x)
        for c in C:
            if len(k & c[3]) >= .5 * max(1, min(len(k), len(c[3]))) and len(k & c[3]) >= 2: c[0].add(s or x); break
        else: C.append([{s or x}, t, x, k])
    return n, sorted(((len(c[0]), c[1], c[2]) for c in C), reverse=True)

def groups(a):
    g = collections.OrderedDict()
    for s in buys(a): g.setdefault(int(s["t0"] // (12 * H)), []).append(s)
    return g

GOOD = re.compile(r"\b(approv\w+|greenlight\w*|adopts?|adoption|legal tender|buys?|bought|purchas\w+|acquir\w+|invests?|investment|inflows?|launch\w*|accept\w*|partner\w*|integrat\w+|rate cuts?|cuts? rates?|stimulus|easing|dovish|halving|wins?|raises?|fund(?:s|ing)?|strong demand|safe.haven|tensions?|war|crisis|weak(?:er)? dollar|dollar (?:falls?|drops?|slips?|weak\w*)|central banks? (?:buy|add)\w*|imports? (?:rise|jump|surge)\w*|demand (?:rises?|jumps?|surges?|picks? up))\b", re.I)
BAD = re.compile(r"\b(hack\w*|exploit\w*|stolen|ban(?:s|ned)?|crackdown|sues?|lawsuit|charg(?:es|ed)|fraud|bankrupt\w*|collapse\w*|outflows?|liquidat\w+|crash\w*|plung\w+|tumbl\w+|rate hikes?|hawkish|sell.?off|investigat\w+|probe|arrest\w*|reject\w*|delay\w*|weak demand|strong(?:er)? dollar|dollar (?:rises?|gains?|firms?|strength\w*)|imports? (?:fall|drop)\w*|duty|tax)\b", re.I)
TALK = re.compile(r"\b(price analysis|prediction|predicts?|forecast\w*|could|may|might|will|analysts?|why|how|top|here.?s|technical|resistance|support|outlook|opinion|should)\b", re.I)
def rule(S): return sum(n * (bool(GOOD.search(x)) and not BAD.search(x) and not TALK.search(x)) for n, _, x in S[:6]) > sum(n * bool(BAD.search(x)) for n, _, x in S[:6])

def cards():
    kf = f"{HERE}/data/key.json"; K = json.load(open(kf)) if os.path.exists(kf) else {}
    for a in sys.argv[2:]:
        h = heads(a); ts = np.array([x[0] for x in h]); o = []
        for g, b in groups(a).items():
            n, S = pick(a, h, ts, b[0]["t0"], 2 * H); o.append((g, len(b), n, S))
        ok = [x for x in o if len(x[3]) >= (2 if a == "gold" else 3)]; print(a, "headlines", len(h), "buy moments", len(o), "with enough headlines", len(ok), "buys covered", sum(x[1] for x in ok))
        ok = [ok[i] for i in np.random.default_rng(20261223).permutation(len(ok))]; K[a] = [int(x[0]) for x in ok]
        with open(f"{HERE}/data/cards_{a}.txt", "w") as f:
            for i, x in enumerate(ok): f.write(f"{i}| " + " / ".join((f"[{n}] " if n > 1 else "") + mask(t) for n, _, t in x[3][:6]) + "\n")
    json.dump(K, open(kf, "w"))

def wordlist():
    """Reader B's labels, for every delay. No results are read."""
    K = json.load(open(f"{HERE}/data/key.json")); O = {}
    for a in ("btc", "gold"):
        h = heads(a); ts = np.array([x[0] for x in h]); G = groups(a)
        for lag in ((0, 2, 6, 12) if a == "btc" else (2,)): O[f"{a}_{lag}"] = {str(g): bool(rule(pick(a, h, ts, G[g][0]["t0"], lag * H)[1])) for g in K[a]}
        print(a, {k: round(np.mean(list(v.values())), 2) for k, v in O.items() if k.startswith(a)})
    json.dump(O, open(f"{HERE}/out/reader_b.json", "w"))

def score():
    import filter1 as f
    S = f.load(sys.argv[2]); K = json.load(open(f"{HERE}/data/key.json")); B = json.load(open(f"{HERE}/out/reader_b.json")); R = {"tests": [], "late": []}
    PER = {"btc": lambda y: str(max(y, 2020)), "gold": lambda y: "to 2007" if y < 2008 else "2008-11" if y < 2012 else "2012-15" if y < 2016 else "2016 on"}
    for a in ("btc", "gold"):
        q = {(s["rule"] + s["tf"], round(s["t0"])): s for r, tf in f.RULES[a] for s in f.signals(a, r, tf, S)}; A = {}; kn = {}
        for l in open(f"{HERE}/out/reader_a_{a}.txt"):
            for z in l.split():
                i, v = re.match(r"(\d+)([RBP]K?)$", z).groups(); A[str(K[a][int(i)])] = v[0] == "R"; kn[str(K[a][int(i)])] = v.endswith("K")
        G = groups(a); L = [(str(g), q[(s["r"], round(s["t0"]))]) for g in K[a] for s in G[g]]; fd = np.array([not s["good"] for _, s in L], float); res = np.array([s["res"] for _, s in L])
        mo = np.array([dt.datetime.fromtimestamp(s["t0"], U).strftime("%Y%m") for _, s in L]); pe = np.array([PER[a](int(m[:4])) for m in mo]); rd = np.array([g in A for g, _ in L]); nk = rd & np.array([not kn.get(g, False) for g, _ in L]); print(a, "cards read by A", len(A), "of", len(K[a]))
        def one(m, sel=None):
            sel = np.ones(len(m), bool) if sel is None else sel; d, s, t = f.diff(fd[sel], ~m[sel], mo[sel]); return dict(n=int(sel.sum()), real_cause_pct=round(100 * m[sel].mean(), 1), fade_real=round(100 * fd[sel & m].mean(), 1), fade_other=round(100 * fd[sel & ~m].mean(), 1), diff=round(100 * d, 1), lo=round(100 * (d - 1.96 * s), 1), hi=round(100 * (d + 1.96 * s), 1), p=float(st.norm.sf(t)))
        for nm, lab in (("A Claude", A), ("B words", B[f"{a}_2"])):
            m = np.array([lab.get(g, False) for g, _ in L]); al = rd if nm[0] == "A" else np.ones(len(L), bool); r = dict(asset=a, reader=nm) | one(m, al); top = al & (res >= np.quantile(res[al], .9))
            r |= dict(result_kept_pct=round(100 * res[m & al].sum() / res[al].sum(), 1), total_result=round(res[al].sum(), 1), avg_real=round(res[m & al].mean(), 3), avg_other=round(res[~m & al].mean(), 3), big_winners_with_real_cause_pct=round(100 * m[top].mean(), 1),
                      by_period={p: (round(100 * (fd[al & (pe == p) & ~m].mean() - fd[al & (pe == p) & m].mean()), 1) if (al & (pe == p) & m).any() and (al & (pe == p) & ~m).any() else None, int((al & (pe == p)).sum()), int((al & (pe == p) & m).sum())) for p in np.unique(pe)})
            if nm[0] == "A": r["without_recognised"] = one(m, nk)
            R["tests"].append(r)
        own = rd & np.array([s["rule"] + s["tf"] == ("mom301d" if a == "btc" else "sma1d") for _, s in L]); R[f"own_{a}"] = one(np.array([A.get(g, False) for g, _ in L]), own) if own.sum() > 20 else int(own.sum())
        if a == "btc":
            for lag in (0, 2, 6, 12): R["late"].append(dict(hours_late=lag) | one(np.array([B[f"btc_{lag}"][g] for g, _ in L])))
    m = 0
    for i, r in enumerate(sorted(R["tests"], key=lambda r: r["p"])): m = max(m, min(1, r["p"] * (4 - i))); r["holm"] = round(m, 3)
    json.dump(R, open(f"{HERE}/out/news1.json", "w"), indent=1, default=float); print(json.dumps(R, indent=0, default=float))
if __name__ == "__main__": dict(cards=cards, words=wordlist, score=score)[sys.argv[1]]()
