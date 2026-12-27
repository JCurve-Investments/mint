"""Writes forward_mix.patch: the reviewer's edits to ../../forward_mix (mix.py, RULES.md, RUNBOOK.md), made on a scratch copy. usage: python3 make_patch.py <scratch folder>"""
import os, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); SRC = f"{H}/../../../forward_mix"; W = sys.argv[1]
for x in "ab": shutil.rmtree(f"{W}/{x}", ignore_errors=True); os.makedirs(f"{W}/{x}/research/grand3/forward_mix"); [shutil.copy(f"{SRC}/{f}", f"{W}/{x}/research/grand3/forward_mix/{f}") for f in ("mix.py", "RULES.md", "RUNBOOK.md", "test_mix.py")]
D = f"{W}/b/research/grand3/forward_mix"
def edit(f, pairs):
    s = open(f"{D}/{f}").read()
    for a, b in pairs: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(f"{D}/{f}", "w").write(s)
edit("mix.py", [
 # 1 planned end of FWD-V1, and what counts as a remark
 ('import calendar, csv, glob, hashlib, io, json', 'import calendar, csv, glob, hashlib, http.client, io, json'),
 ('ENTER = .10; GIVEUP = 7\n', 'ENTER = .10; GIVEUP = 7; V1_END = "2027-12-22"      # last of FWD-V1\'s 365 days\n'),
 ('''        elif (today - D(s)).days > GIVEUP: K.add(''', '''        elif (today - D(s)).days > GIVEUP or s > V1_END or K.ex("v1", D(s) - ONE).get("from"): K.add('''),
 ('''            if x.get("from"): note.append(f"{n} silent: {x['from']}")''', '''            if x.get("from"): note.append(f"{n} {'over' if s > V1_END else 'silent'}: {x['from']}")'''),
 ('''def marks(R):''', '''def counted(r):
    """a remark that counts toward the 5%: not the same rule read from FWD-LONG200, not a silent crash record (booked as zero, never in favour of CORE or GROWTH)"""
    return any(x and not x.endswith("the same rule in FWD-LONG200") and x != "no crash record" for x in r["note"].split("; "))
def marks(R):'''),
 ('n = sum(bool(r["note"]) for r in T); print(f"days with a remark: {n}"', 'n = sum(map(counted, T)); print(f"days with a remark: {sum(bool(r[\'note\']) for r in T)}, of these counted: {n}"'),
 # 2 the crash record ends or goes silent
 ('''        elif not to or (today - d).days > GIVEUP: K.add("crashto", d, "", 0)''', '''        elif not to or (today - d).days > GIVEUP or K.num("crashto", d - ONE) == 0: K.add("crashto", d, "", 0)'''),
 ('''only whole blocks: an order counts with the share of $100 really tradable 5 seconds late, at .40 / .60% fees"""\n''', '''only whole blocks: an order counts with the share of $100 really tradable 5 seconds late, at .40 / .60% fees"""\n    if not os.path.isdir(CRASHLOG): raise Halt("STOP: the folder of the crash record is not in this copy")\n'''),
 # 3 decisions that arrive after their day was written
 ('def from_logs(K, today):', 'def from_logs(K, today, done=START - ONE):'),
 ('''    for T, R in ((V1, dec1), (L2, dec2)):
        for r in R:
''', '''    for T, R in ((V1, dec1), (L2, dec2)):
        for r in R:
            if done >= START and r["decision_utc"][:10] <= str(done): continue      # known only after its day was written: written rows never change
'''),
 ('lambda: from_logs(K, today),', 'lambda: from_logs(K, today, done),'),
 # 4 half days in New York
 ('def expiry(d):', '''def half(d):
    """New York closes at 13:00: the day after Thanksgiving, 24 December, 3 July"""
    return nyse(d) and (d.month == 11 and d.weekday() == 4 and not nyse(d - ONE) or (d.month, d.day) in ((12, 24), (7, 3)))
def expiry(d):'''),
 ('step15(fb, p15, K.num("ny", d, "16"), live)', 'step15(fb, p15, K.num("ny", d, "16"), live and not half(d))      # on a half day the funds close before 15:00: no new size'),
 # 5 late payouts, late splits
 ('''        try: X = yahoo(y, a, today - ONE)
''', '''        try: X = yahoo(y, max(a - timedelta(20), START) if y != "BTC=F" else a, today - ONE)
'''),
 ('''                if d in X: K.add("px", d, y, float(X[d][0]), **({"div": X[d][1]} if X[d][1] else {}), **({"split": X[d][2]} if X[d][2] != 1 else {}))
''', '''                if d in X:
                    c, div, sp = X[d]; old = next((v for v in (K.num("px", d - i * ONE, y) for i in range(1, 30)) if v), None); late = []
                    if y in FUNDS and old and not .6 < c * sp / old < 1.6 and (today - d).days <= 5: said.append(f"{y} on {d} moved over 40% and the source names no split: waits"); break
                    for q in sorted(X):                                     # payouts the source named only after their day was saved: booked now, once
                        if y in FUNDS and q < d and X[q][1] and K.has("px", q, y) and not K.ex("px", q, y).get("div") and not any(str(q) in K.ex("px", z, y).get("late", []) for z in X): late.append(str(q)); div += X[q][1] / math.prod(X[z][2] for z in X if q < z <= d)
                    K.add("px", d, y, float(c), **({"div": div} if div else {}), **({"split": sp} if sp != 1 else {}), **({"late": late} if late else {}))
'''),
 ('''            if len(open_) < len(FUNDS): note.append(''', '''            for y in FUNDS:
                if K.ex("px", d, y).get("late"): note.append(f"payout of {y} from {', '.join(K.ex('px', d, y)['late'])} booked late")
            if len(open_) < len(FUNDS): note.append('''),
 # 6 breaking off is never silent
 ('    except (OSError, ValueError, KeyError, TypeError) as x: raise Late(f"Yahoo: {type(x).__name__}")', '    except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException) as x: raise Late(f"Yahoo: {type(x).__name__}")'),
 ('        except (OSError, ValueError) as e:\n            if i == 3', '        except (OSError, ValueError, http.client.HTTPException) as e:\n            if i == 3'),
 ('    sys.exit(C[sys.argv[1]]())', '    try: sys.exit(C[sys.argv[1]]())\n    except Exception as e: sys.exit(f"STOP: the program broke off, {type(e).__name__}: {e}")'),
 # 7 marks are told once
 ('    for b, w, m in marks(R): print(', '    told = {(b, m) for b, w, m in marks(R[:len(O)])}\n    for b, w, m in marks(R):\n        if (b, m) not in told: print('),
 # 8 the look checks the record first and gives no verdict when there is none
 ('''    T = [r for r in O if r["book"] == "Best MINT"]; bad = sum(bool(r["note"]) for r in T)
    if n <''', '''    if n <'''),
 ('''    m = max(x for x in LOOK if x <= n)
    if bad > max(3, .05 * len(T)): print(f"NO VERDICT: {bad} of {len(T)} days carry a remark, more than 5%")
''', '''    verify(); m = max(x for x in LOOK if x <= n); T = [r for r in O if r["book"] == "Best MINT" and (int(r["day"][:4]) - START.year) * 12 + int(r["day"][5:7]) - START.month < m]; bad = sum(map(counted, T))
    if bad > max(3, .05 * len(T)): return print(f"NO VERDICT: {bad} of {len(T)} days carry a remark that counts, more than 5%")
'''),
])
edit("RULES.md", [
 ('half while this book is over 15% under its best, at most 85%. Changed only', 'half while this book is over 15% under its best, at most 85%. On the three half days of the New York market no size is changed, because the funds close before 15:00. Changed only'),
 ('- If FWD-V1 is silent for a week or ends (its limit is 365 days), the same rule\'s account inside FWD-LONG200 takes over, said in the row. If the crash record is silent for a week, those days earn zero and late sales count on the next day.\n- More than 5% of days with a remark: no verdict.',
  '- If FWD-V1 is silent for a week, or after its 365 days (22 December 2027), the same rule\'s account inside FWD-LONG200 takes over, said in the row; from then on without a new wait, until FWD-V1 has days again. If the crash record is silent for a week or has ended, those days earn zero, again without a new wait, and late sales count on the next day.\n- **FWD-LONG200 has no substitute.** Its own test ends on 22 December 2029, nine days before the 36th month here is full. Its program must be run until 1 January 2030, whatever its own verdict; its rows after that verdict are only read here. If it stops, this record stops.\n- A payout that Yahoo names only after its day was saved is booked with the next close and said in the row. A close more than 40% away from the last one without a split waits up to five days for the split.\n- More than 5% of days with a remark: no verdict. Two remarks do not count, because they cannot favour CORE or GROWTH: the same rule read from FWD-LONG200, and a silent crash record booked as zero.'),
])
edit("RUNBOOK.md", [('**Exit words' if False else 'Exit words: STOP = something was altered, change nothing and tell AP.', 'Exit words: STOP = something was altered or the program broke off, change nothing and tell AP. Do not switch off the tasks of FWD-LONG200 or of the record job when their own tests end: this record needs FWD-LONG200 until 1 January 2030.')])
edit("test_mix.py", [
 ('R[-1]["day"] == "2027-02-04" and "silent" in R[-1]["note"])', 'R[-1]["day"] == "2027-02-11" and "silent" in R[-1]["note"] and not any(map(M.counted, R)))'),
 ('M.LOG = f"{T}/many/log"; check("the report prints"', open(f"{H}/new_tests.txt").read() + 'M.LOG = f"{T}/many/log"; check("the report prints"'),
])
p = subprocess.run(["diff", "-u", "-r", "a", "b"], cwd=W, capture_output=True, text=True).stdout; open(f"{H}/../forward_mix.patch", "w").write("\n".join(l.split("\t")[0] if l.startswith(("--- ", "+++ ")) else l for l in p.split("\n") if not l.startswith("diff "))); print(len(p.splitlines()), "lines")
