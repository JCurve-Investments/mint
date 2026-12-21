"""LAT-1 FL-1 forward analysis: direct path (collector) vs the live bot's Google News path, plus the
when:7d vs when:1d comparison of the bot's own gold queries (cause b). Interim until the FL-1 verdict rule is met.

python analyse_forward.py <main seen_events.json>
"""
import glob, json, re, sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
OUTLET = {"kitco news": "Kitco News", "kitco newswire": "Kitco News", "reuters": "Reuters", "bloomberg": "Bloomberg",
          "wall street journal": "Wall Street Journal", "cnbc": "CNBC", "world gold council": "World Gold Council"}


def toks(s):
    return set(re.findall(r"[a-z0-9$%.]+", re.sub(r"\s+-\s+[^-]+$", "", (s or "").lower())))


def jac(a, b):
    return len(a & b) / max(1, len(a | b))


def load_direct():
    files = [HERE / "forward/items.jsonl"] + [Path(p) for p in glob.glob(str(HERE / "forward/runs/*/items.jsonl"))]
    rows = [json.loads(l) for f in files if f.exists() for l in open(f)]
    D = pd.DataFrame(rows)
    D = D[~D.initial & D.published.notna()].copy()
    D["published"] = pd.to_datetime(D.published, utc=True, format="ISO8601")
    D["first_seen"] = pd.to_datetime(D.first_seen, utc=True, format="ISO8601")
    D = D.sort_values("first_seen").drop_duplicates(["source", "url"])
    D["delay_min"] = (D.first_seen - D.published).dt.total_seconds() / 60
    D["outlet_n"] = D.get("outlet", pd.Series(index=D.index, dtype=object)).fillna("")
    D.loc[D.source.str.startswith("kitco_") & D.outlet_n.eq(""), "outlet_n"] = "Kitco News"
    D.loc[D.source.eq("wgc"), "outlet_n"] = "World Gold Council"
    D["outlet_n"] = D.outlet_n.str.lower().map(OUTLET).fillna(D.outlet_n)
    return D


LEDGER = ["event_id", "source", "url", "raw_hash", "expected_value", "actual_value", "published", "first_observable",
          "received", "parsed_at", "forecast_frozen_at", "sim_eligible_at", "quote_time_btc", "quote_time_gold"]


def write_ledger(D):
    """Amendment A1 ledger: one row per directly collected item; unavailable fields stay blank and are listed in gaps."""
    L = pd.DataFrame({"event_id": D.key, "source": D.source, "url": D.url, "raw_hash": D.key, "published": D.published,
                      "first_observable": D.published, "received": D.first_seen, "parsed_at": D.first_seen})
    for c in LEDGER:
        if c not in L:
            L[c] = ""
    L["gaps"] = "expected_value;actual_value;forecast_frozen_at;sim_eligible_at;quote_time_btc;quote_time_gold"
    L[LEDGER + ["gaps"]].to_csv(HERE / "forward/event_log.csv", index=False)


def main():
    seen = json.load(open(sys.argv[1]))["events"]
    G = pd.DataFrame([dict(org=s.get("organisation"), title=s.get("title"), published=s["published"], found_at=s["found_at"],
                           event=e["id"]) for e in seen if e["asset"] == "Gold" for s in e.get("sources", [])
                      if "news.google.com" in s.get("link", "") and s.get("published") and s.get("found_at")])
    G["published"] = pd.to_datetime(G.published, utc=True, format="ISO8601"); G["found_at"] = pd.to_datetime(G.found_at, utc=True, format="ISO8601")
    D = load_direct()
    direct = D[~D.source.str.startswith("gnews_")]
    t0 = direct.first_seen.min()
    G = G[G.published >= t0 - pd.Timedelta(hours=1)]
    G["delay_min"] = (G.found_at - G.published).dt.total_seconds() / 60
    m = []
    for _, g in G.iterrows():
        tg = toks(g.title)
        c = direct[(direct.outlet_n == g.org) & ((direct.published - g.published).abs() <= pd.Timedelta(minutes=30))]
        best = max(((jac(tg, toks(t)), i) for i, t in zip(c.index, c.title)), default=(0, None))
        if best[0] >= 0.8:
            d = direct.loc[best[1]]
            m.append(dict(org=g.org, title=g.title, published=g.published, google_delay_min=g.delay_min,
                          direct_delay_min=d.delay_min, direct_source=d.source))
    M = pd.DataFrame(m)
    gn = D[D.source.str.startswith("gnews_")].copy()
    gn["window"] = gn.source.str[-2:]
    fresh = gn[gn.published >= gn.first_seen - pd.Timedelta(hours=24)]
    w = fresh.groupby(["url", "window"]).first_seen.min().unstack()
    res = dict(window_start=str(t0), direct_items=len(direct), direct_by_source=direct.source.value_counts().to_dict(),
               direct_median_delay_min=round(direct.delay_min.median(), 1),
               bot_google_gold_sightings=len(G), matched=len(M),
               matched_median_direct=round(M.direct_delay_min.median(), 1) if len(M) else None,
               matched_median_google=round(M.google_delay_min.median(), 1) if len(M) else None,
               fresh_items_1d=int(w.get("1d", pd.Series(dtype=float)).notna().sum()),
               fresh_items_7d=int(w.get("7d", pd.Series(dtype=float)).notna().sum()),
               fresh_in_1d_not_7d=int((w.get("1d").notna() & w.get("7d").isna()).sum()) if {"1d", "7d"} <= set(w.columns) else None,
               FL1_rule="n_matched >= 30 and direct median <= 15 min and <= 50% of Google median")
    if len(M) >= 30:
        res["FL1_pass"] = bool(res["matched_median_direct"] <= 15 and res["matched_median_direct"] <= 0.5 * res["matched_median_google"])
    write_ledger(D)
    (HERE / "out").mkdir(exist_ok=True)
    M.to_csv(HERE / "out/fl1_matched.csv", index=False)
    json.dump(res, open(HERE / "out/fl1_interim.json", "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
