from plant import *
S = "2027-01-10"; NEXT = at(2027, 1, 11, 12, 55); D_, Y_ = f"{V1}/v14/log/decisions.csv", f"{V1}/v14/log/daily.csv"
def lines(s): return s.splitlines(True)

@pytest.mark.parametrize("what", ["missing", "duplicate", "edited", "half line", "reordered", "column"])
@pytest.mark.parametrize("f", [D_, Y_])
def test_U01_to_U07_a_damaged_upstream_log_stops_both(base, case, what, f):
    w = case(S, S); L = lambda s: lines(s)
    g = {"missing": lambda s: "".join(L(s)[:8] + L(s)[9:]), "duplicate": lambda s: "".join(L(s)[:9] + L(s)[8:]), "edited": lambda s: "".join(L(s)[:8] + [L(s)[8].replace("2026-12", "2026-11", 1).replace("2027-01", "2027-02", 1)] + L(s)[9:]), "half line": lambda s: s[:-25],
         "reordered": lambda s: "".join(L(s)[:8] + [L(s)[9], L(s)[8]] + L(s)[10:]), "column": lambda s: "".join(x.rstrip("\r\n") + (",new" if i == 0 else ",1") + "\r\n" for i, x in enumerate(L(s)))}[what]
    edit(w, f, g)
    for k in ("ref", "mix"): n = w.rows(k); e, o = w.run(k, NEXT); assert e in ("STOP", "CRASH") and w.rows(k) == n, (k, e, o)
    if what != "column": assert w.run("v1", NEXT)[0] == "STOP"

def test_U02_rows_cut_off_at_the_end(base, case):
    """the chain of what is left is right. Days that were read are missed at once; a cut decision log is seen by the outside check"""
    w = case(S, S); w.outside(NEXT - DAY); edit(w, Y_, lambda s: "".join(lines(s)[:-3])); assert w.run("ref", NEXT)[0] == "STOP" and w.run("mix", NEXT)[0] == "STOP"
    w = case(S, S); w.outside(NEXT - DAY); edit(w, D_, lambda s: "".join(lines(s)[:-12])); assert any("Logged rows" in x for x in w.outside(NEXT))

@present("M8")
def test_U09_a_changed_price_file_is_seen_by_the_outside_check(case):
    """gold.json and btc_6h.json carry no chain, REF reads gold's closes from there"""
    w = case(S, S); w.outside(NEXT - DAY); edit(w, f"{V1}/v14/data/gold.json", lambda s: json.dumps({k: v * (3 if k == max(json.loads(s)) else 1) for k, v in json.loads(s).items()})); assert any("price" in x or "Logged" in x for x in w.outside(NEXT.replace(hour=13)))

def test_U11_silent_test_is_replaced_after_a_week(case):
    w = case(S, "2027-01-20", skip=lambda k, t: k == "v1", outside=True); n = w.notes("ref", "refined"); assert case.last(w, "ref") == "2027-01-19" and "FWD-LONG200" in n["2027-01-12"] and "silent" in w.notes("mix", "CORE")["2027-01-12"] and any("FWD-V1" in x for x in w.alarm)
    M = w.program("mix"); assert not any(map(M.counted, w.rows("mix")))

@present("M3")
def test_U10_a_test_whose_branch_is_gone_is_replaced_too(case):
    """after December 2027 FWD-V1 has no use of its own; if its branch is deleted or moved, MIX stops for good"""
    w = case(S, "2027-01-20", plant=lambda w: w.gone.add("1hg7pr")); assert case.last(w, "ref") == "2027-01-19" and case.last(w, "mix") >= "2027-01-18"

def test_U12_end_of_fwd_v1_and_switch(case):
    def plant(w):
        for k in ("ref", "mix"): w.program(k).V1_END = "2027-01-13"
    w = case(S, "2027-01-18", plant=plant, skip=lambda k, t: k == "v1" and t > at(2027, 1, 14, 12)); assert case.last(w, "ref") == case.last(w, "mix") == "2027-01-17" and set(w.notes("ref", "refined")) == {f"2027-01-{d}" for d in (14, 15, 16, 17)}
    I = [json.loads(x) for x in open(f"{w.dir}/{REF}/log/inputs.jsonl")]; s = [x[0] for r in I for x in r["gold"]]; assert s == sorted(set(s)) and [r["source"] for r in I][-5:] == ["FWD-V1"] + ["FWD-LONG200"] * 4 and abs(case.off(w, "ref", "refined")) < .1

