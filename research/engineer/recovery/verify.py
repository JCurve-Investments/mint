"""Second check, written apart from build.py: reads each named commit straight from git and compares it field by field.
Usage: verify.py <full clone> <recovered_results.json> <seen_events.json of today>"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime as D
clone, ev, today = sys.argv[1:]
rows = json.load(open(ev))["results"]; today = {e["id"]: e for e in json.load(open(today))["events"]}
def git(*a): return subprocess.run(["git", "-C", clone, *a], capture_output=True, text=True, check=True).stdout
need = {r["source"]["commit"] for r in rows} | {r[k]["commit"] for r in rows for k in ("first_saved", "forecast_first_saved") if k in r}
wanted = {r["id"] for r in rows}
def one(c): return c, (int(git("show", "-s", "--format=%ct", c)), {e["id"]: e for e in json.loads(git("show", f"{c}:data/seen_events.json"))["events"] if e["id"] in wanted})
with ThreadPoolExecutor(4) as p: V = dict(p.map(one, need))
t = lambda s: D.fromisoformat(s).timestamp(); bad = []; lag = []; fl = []; age = []
for r in rows:
    i = r["id"]; ct, evs = V[r["source"]["commit"]]; s, n = evs[i], today[i]
    age.append((ct - t(r["first_seen"])) / 86400)
    ok = [s["outcome"]["result"] == r["result"], s["prediction"]["forecast"] == n["prediction"]["forecast"], s["first_seen"] == n["first_seen"] == r["first_seen"],
          s["prediction"]["direction"] == n["prediction"]["direction"] == r["direction"], r["result"]["final"] is True, ct < t(r["first_seen"]) + 30 * 86400,
          r["made_after_event"] == ("made after the event" in (n["prediction"]["forecast"].get("note") or ""))]
    if "first_saved" in r:
        bt, b = V[r["first_saved"]["commit"]]; ft, f = V[r["forecast_first_saved"]["commit"]]
        ok += [b[i]["first_seen"] == r["first_seen"], f[i]["prediction"]["forecast"] == n["prediction"]["forecast"], not ((f[i].get("outcome") or {}).get("result") or {}).get("final") or r["made_after_event"]]
        lag.append(bt - t(r["first_seen"])); fl.append(ft - t(r["forecast_made"]))
    if not all(ok): bad.append((i, ok))
print(len(rows), "records,", len(wanted), "different ids,", len(need), "commits read, problems:", bad)
print("first saved after first seen, seconds: %.0f to %.0f" % (min(lag), max(lag)), "| forecast saved after made: %.0f to %.0f" % (min(fl), max(fl)), "| age of source, days: %.1f to %.1f" % (min(age), max(age)))
