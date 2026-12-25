#!/usr/bin/env python3
"""Record job: runs the paper records of the patient bids (Kalshi) and of the crash orders (Coinbase), every 4 hours at minute 35. Standard library only.
Public prices only: no account, no login, no order. The reviewed record programs are started unchanged; this file only starts them, keeps their files and commits the proof.

  job.py start [--records DIR] [--dry]   checks, takes the claim (a pushed commit), starts the work in the background, returns at once
  job.py wait                            waits up to 9 minutes; prints RUNNING (call it again) or the end of the job
  job.py verify [--records DIR]          the chains in git against the big files in the store
  job.py freeze                          once: writes the SHA-256 of the record programs to log/frozen.json

Big files and state: STORE (never in git). In git: log/bids/<month>.jsonl (the bids' own chain, line by line), log/crash/<month>.jsonl (number, type, previous hash and
hash of every line; whole lines for fills and exits of form C), log/summary/<month>.jsonl (one line a job). --dry: own store, no claim, commits stay in the clone, nothing is pushed."""
import calendar, glob, hashlib, json, os, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); STORE = "/mnt/project-files/round3_records"; LOG = f"{HERE}/log"; BRANCH = "claude/project-thread-vfmj4x"
PROG = {"bids": f"{HERE}/bids/record_fixed.py", "crash": f"{HERE}/crash/record_fixed.py", "thin": f"{HERE}/thin/record_thin.py"}
CLAIM_MIN = 100; CHAIN = {"bids": "chain.jsonl", "crash": "crash_record.jsonl", "thin": "thin_record.jsonl"}; TRAILER = "Co-Authored-By: Claude <noreply@anthropic.com>"
iso = lambda t=None: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t)); epoch = lambda s: calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ")); sha = lambda b: hashlib.sha256(b).hexdigest()
class Stop(Exception): pass


# ---------------- git ----------------
def git(*a, ok=True, t=300):
    r = subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True, timeout=t)
    if ok and r.returncode: raise Stop(f"git {a[0]}: {(r.stderr or r.stdout).strip()[-200:]}")
    return r
def commit(msg):
    git("add", "--sparse", "-A", "log")
    if git("diff", "--cached", "--quiet", "--", ".", ok=False).returncode: git("commit", "-q", "-m", f"{msg}\n\n{TRAILER}", "--", "log")
def push(dry):
    """our commit reaches the branch; others may push at the same time: fetch, merge, push again"""
    if dry: return iso()
    for k in range(7):
        if git("push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}", ok=False).returncode == 0: return iso()
        time.sleep(2 * k)
        if git("fetch", "-q", "origin", f"refs/heads/{BRANCH}", ok=False).returncode: continue
        if git("merge", "-q", "--no-edit", "FETCH_HEAD", ok=False).returncode: git("merge", "--abort", ok=False); raise Stop("another job changed this log at the same time")
    raise Stop("could not push")
def claim(job):
    """the lock: only one job's claim commit can be pushed on top of the same parent"""
    f = f"{LOG}/claim.json"
    for k in range(6):
        if git("fetch", "-q", "origin", f"refs/heads/{BRANCH}", ok=False).returncode: time.sleep(3 * k); continue
        git("reset", "-q", "--hard", "FETCH_HEAD"); c = json.load(open(f)) if os.path.exists(f) else {}
        if c.get("job") and not c.get("released") and time.time() - epoch(c["at"]) < CLAIM_MIN * 60: return c
        json.dump(dict(job=job, at=iso()), open(f, "w")); commit(f"Record job {job}: claim")
        if git("push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}", ok=False).returncode == 0: return None
        time.sleep(1 + k)
    raise Stop("could not push the claim")


# ---------------- store ----------------
def put(src, dst):
    """copy to the network folder, read it again, compare"""
    b = open(src, "rb").read(); os.makedirs(os.path.dirname(dst), exist_ok=True)
    for k in range(4):
        try:
            with open(dst + ".tmp", "wb") as f: f.write(b); f.flush(); os.fsync(f.fileno())
            os.replace(dst + ".tmp", dst)
            if open(dst, "rb").read() == b: return
        except OSError: pass
        time.sleep(1 + 2 * k)
    raise Stop(f"the store does not keep {os.path.basename(dst)}")
