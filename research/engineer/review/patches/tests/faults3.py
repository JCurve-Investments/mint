from faults import *
E3 = at(2027, 1, 18)
line("M5 REF x1.3 at midnight", lambda v: (lambda w: (off(w, "ref", "refined"), show(w, "ref", "refined")))(play(U, v, E3, coins(at(2027, 1, 12), 1.3, ("coin1h",)))))
def m9(v):
    w = variant(U, v); F = w.program("ref"); r = {}
    for hi in (100.5, 300.):
        a = F.Account(10000.); a.set_up(100., (100., 0.)); a.bitcoin(100., 0., .02, True); a.hour(100., 100., 100., 100., hi, 100., 0., 0.); r[hi] = round(a.value(100.)), a.closed
    return r
line("M9 flat market, short full, one false high x3: value, closings", m9)
def m6(v):
    w = play(U, v, at(2027, 1, 5)); f = f"{w.dir}/{REF}/log/inputs.jsonl"; s = open(f).read().replace('"hash"', '"hush"', 1); open(f, "w").write(s); p = subprocess.run([sys.executable, "-B", f"{w.dir}/{REF}/refined.py", "verify"], capture_output=True, text=True); return p.returncode, "STOP" in p.stdout + p.stderr, p.stderr.strip()[-70:]
line("M6 program breaks off", m6)
def hole6(w): w.faults.append(lambda k, i, x: [r for r in x if r[0] != at(2027, 1, 12, 6).timestamp()] if k == "coin6h" else x)
u = base(at(2027, 1, 16), [hole6]); print("== M4 one empty 6-hour block: last results", last(u, "v1"), last(u, "l2"), "crashes", len([x for x in u.said if x[2] == "CRASH"]), [x[3] for x in u.said if x[2] == "CRASH"][:1], [x[3] for x in u.said if x[2] == "CRASH"][-1:])
for dirty in ("ok", "x2", "text", "null", "gone"):
    for v in ("theirs", "final"):
        w = World(name="chk"); shutil.copytree(U.dir, w.dir, dirs_exist_ok=True); shutil.copy(f"/tmp/eng_revpatch/{v}/{CHK}/daily_check.py", f"{w.dir}/{CHK}/daily_check.py"); f = f"{w.dir}/{V1}/v14/data/gold.json"; z = json.load(open(f)); k = max(z)
        if dirty == "x2": z[k] *= 2
        if dirty == "null": z[k] = None
        json.dump(z, open(f, "w"))
        if dirty == "text": open(f, "w").write("{half")
        if dirty == "gone": os.remove(f)
        e, o = w.run("check", at(2027, 1, 24, 13, 21)); print("  M8", dirty, v, e, [l for l in o.splitlines() if "FWD-V1" in l or "LONG200" in l][:3] if e == "ok" else o[-80:])
