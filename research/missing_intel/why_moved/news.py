#!/usr/bin/env python3
"""MI-1 Track C: deterministic, rule-based headline features at the decision moment (window end). No LLM, no returns.
A story = titles sharing >= 2 informative tokens covering >= 40% of the shorter title. Price reports are dropped first."""
import os, re, sys
import numpy as np, pandas as pd
WM = os.environ.get("WM", "/tmp/mi1/why_moved"); H = pd.Timedelta("1h")
PRICE = re.compile(r"\b(prices?|analy(sis|st|sts|ze[sd]?)|predict\w*|forecasts?|rall(y|ies|ied)|surg\w+|soar\w*|plung\w+|plummet\w*|dump\w*|pump\w*|crash\w*|"
    r"drops?|dropp\w+|falls?|falling|fell|declin\w+|slump\w*|slid\w*|tumbl\w+|dips?|jump\w*|spik\w+|rebound\w*|recover\w*|breakout|break(s|ing)? (above|below|out)|"
    r"resistance|support level|bull(s|ish|run)?|bear(s|ish)?|technical|chart\w*|rsi|macd|moving average|all-time high|ath|liquidat\w+|whales?|traders?|"
    r"levels?|targets?|outlook|momentum|gains?|loss(es)?|sell-?off|sinks?|climb\w*|hits? \$|above \$|below \$|market (wrap|update|watch|cap)|sentiment|"
    r"fear and greed|on-chain|top \d+|best|how to|what is|why|guide|review|casino|presale|airdrop|sponsored|here'?s|could|will|may|might)\b|\$\d+[\d,.]*k?\b.*\b(bitcoin|btc)\b", re.I)
REL = re.compile(r"\b(bitcoin|btc|crypto\w*|etfs?|sec|cftc|fed|fomc|powell|binance|coinbase|tether|usdt|usdc|ftx|blackrock|grayscale|mt\.? ?gox|"
    r"tesla|microstrategy|china|treasury|regulat\w+|stablecoins?|exchange|tariffs?|trump|inflation|cpi|war|ukraine|israel|iran|bank\w*)\b", re.I)
REG = re.compile(r"\b(sec|cftc|doj|fbi|irs|fca|esma|mica|regulat\w+|ban(s|ned|ning)?|law(suit|maker\w*|s)?|legal\w*|illegal|sue[sd]?|court|judge|charge[sd]?|"
    r"congress|senat\w+|bill|sanction\w*|license\w*|treasury|probe|investigat\w+|settle\w*|approv\w+|etfs?|legislat\w+|tax\w*|crackdown|indict\w*|subpoena\w*|wells notice)\b", re.I)
STOP = set("the a an of to in on for and or as is are be by with from at its it this that after over into amid up down new says said say has have had not no more than "
    "bitcoin btc crypto cryptocurrency cryptocurrencies cryptos blockchain market markets digital asset assets token tokens coin coins ethereum eth news report reports reveals "
    "2020 2021 2022 2023 2024 2025 day week month year first launch launches announces us million billion trading exchange usd time back now about out".split())
tok = lambda s: frozenset(w for w in re.findall(r"[a-z0-9']+", str(s).lower()) if w not in STOP and len(w) > 1 and not w.isdigit())
def similar(a, b):
    k = len(a & b); return k >= 2 and k >= 0.4 * min(len(a), len(b))

def features(events):
    n = pd.read_parquet(f"{WM}/news_cd.parquet"); n = n[n.title.notna()].reset_index(drop=True)
    n["ok"] = ~n.title.str.contains(PRICE) & n.title.str.contains(REL); n["tok"] = [tok(x) for x in n.title]
    ts = n.t.values; pages = set(n.page); out = []
    for t in events.index:
        a, b, z = (np.searchsorted(ts, np.datetime64((t + d).tz_localize(None))) for d in (-24 * H, -H, H))
        cov = z < len(n) and a > 0 and all(p in pages for p in range(n.page[a - 1], n.page[min(z, len(n) - 1)] + 1)) and n.page[min(z, len(n)-1)] - n.page[a-1] < 60
        w = n.iloc[b:z]; w = w[w.ok]; pre = n.iloc[a:b]; best = None
        for tk in w.tok:
            m = [similar(tk, x) for x in w.tok]; src = w.source[m].nunique()
            if src >= 2 and (best is None or src > best[0]):
                prior = [similar(tk, x) for x in pre.tok]; best = (src, pre.source[prior].nunique(), w.title[m].tolist())
        out.append(dict(t=t, covered=bool(cov), n_win=z - b, n_ok=len(w), src=best[0] if best else 0, prior=best[1] if best else 0,
                        reg=bool(best and np.mean([bool(REG.search(x)) for x in best[2]]) >= 0.5), title=best[2][0] if best else ""))
    return pd.DataFrame(out).set_index("t")

if __name__ == "__main__":
    e = pd.read_parquet(f"{WM}/ev_btc.parquet"); f = features(e[e.index < "2025-01-25"]); c = f[f.covered]
    print("covered", len(c), "of", len(f)); print(c.groupby(c.index.year).agg(n=("src", "size"), win=("n_win", "median"), story=("src", lambda x: (x >= 2).mean()), rep=("prior", lambda x: (x >= 1).sum())).to_string())
    pd.set_option("display.width", 220); print(c[c.src >= 2][["src", "prior", "reg", "title"]].to_string(max_colwidth=130))