def whole(f): b = open(f, "rb").read() if os.path.exists(f) else b""; return b[:b.rfind(b"\n") + 1]                  # finished lines only
def sync(step, work, store):
    """new files first, then the chain; the state (a cache) comes at the end of the step"""
    c = CHAIN[step]; new, old = whole(f"{work}/{c}"), whole(f"{store}/{c}")
    if not new.startswith(old): raise Stop(f"stored {step} chain is not the beginning of the new one")
    if step == "bids":                                                                    # only files that a line of the chain names; one left by a broken run is no record
        for l in new[len(old):].decode().splitlines(): x = json.loads(l)["file"]; put(f"{work}/{x}", f"{store}/{x}")
    if new != old: open(f"{work}/{c}.part", "wb").write(new); put(f"{work}/{c}.part", f"{store}/{c}")
def light(step, raw):
    """what goes to git for each line of a chain"""
    if step == "bids": return raw.decode().splitlines()
    out = []
    for l in raw.decode().splitlines():
        d = json.loads(l)
        if d["type"] in ("fill", "exit") and d.get("form") == "C": out.append(l); continue
        keep = {k: d[k] for k in ("n", "type", "prev", "hash", "ok", "from_minute", "to_minute", "day", "lines") if k in d and (k != "lines" or d["type"] == "void")}; out.append(json.dumps(keep, separators=(",", ":")))
    return out
def in_git(step): return [l for f in sorted(glob.glob(f"{LOG}/{step}/*.jsonl")) for l in open(f).read().splitlines()]
def compare(step, raw):
    """lines in git must be the beginning of the store's chain; returns the lines git does not have yet"""
    a, b = in_git(step), light(step, raw)
    if b[:len(a)] != a: raise Stop(f"the {step} record in the store is not the one in git ({len(a)} lines in git, {len(b)} in the store): nothing written")
    return b[len(a):]
def to_git(step, raw):
    new = compare(step, raw)
    if new:
        os.makedirs(f"{LOG}/{step}", exist_ok=True); old = sorted(glob.glob(f"{LOG}/{step}/*.jsonl")); m = max([iso()[:7]] + [os.path.basename(f)[:7] for f in old])
        with open(f"{LOG}/{step}/{m}.jsonl", "a") as f: f.write("".join(l + "\n" for l in new))
    return len(new)
def deep(step, store):
    """every line and file of the store against its own hash"""
    bad = []; prev = "0" * 64
    for i, l in enumerate(whole(f"{store}/{CHAIN[step]}").decode().splitlines(), 1):
        d = json.loads(l)
        if step == "bids": h = d.pop("link"); good = h == sha(json.dumps(d, sort_keys=True).encode()) and sha(open(f"{store}/{d['file']}", "rb").read()) == d["sha256"]
        else: h = d.pop("hash"); good = h == sha(json.dumps(d, sort_keys=True, separators=(",", ":")).encode())
        if not good or d["prev"] != prev: bad.append(i)
        prev = h
    return bad