def test_F03_F06_half_written_files_are_refused(case):
    w = case(S, S)
    for k, f in (("ref", f"{REF}/log/inputs.jsonl"), ("mix", f"{MIX}/log/inputs.csv"), ("mix", f"{MIX}/log/daily.csv")):
        s = open(f"{w.dir}/{f}", newline="").read(); edit(w, f, lambda x: x[:-30]); assert w.run(k, NEXT)[0] == "STOP"; open(f"{w.dir}/{f}", "w", newline="").write(s)
    s = w.rows("ref"); edit(w, f"{REF}/log/daily.csv", lambda x: x[:-30]); assert w.run("ref", at(2027, 1, 10, 14))[0] == "ok" and w.rows("ref") == s      # worked out again from the inputs

def test_F06_disk_full_while_writing(case):
    w = case(S, "2027-01-11"); n = {k: w.rows(k) for k in ("ref", "mix")}; t = at(2027, 1, 12, 12, 55); real = open
    for k in ("ref", "mix"):
        m = w.program(k)
        def bad(f, mode="r", *a, **q):
            if "w" in mode or "a" in mode and not str(f).endswith(".lock"): raise OSError(28, "No space left on device")
            return real(f, mode, *a, **q)
        m.open = lambda f, mode="r", *a, **q: real(f, mode, *a, **q) if str(f).endswith(".lock") else bad(f, mode, *a, **q)
        w.go(at(2027, 1, 12), at(2027, 1, 12, 12), refs=False, mixs=False) if k == "ref" else None
        assert w.run(k, t)[0] in ("CRASH", "STOP"); del m.open; assert w.rows(k) == n[k] and w.run(k, t)[0] == "ok"

@present("M6")
def test_F06_a_crash_of_ref_is_said_with_the_word_its_task_listens_for(case):
    """the scheduled task speaks only on STOP, LATE or TELL; a crash of refined.py shows none of them, and nothing is said for four days"""
    w = case(S, S); f = f"{w.dir}/{REF}/refined.py"; edit(w, f"{REF}/log/inputs.jsonl", lambda s: s.replace('"hash"', '"hush"', 1))
    p = subprocess.run([sys.executable, "-B", f, "verify"], capture_output=True, text=True); assert p.returncode and "STOP" in p.stdout + p.stderr

def test_F04_push_rejected_after_a_row(case):
    """the row is lost with its clone; the next run writes the same day again with the same figures"""
    w = case(S, "2027-01-12", ups=False); x = case(S, "2027-01-12", ups=False, skip=lambda k, t: t.day == 11); assert w.rows("ref") == x.rows("ref") and [r["equity"] for r in w.rows("mix")] == [r["equity"] for r in x.rows("mix")]

def test_F07_changed_rules_stop_every_program(case):
    for k, f in (("v1", f"{V1}/v14/live.py"), ("l2", f"{L2}/FWD_LONG200_PREREG.md"), ("ref", f"{REF}/RULES.md"), ("mix", f"{MIX}/RULES.md")): w = case(S, S); edit(w, f, lambda s: s + "\n"); e, o = w.run(k, at(2027, 1, 10, 18, 4)); assert e == "STOP", (k, o); assert PATCHED or any("Rule files" in x for x in w.outside(at(2027, 1, 10, 18, 30)))
    w = case(S, S); edit(w, f"{V1}/v14/log/config.json", lambda s: s.replace("0.966", "0.900")); assert all(w.run(k, NEXT)[0] == "STOP" for k in ("v1", "ref", "mix"))

def test_F11_own_saved_input_altered(case):
    w = case(S, S); w.outside(NEXT - DAY); edit(w, f"{REF}/log/inputs.jsonl", lambda s: s.replace('"best_mint":0.0', '"best_mint":0.1', 1).replace('"best_mint":-0.0', '"best_mint":-0.1', 1)); assert w.run("ref", NEXT)[0] == "STOP" and w.run("ref", NEXT, "look")[0] == "STOP" and any("Logged rows" in x for x in w.outside(NEXT))

def test_F01_F02_empty_and_html_answers_wait(case):
    for kind in ("coin1h", "mark", "funding"):
        for x in (b"", b"<html>blocked</html>", b'{"candles":[{"ti'):
            w = case(S, S); w.frozen_up = lambda t: case.base.dirs[t.date()]; answer(kind, x)(w); n = w.rows("ref"); e, o = w.run("ref", NEXT); assert e == "ok" and "WAITING" in o and w.rows("ref") == n
            if kind == "coin1h": e, o = w.run("mix", NEXT); assert e == "ok" and "waits" in o
