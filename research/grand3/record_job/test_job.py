"""Tests of job.py with a made-up git server and made-up record programs (no web). usage: python3 -B test_job.py"""
import glob, gzip, json, os, shutil, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(prefix="jobtest"); BR = "claude/project-thread-vfmj4x"; P = "research/grand3/record_job"; n = 0
def sh(*a, cwd=None, ok=True):
    r = subprocess.run(a, cwd=cwd, capture_output=True, text=True)
    if ok and r.returncode: raise SystemExit(f"{a}: {r.stdout}{r.stderr}")
    return r.stdout + r.stderr
def check(what, x):
    global n; n += 1; print("ok  " if x else "FAIL", what)
    if not x: sys.exit(1)
BIDS = '''import sys,os,json,gzip,hashlib,time
D=sys.argv[2];c=D+"/chain.jsonl";os.makedirs(D+"/log",exist_ok=True);mode=open("%(T)s/bids_mode").read()
if mode=="fail": print("source refused");sys.exit(1)
def add(kind,**k):
    L=[json.loads(x) for x in open(c)] if os.path.exists(c) else [];b=gzip.compress(os.urandom(500));f="log/%%d_%%s.jsonl.gz"%%(len(L),kind);open(D+"/"+f,"wb").write(b)
    x=dict(file=f,sha256=hashlib.sha256(b).hexdigest(),prev=L[-1]["link"] if L else "0"*64,kind=kind,**k);x["link"]=hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest();open(c,"a").write(json.dumps(x)+"\\n")
z=lambda s:time.strftime("%%Y-%%m-%%dT%%H:%%M:%%SZ",time.gmtime(s))
add("bids",window=z(time.time()+600),written=z(time.time()),void=False,bids=3);time.sleep(float(mode));add("score",windows=[]);open(D+"/state.json.gz","wb").write(b"s")'''
CRASH = '''import sys,os,json,hashlib
f=sys.argv[2];L=[json.loads(x) for x in open(f)] if os.path.exists(f) else []
def add(t,**k):
    d=dict(type=t,n=len(L)+1,prev=L[-1]["hash"] if L else "0"*64,**k);d["hash"]=hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",",":")).encode()).hexdigest();L.append(d);open(f,"a").write(json.dumps(d,sort_keys=True,separators=(",",":"))+"\\n")
add("fill",form="A",price=1);add("fill",form="C",price=2);add("run",ok=True,from_minute=1,to_minute=2);add("books",books=dict(a=1))'''
os.makedirs(T + "/seed/" + P); S = f"{T}/seed"; J = f"{S}/{P}"; sh("git", "init", "-q", "-b", BR, S)
for d in ("bids", "crash", "thin", "log"): os.makedirs(f"{J}/{d}")
shutil.copy(H + "/job.py", J); open(J + "/bids/record_fixed.py", "w").write(BIDS % dict(T=T)); open(J + "/crash/record_fixed.py", "w").write(CRASH); mode = lambda m: open(T + "/bids_mode", "w").write(m); mode("1")
sh(sys.executable, "-B", J + "/job.py", "freeze"); sh("git", "add", "-A", cwd=S); sh("git", "commit", "-qm", "seed", cwd=S); sh("git", "clone", "-q", "--bare", S, T + "/hub"); R = T + "/store"; k = 0
def clone():
    global k; k += 1; c = f"{T}/c{k}"; sh("git", "clone", "-q", "--depth", "1", "--branch", BR, "file://" + T + "/hub", c); return c
def start(c): return sh(sys.executable, "-B", f"{c}/{P}/job.py", "start", "--records", R, ok=False)
def wait(c): return sh(sys.executable, "-B", f"{c}/{P}/job.py", "wait", ok=False)
def verify(): c = clone(); return sh(sys.executable, "-B", f"{c}/{P}/job.py", "verify", "--records", R, ok=False)
summary = lambda o: json.loads(o.strip().splitlines()[-1])
a = clone(); b = clone(); check("the job starts", "STARTED" in start(a)); check("a second job at the same time sees the claim and stops", "another job holds the claim" in start(b))
c = clone(); open(c + "/other.txt", "w").write("x"); sh("git", "add", "-A", cwd=c); sh("git", "commit", "-qm", "another task", cwd=c); sh("git", "push", "-q", "origin", "HEAD:" + BR, cwd=c, ok=False)
o = wait(a); s = summary(o)["steps"]; check("both steps ok, silent", s["bids"]["ok"] and s["crash"]["ok"] and "TELL" not in o); check("bids pushed before their hour", s["bids"]["before_start"]); lg = sh("git", "log", "--format=%s", BR, cwd=T + "/hub")
check("bids commit, claim and end are in the server's branch, with the other task's commit", all(x in lg for x in ("claim", "bids for", "bids ok, crash ok", "another task"))); v = verify(); check("git and store agree", v.count("all hashes right") == 2 and "PROBLEM" not in v)
g = open(glob.glob(f"{clone()}/{P}/log/crash/*.jsonl")[0]).read().splitlines(); check("git keeps form C whole and only hashes of the rest", "price" not in g[0] and '"price":2' in g[1] and "books\":{" not in g[3])
mode("fail"); a = clone(); start(a); o = wait(a); s = summary(o)["steps"]; check("one source fails: the other goes on, nothing said yet", not s["bids"]["ok"] and s["bids"]["tries"] == 2 and s["crash"]["ok"] and "TELL" not in o)
a = clone(); start(a); o = wait(a); check("second failure in a row: one sentence", o.count("TELL") == 1 and "Kalshi" in o and "source refused" in o)
a = clone(); start(a); o = wait(a); check("third failure: silent again", "TELL" not in o)
mode("4"); a = clone(); start(a); time.sleep(3.5); c = clone(); open(c + "/more.txt", "w").write("x"); sh("git", "add", "-A", cwd=c); sh("git", "commit", "-qm", "push in between", cwd=c); sh("git", "push", "-q", "origin", "HEAD:" + BR, cwd=c); o = wait(a)
check("a push in between is merged", summary(o)["steps"]["bids"]["ok"] and "push in between" in sh("git", "log", "--format=%s", BR, cwd=T + "/hub") and "TELL" not in o); check("all still agrees", verify().count("all hashes right") == 2)
f = f"{R}/crash/crash_record.jsonl"; keep = open(f).read(); L = keep.splitlines(); open(f, "w").write("\n".join(L[:-2]) + "\n"); mode("0"); a = clone(); start(a); s = summary(wait(a))["steps"]; check("a shortened store is refused, the bids go on", s["bids"]["ok"] and "not the one in git" in s["crash"]["said"] and open(f).read().count("\n") == len(L) - 2); open(f, "w").write(keep)
c = clone(); j = json.load(open(f"{c}/{P}/log/claim.json")); j.pop("released"); j["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 7000)); json.dump(j, open(f"{c}/{P}/log/claim.json", "w")); sh("git", "commit", "-qam", "dead job", cwd=c); sh("git", "push", "-q", "origin", "HEAD:" + BR, cwd=c); a = clone(); check("the claim of a dead job ends after 100 minutes", "STARTED" in start(a)); s = summary(wait(a))["steps"]; check("and the crash record goes on after the repair", s["crash"]["ok"])
open(f"{a}/{P}/crash/record_fixed.py", "a").write("#\n"); sh("git", "commit", "-qam", "x", cwd=a); check("a changed record program stops the job", "not the frozen one" in start(a))
x = glob.glob(f"{R}/bids/log/*.gz")[0]; open(x, "ab").write(b"0"); check("verify finds a changed bids file", "WRONG" in verify()); shutil.rmtree(T); print(n, "tests passed")
