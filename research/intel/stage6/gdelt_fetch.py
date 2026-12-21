"""Stage 6: fetch GDELT DOC 2.0 daily timelines (volume intensity = % of monitored articles, and average tone) for a small
PRE-SPECIFIED set of English-language queries, 2017-01-01 .. 2025-06-30 (development period only), one call per year per
query per mode. Gentle: >= 20 s between calls, then 10 min between retries (up to 10 tries), retries with backoff on rate-limit text / resets. Cache: data/gdelt_<key>_<mode>.json
Gaps are recorded in data/gdelt_gaps.json. Dates in GDELT are UTC days."""
import os, json, time, subprocess, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + "/data"
Q = {  # key -> (query, fallback if the theme query returns nothing)
    "btc": ("bitcoin", None),
    "btc_reg": ("(bitcoin OR cryptocurrency) (regulation OR SEC OR ban)", None),
    "btc_etf": ('"bitcoin etf"', None),
    "btc_hack": ("(bitcoin OR cryptocurrency) (hack OR hacked OR exploit)", None),
    "gold": ('("gold price" OR "gold prices")', None),
    "geo": ("theme:ARMEDCONFLICT", "(war OR invasion OR airstrike OR missile)"),
    "cb": ("theme:ECON_CENTRALBANK", '"central bank"'),
    "infl": ("theme:ECON_INFLATION", "inflation"),
}
MODES = ("timelinevol", "timelinetone")
YEARS = [(f"{y}0101000000", f"{y}1231235959" if y < 2025 else "20250630235959") for y in range(2017, 2026)]

def call(q, mode, a, b):
    url = "https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode(
        {"query": q + " sourcelang:english", "mode": mode, "format": "json", "startdatetime": a, "enddatetime": b})
    for k in range(10):
        time.sleep(30 if k == 0 else 600)
        r = subprocess.run(["curl", "-s", "-m", "120", url], capture_output=True, text=True)
        t = r.stdout.strip()
        print(time.strftime("%H:%M:%S"), "attempt", k, q[:30], a[:4], "ok" if t.startswith("{") else ("429" if "limit" in t.lower() or "leetaru" in t else f"rc{r.returncode} len{len(t)}"), flush=True)
        if t.startswith("{"):
            try:
                d = json.loads(t); tl = d.get("timeline") or []
                if d.get("query_details", {}).get("date_resolution") != "day": return "notdaily"
                return tl[0]["data"] if tl else []
            except Exception:
                pass
    return None

def main():
    gaps = {}
    # Order by need (API was rate-limiting hard): volumes first, gold-side first; only the bitcoin tone is used by any test.
    order = ["geo", "gold", "cb", "infl", "btc", "btc_reg", "btc_etf", "btc_hack"]
    for key in order:
        q, fb = Q[key]
        for mode in (MODES if key == "btc" else MODES[:1]):
            fn = f"{D}/gdelt_{key}_{mode}.json"
            if os.path.exists(fn): continue
            used, rows = q, []
            vf = f"{D}/gdelt_{key}_{MODES[0]}.json"
            if mode != MODES[0] and os.path.exists(vf): used = json.load(open(vf))["query"]   # tone uses the same query as volume
            whole = call(used, mode, "20170101000000", "20250630235959")      # one call for the whole span if it stays daily
            if isinstance(whole, list) and whole:
                rows = [(r["date"][:8], r["value"]) for r in whole]
                json.dump({"query": used, "mode": mode, "rows": rows}, open(fn, "w")); print(key, mode, used, len(rows), "whole", flush=True)
                continue
            for a, b in YEARS:
                x = call(used, mode, a, b)
                if x == "notdaily": x = None
                if x == [] and fb and used == q and a.startswith("2017") and mode == MODES[0]:
                    used = fb; x = call(used, mode, a, b)      # pre-registered fallback when a theme query is empty
                if not x: gaps.setdefault(f"{key}_{mode}", []).append(a[:4]); continue
                rows += [(r["date"][:8], r["value"]) for r in x]
            json.dump({"query": used, "mode": mode, "rows": rows}, open(fn, "w"))
            print(key, mode, used, len(rows), flush=True)
    json.dump(gaps, open(D + "/gdelt_gaps.json", "w"), indent=1); print("gaps", gaps)

if __name__ == "__main__":
    main()