# ---------------- steps ----------------
def run_step(step, J, note):
    """one program, on a local copy of its folder; the store and git get the result. Returns what the summary keeps."""
    store = f"{J['store']}/{step}"; work = f"{J['work']}/{step}"; shutil.rmtree(work, ignore_errors=True); os.makedirs(work); t0 = time.time(); o = {}
    os.makedirs(store, exist_ok=True); shutil.copytree(store, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.tmp", "lock")); raw = whole(f"{work}/{CHAIN[step]}"); compare(step, raw); n0 = raw.count(b"\n")
    if step == "bids": cmd = [PROG[step], "--dir", work, "--budget", str(J["budget"])]; limit = J["budget"] + 500
    else: cmd = [PROG[step], "--log", f"{work}/{CHAIN[step]}"]; limit = 1500 if step == "crash" else 2700
    out = open(f"{J['work']}/{step}.out", "ab"); p = subprocess.Popen([sys.executable, "-B", *cmd], stdout=out, stderr=out, cwd=work); bids = None
    def save(what):
        sync(step, work, store); k = to_git(step, whole(f"{store}/{CHAIN[step]}"))
        if k: commit(f"Record job {J['job']}: {what}")
        return k
    def prove():
        """the bids are proven by a pushed commit before their hour begins"""
        x = next((l for l in map(json.loads, whole(f"{work}/chain.jsonl").decode().splitlines()[n0:]) if l["kind"] == "bids"), None)
        if not x: return None
        save(f"bids for {x['window'][:13]}h"); at = push(J["dry"]); note(f"bids for {x['window']} pushed at {at}"); return dict(window=x["window"], written=x["written"], pushed=at, before_start=at < x["window"] and not x["void"], bids=x["bids"])
    while p.poll() is None:
        if time.time() - t0 > limit: p.kill(); p.wait(); o["killed"] = True; break
        if step == "bids" and not bids: bids = prove()
        time.sleep(1)
    if step == "bids" and not bids: bids = prove()
    o.update(rc=p.returncode, seconds=round(time.time() - t0)); new = whole(f"{work}/{CHAIN[step]}")[len(raw):].decode().splitlines(); kinds = {}
    for l in new: d = json.loads(l); k = d.get("kind") or d.get("type"); kinds[k] = kinds.get(k, 0) + 1
    o["new"] = kinds; save(step)
    if step == "bids" and os.path.exists(f"{work}/state.json.gz"): put(f"{work}/state.json.gz", f"{store}/state.json.gz")          # a cache: rebuilt from the log if it is lost
    if new: push(J["dry"])
    tail = open(f"{J['work']}/{step}.out", "rb").read()[-300:].decode(errors="replace").strip()
    if step == "bids": o.update(bids or {}); over = "stopped by rule" in tail; o["ok"] = o["rc"] == 0 and (over or bool(bids and bids["before_start"]) and "score" in kinds or iso() >= "2027-04-18" and "score" in kinds)
    elif step == "crash": o["ok"] = o["rc"] == 0 and "books" in kinds
    else: o["ok"] = o["rc"] == 0
    if not o["ok"]: o["said"] = tail[-200:]
    o["store_kb"] = round(sum(os.path.getsize(f) for f in glob.glob(f"{store}/**", recursive=True) if os.path.isfile(f)) / 1024); return o
def summaries(): return [json.loads(l) for f in sorted(glob.glob(f"{LOG}/summary/*.jsonl")) for l in open(f) if l.strip()]
def thin_due(J):
    """switched on by the file thin/ON, which holds the SHA-256 of the reviewed program; once a day, from 06 UTC"""
    f = f"{HERE}/thin/ON"
    if not os.path.exists(f) or not os.path.exists(PROG["thin"]): return False
    if open(f).read().split()[:1] != [sha(open(PROG["thin"], "rb").read())]: raise Stop("the thin-pair program is not the one named in thin/ON")
    return int(J["job"][11:13]) >= 6 and not any(s["job"][:10] == J["job"][:10] and s["steps"].get("thin", {}).get("ok") for s in summaries())
def work(J):
    status = lambda **k: json.dump(k, open(f"{J['work']}/status.tmp", "w")) or os.replace(f"{J['work']}/status.tmp", f"{J['work']}/status.json"); said = []; note = lambda x: (said.append(f"{iso()} {x}"), status(state="RUNNING", said=said))
    S = dict(job=J["job"], started=iso(), program=sha(open(os.path.abspath(__file__), "rb").read())[:16], steps={}); H = summaries()
    for step in ("bids", "crash", "thin"):
        try:
            if step == "thin" and not thin_due(J): continue
            for k in range(2):                                                                   # one second try, if the first broke off early
                t = time.time(); note(f"{step} starts")
                try: o = run_step(step, J, note)
                except (Stop, subprocess.TimeoutExpired, OSError, ValueError, KeyError) as e: o = dict(ok=False, said=f"{type(e).__name__}: {e}"[:200])
                o["tries"] = k + 1; S["steps"][step] = o
                if o["ok"] or o.get("rc") in (3, 4) or time.time() - t > 400: break
                time.sleep(20)
        except Exception as e: S["steps"][step] = dict(ok=False, said=f"{type(e).__name__}: {e}"[:200])
        note(f"{step} {'ok' if S['steps'][step]['ok'] else 'FAILED'}")
    tell = []
    for step, o in S["steps"].items():
        old = next((s["steps"][step].get("in_a_row", 0) for s in reversed(H) if step in s["steps"]), 0); o["in_a_row"] = 0 if o["ok"] else old + 1
        if o["in_a_row"] == 2 or o.get("rc") in (3, 4) and o["in_a_row"] == 1: tell.append(f"The {dict(bids='record of the Kalshi bids', crash='record of the crash orders', thin='record of the thin pairs')[step]} failed {'twice in a row' if o['in_a_row'] > 1 else 'and needs a look'}: {o.get('said') or 'no reason given'}")
    S["ended"] = iso(); os.makedirs(f"{LOG}/summary", exist_ok=True); open(f"{LOG}/summary/{J['job'][:7]}.jsonl", "a").write(json.dumps(S, separators=(",", ":")) + "\n")
    json.dump(dict(job=J["job"], at=J["at"], released=iso()), open(f"{LOG}/claim.json", "w"))
    try: commit(f"Record job {J['job']}: {', '.join(k + (' ok' if o['ok'] else ' FAILED') for k, o in S['steps'].items())}"); push(J["dry"])
    except Exception as e: tell.append(f"The record job could not save its summary: {e}")
    status(state="DONE", said=said, tell=tell, summary=S)


# ---------------- commands ----------------
def box(): return os.path.join(git("rev-parse", "--absolute-git-dir").stdout.strip(), "record_job.json")
def start(a):
    dry = "--dry" in a; store = a[a.index("--records") + 1] if "--records" in a else STORE
    if dry and os.path.realpath(store) == os.path.realpath(STORE): raise Stop("--dry needs its own --records folder")
    fz = f"{LOG}/frozen.json"; now = {k: sha(open(PROG[k], "rb").read()) for k in ("bids", "crash")}
    if not dry and not os.path.exists(fz): raise Stop("not frozen yet")
    if os.path.exists(fz) and json.load(open(fz)) != now: raise Stop("a record program is not the frozen one")
    if not dry and not os.path.isdir(os.path.dirname(STORE)): raise Stop("the project folder is not mounted")
    job = iso()
    if not dry:
        c = claim(job)
        if c: print(f"DONE another job holds the claim since {c['at']}; nothing to do"); return 0
    J = dict(job=job, at=job, store=store, dry=dry, budget=int(a[a.index("--budget") + 1]) if "--budget" in a else 1100, work=tempfile.mkdtemp(prefix="record_job_")); json.dump(J, open(f"{J['work']}/job.json", "w")); json.dump(J, open(box(), "w"))
    out = open(f"{J['work']}/worker.out", "ab"); p = subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), "worker", J["work"]], stdout=out, stderr=out, stdin=subprocess.DEVNULL, start_new_session=True); open(f"{J['work']}/pid", "w").write(str(p.pid)); print(f"STARTED {job}; now: job.py wait"); return 0
