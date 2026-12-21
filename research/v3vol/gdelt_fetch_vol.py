"""V3-VOL: GDELT DOC 2.0 daily timelines for the volatility study (news attention and tone), development period only
(2017-01-01 .. 2025-06-30). Same queries as Stage 6 (research/intel/stage6/gdelt_fetch.py) plus gold tone.
Gentle: 30 s before each call, 10 min between retries. Cache: data/gdelt_<key>_<mode>.json. Dates are UTC days.
GDELT values for day D are only used from D+1 00:00 UTC onward (see features.py)."""
import os, sys, json, time, subprocess, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + "/data"
sys.path.insert(0, os.path.join(HERE, "..", "intel", "stage6"))
from gdelt_fetch import Q  # noqa: E402  (same pre-specified queries)
WANT = [("gold", "timelinevol"), ("gold", "timelinetone"), ("geo", "timelinevol"), ("cb", "timelinevol"),
        ("infl", "timelinevol"), ("btc_reg", "timelinevol"), ("btc_hack", "timelinevol"),
        ("btc", "timelinevol"), ("btc", "timelinetone")]
YEARS = [(f"{y}0101000000", f"{y}1231235959" if y < 2025 else "20250630235959") for y in range(2017, 2026)]


def call(q, mode, a, b):
    url = "https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode(
        {"query": q + " sourcelang:english", "mode": mode, "format": "json", "startdatetime": a, "enddatetime": b})
    wait = 30
    for k in range(8):
        time.sleep(wait)
        r = subprocess.run(["curl", "-s", "-m", "120", url], capture_output=True, text=True)
        t = r.stdout.strip()
        print(time.strftime("%H:%M:%S"), k, q[:30], a[:4], "ok" if t.startswith("{") else t[:60], flush=True)
        # soft limit ("one every 5 seconds", shared egress) -> short backoff; empty/reset -> long backoff
        wait = 90 if "limit requests" in t else 180
        if t.startswith("{"):
            try:
                d = json.loads(t); tl = d.get("timeline") or []
                if d.get("query_details", {}).get("date_resolution") != "day":
                    return "notdaily"
                return tl[0]["data"] if tl else []
            except Exception:
                pass
    return None


def main():
    for key, mode in WANT:
        fn = f"{D}/gdelt_{key}_{mode}.json"
        if os.path.exists(fn):
            continue
        q, fb = Q[key]
        if q.startswith("theme:") and fb:
            q = fb  # PREREG addendum C: theme queries time out; use the pre-specified keyword fallback
        rows = []
        # theme queries time out over the whole span: go year by year for them (same data, same query)
        whole = None if q.startswith("theme:") else call(q, mode, "20170101000000", "20250630235959")
        if isinstance(whole, list) and whole:
            rows = [(r["date"][:8], r["value"]) for r in whole]
        else:
            for a, b in YEARS:
                x = call(q, mode, a, b)
                if x == [] and fb and a.startswith("2017"):
                    q = fb; x = call(q, mode, a, b)
                if isinstance(x, list):
                    rows += [(r["date"][:8], r["value"]) for r in x]
        json.dump({"query": q, "mode": mode, "rows": rows}, open(fn, "w"))
        print(key, mode, q, len(rows), rows[:1], rows[-1:], flush=True)


if __name__ == "__main__":
    main()
