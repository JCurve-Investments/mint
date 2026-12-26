import sys, re
v = sys.argv[1]; f = f"/tmp/eng_revpatch/{v}/vfmj4x/research/grand3/forward_mix/test_mix.py" if v != "frozen" else "/tmp/fw/vfmj4x/research/grand3/forward_mix/test_mix.py"
s = open(f).read().splitlines(); i = next(k for k, l in enumerate(s) if l.startswith("H27")); src = "\n".join(s[:i]).replace("24 * 700", "24 * 800"); __file__ = f; exec(src)
fresh("year"); d = date(2027, 1, 30)
while d < date(2028, 1, 3): go(d); d += timedelta(17)
o = go(date(2028, 1, 3)); L1 = quiet(M.look); quiet(M.verify); L2 = quiet(M.look); go(date(2028, 1, 20)); L3 = quiet(M.look); import hashlib
print(v, o[:60], "| look twice and later the same:", *[L1.splitlines()[1:] == z.splitlines()[1:] for z in (L2, L3)], hashlib.sha256((L1 + repr(bare(rows()))).encode()).hexdigest()[:12])
P_ = M.tests; miss = {str(date(2027, 1, 5) + timedelta(15 * i)) for i in range(22)} | {"none"}
M.tests = lambda T_: (lambda a, b: ([r for r in a if not (T_ is M.V1 and r["decision_utc"][:10] in miss and r["book"] == "btc 12")], b))(*P_(T_))
fresh("missed"); go(date(2028, 1, 3)); print("   FWD-V1 misses 22 noon decisions in the year:", quiet(M.look).splitlines()[1][:110]); shutil.rmtree(T)