def wait(a):
    J = json.load(open(box())); end = time.time() + 540; f = f"{J['work']}/status.json"; pid = int(open(f"{J['work']}/pid").read())
    while time.time() < end:
        s = json.load(open(f)) if os.path.exists(f) else {}
        if s.get("state") == "DONE":
            print("DONE"); [print("TELL", x) for x in s["tell"]]; print(json.dumps(s["summary"])); return 0
        try: gone = os.waitpid(pid, os.WNOHANG)[0] == pid
        except ChildProcessError: gone = not os.path.exists(f"/proc/{pid}") or open(f"/proc/{pid}/stat").read().split()[2] == "Z"
        if gone:
            time.sleep(1); s = json.load(open(f)) if os.path.exists(f) else {}
            if s.get("state") != "DONE": print("DONE\nTELL The record job broke off:", open(f"{J['work']}/worker.out", "rb").read()[-300:].decode(errors="replace").strip() or "killed"); return 1
        time.sleep(3)
    print("RUNNING", (s.get("said") or [""])[-1]); return 0
def verify(a):
    store = a[a.index("--records") + 1] if "--records" in a else STORE; rc = 0
    for step in CHAIN:
        raw = whole(f"{store}/{step}/{CHAIN[step]}")
        if not raw and not in_git(step): continue
        try: n = len(compare(step, raw)); bad = deep(step, f"{store}/{step}"); print(step, len(in_git(step)), "lines in git,", n, "not yet in git,", "all hashes right" if not bad else f"WRONG lines {bad}"); rc |= bool(bad)
        except (Stop, OSError) as e: print(step, "PROBLEM", e); rc = 1
    return rc
def freeze(a):
    if os.path.exists(f"{LOG}/frozen.json"): raise Stop("already frozen")
    os.makedirs(LOG, exist_ok=True); json.dump({k: sha(open(PROG[k], "rb").read()) for k in ("bids", "crash")}, open(f"{LOG}/frozen.json", "w"), indent=1); print(open(f"{LOG}/frozen.json").read())
if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if k == "worker": sys.exit(work(json.load(open(f"{sys.argv[2]}/job.json"))))
        sys.exit(dict(start=start, wait=wait, verify=verify, freeze=freeze)[k](sys.argv[2:]) if k in ("start", "wait", "verify", "freeze") else print(__doc__))
    except Stop as e: print("DONE\nTELL The record job did not start:", e) if k in ("start",) else print("STOP", e); sys.exit(1)
