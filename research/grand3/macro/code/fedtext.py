"""Fetch the Fed statements once and keep the plain text outside the repository."""
import pit, re, html, os, subprocess, time
from clues import L, D
os.makedirs(D + "fed", exist_ok=True); s = pit.load(L + "fed_fomc.parquet"); s = s[s.series_id == "fed.fomc_statement"]; bad = 0
for u, t in zip(s.source_url, s.release_time_utc):
    f = D + f"fed/{t:%Y%m%d%H%M}.txt"
    if os.path.exists(f) or not u.startswith("https://www.federalreserve.gov/"): continue
    r = subprocess.run(["curl", "-s", "-m", "30", "--http1.1", u], capture_output=True).stdout.decode("utf8", "ignore"); x = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", r))); x = re.sub(r"\s+", " ", x); m = re.search(r"(For immediate release|For release at)(.*?)(Voting for|Statement Regarding|Last Update|Home \|)", x); x = m.group(2) if m else x
    if len(x) < 200 or len(x) > 30000: bad += 1; continue
    open(f, "w").write(x); time.sleep(.15)
print(len(os.listdir(D + "fed")), "bad", bad); f = sorted(os.listdir(D + "fed")); print([len(open(D + "fed/" + k).read()) for k in f][::12]); print(open(D + "fed/" + f[100]).read()[:300])
