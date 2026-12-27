"""A cut-off download on the frozen program: what does the task see? usage: silent.py <folder with mix.py>"""
import subprocess, sys, os, shutil, tempfile
T = tempfile.mkdtemp(); shutil.copytree(sys.argv[1], T + "/fm"); os.makedirs(T + "/record_job/log/crash")
code = f"""
import sys, runpy, http.client, urllib.request, datetime
sys.argv = ['mix.py', 'run']; p = '{T}/fm/mix.py'; s = open(p).read().replace('def clock(): return datetime.now(UTC)', 'def clock(): return datetime(2027, 1, 5, 12, 40, tzinfo=UTC)').replace('def from_logs(K, today', 'def from_logs(K, today, *a): pass\\ndef unused(K, today').replace('fred(a, today)', '"DTB3"')
class R:
    def __enter__(s): return s
    def __exit__(s, *a): pass
    def read(s): raise http.client.IncompleteRead(b'')
urllib.request.urlopen = lambda *a, **k: R(); s = s.replace('guard(); now', 'now'); s = s.replace('time.sleep(2 * i + 1)', 'pass')
exec(compile(s, p, 'exec'), dict(__name__='__main__', __file__=p))
"""
r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True); print("exit code", r.returncode, "| the word STOP:", "STOP" in r.stdout + r.stderr, "| last line:", (r.stdout + r.stderr).strip().split("\n")[-1][:200])
