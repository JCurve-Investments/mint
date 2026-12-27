"""Shows the faults on the frozen mix.py and their absence on the mended copy, with the made-up sources of test_mix.py. usage: python3 -B faults.py <folder with mix.py and RULES.md> <mended test_mix.py>"""
import sys, io, contextlib, os
from datetime import date, timedelta
src = open(sys.argv[2]).read(); D = os.path.abspath(sys.argv[1])
src = src.replace("os.path.dirname(os.path.abspath(__file__))", repr(D)).replace("24 * 700", "24 * 1500").replace('if not x: sys.exit(1)', 'if not x: BAD.append(what)').replace("; shutil.rmtree(T)", "")
head, tail = src.split("# ---- added by the reviewer (review/books)\n"); BAD = []
G = dict(__name__="t", __file__=D + "/x.py", BAD=BAD); keep = io.StringIO()
with contextlib.redirect_stdout(keep): exec(head.replace('M.LOG = f"{T}/one/log"; M.CRASHLOG = f"{T}/one/crash"\nfor f, word', 'L_one = 1\nfor f, word') if 0 else head, G)
print("faults in the authors' own tests:", BAD); BAD.clear()
G["sys"] = sys
for part in tail.split("fresh(")[1:]:
    part = "fresh(" + part
    try:
        with contextlib.redirect_stdout(keep): exec(part.split('M.LOG = f"{T}/many/log"; check')[0], G)
    except (SystemExit, AssertionError, AttributeError) as e: print("  ->", part[7:16].split('"')[0], "ends with", type(e).__name__, str(e)[:150])
print("reviewer's checks that fail:", BAD); M, go, rows, fresh = (G[k] for k in ("M", "go", "rows", "fresh"))
try: G["quiet"](M.verify)
except BaseException: pass
# FWD-V1 ends after its 365 days
M.yahoo = G["yahoo"]; M.tests = G["logs"]; fresh("end1"); G["LATE1"][0] = date(2027, 12, 23); line = G["line"]; G["L"].clear(); G["prev"] = "0" * 64; mk = G["mk"]; line(type="run", ok=True, to_minute=mk("2029-12-31T23:59") + 9999)
M.time.sleep = lambda s: None; o = go(date(2028, 1, 5)); print("run on 5 January 2028:", o.strip().replace("\n", " | ")); o = go(date(2029, 1, 2)); R = [r for r in rows() if r["book"] == "Best MINT"]; print("run on 2 January 2029:", o.strip().replace("\n", " | ")); print("days", len(R), "with a remark", sum(bool(r["note"]) for r in R)); print("look after 24 months:", G["quiet"](M.look).strip().split("\n")[0][:150])
# FWD-LONG200 ends after its 1,095 days
real = G["logs"]; M.tests = lambda T_: (real(T_)[0], [r for r in real(T_)[1] if r["day"] <= "2029-12-22"]); o = go(date(2030, 1, 20)); print("run on 20 January 2030, FWD-LONG200 over since 22 December 2029:", o.strip().replace("\n", " | "))
try: G["quiet"](M.look); m = max(x for x in M.LOOK if x <= 35); print("the look made then uses", m, "months; the third is never reached")
except SystemExit as e: print(e)
