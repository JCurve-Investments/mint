"""LAT-1 Part 1: why is gold detection slow? Reads a seen_events.json (main), writes out/diag_*.csv and prints tables."""
import json, sys
import pandas as pd

FIX = pd.Timestamp("2026-11-17T11:50:23Z")          # commit 9ac0ffaf3: gold_news_every_hours 24 -> 0 in the cloud
src = sys.argv[1] if len(sys.argv) > 1 else "data/seen_events.json"
out = sys.argv[2] if len(sys.argv) > 2 else "research/hybrid/latency/out"
ev = json.load(open(src))["events"]
rows, evrows = [], []
for e in ev:
    fs, er = pd.Timestamp(e["first_seen"]), pd.Timestamp(e["earliest_report"])
    evrows.append(dict(id=e["id"], asset=e["asset"], factor=e.get("factor"), first_seen=fs, earliest_report=er,
                       ev_lag_min=(fs - er).total_seconds() / 60, n_src=len(e.get("sources", []))))
    for s in e.get("sources", []):
        if not s.get("published") or not s.get("found_at"):
            continue
        p, f = pd.Timestamp(s["published"]), pd.Timestamp(s["found_at"])
        link = s.get("link", "")
        path = ("google_news" if "news.google.com" in link else s.get("kind", "?"))
        rows.append(dict(asset=e["asset"], event=e["id"], factor=s.get("factor", e.get("factor")), kind=s.get("kind"),
                         path=path, org=s.get("organisation"), site=s.get("site"), published=p, found_at=f,
                         lag_min=(f - p).total_seconds() / 60, period="after_fix" if f >= FIX else "before_fix",
                         first_in_event=(f == fs)))
S, E = pd.DataFrame(rows), pd.DataFrame(evrows)
S.to_csv(f"{out}/diag_sightings.csv", index=False); E.to_csv(f"{out}/diag_events.csv", index=False)

def q(x):
    return pd.Series(dict(n=len(x), p25=x.quantile(.25), median=x.median(), p75=x.quantile(.75), share_le15=(x <= 15).mean()))

pd.set_option("display.width", 200, "display.max_rows", 200)
print("range of first_seen:", E.first_seen.min(), E.first_seen.max())
print("\n== event lag (first_seen - earliest_report), minutes ==")
print(E.groupby("asset").ev_lag_min.apply(q).unstack().round(1))
E["period"] = (E.first_seen >= FIX).map({True: "after_fix", False: "before_fix"})
print(E.groupby(["asset", "period"]).ev_lag_min.apply(q).unstack().round(1))
print("\n== sighting lag by asset x path x period ==")
print(S.groupby(["asset", "path", "period"]).lag_min.apply(q).unstack().round(1))
print("\n== gold sightings by outlet (after fix) ==")
g = S[(S.asset == "Gold") & (S.period == "after_fix")]
print(g.groupby(["path", "org"]).lag_min.apply(q).unstack().sort_values("n", ascending=False).round(1).head(25))
print("\n== BTC sightings by outlet (after fix) ==")
b = S[(S.asset == "Bitcoin") & (S.period == "after_fix")]
print(b.groupby(["path", "org"]).lag_min.apply(q).unstack().sort_values("n", ascending=False).round(1).head(15))
print("\n== which path made the FIRST sighting of each event (after fix) ==")
f = S[S.first_in_event & (S.period == "after_fix")].drop_duplicates("event")
print(pd.crosstab(f.asset, f.path, margins=True))
print("\n== gold google_news lag by hour of found_at (UTC), after fix ==")
gg = g[g.path == "google_news"]
print(gg.groupby(gg.found_at.dt.hour).lag_min.median().round(0).to_string())
