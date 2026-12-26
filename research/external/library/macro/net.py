"""Polite cached download. Raw files go to /tmp/ext/macro/raw, never into the repo."""
import hashlib, json, os, time, urllib.request, urllib.error
import datetime as dt
ROOT = os.environ.get("EXT_RAW", "/tmp/ext/macro")
RAW = f"{ROOT}/raw"; OUT = f"{ROOT}/pit"
os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)


class Refused(Exception):
    pass


def get(url, pause=0.3, tries=7, ua=None, cache=True, timeout=90):
    """Bytes of url. 401/403/404 are final: written down, never retried or worked around."""
    p = f"{RAW}/{hashlib.sha1(url.encode()).hexdigest()}"
    if cache and os.path.exists(p):
        return open(p, "rb").read()
    for k in range(tries):
        time.sleep(pause)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ua or "python-urllib"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                b = r.read()
            if cache:
                open(p, "wb").write(b)
                with open(f"{ROOT}/log.jsonl", "a") as f:
                    f.write(json.dumps(dict(url=url, file=os.path.basename(p), at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                            bytes=len(b), sha256=hashlib.sha256(b).hexdigest())) + "\n")
            return b
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404):
                raise Refused(f"{e.code} {url}")
            err = e
            time.sleep((1 if k < 25 else 5) if e.code == 429 else 3 * (k + 1))
        except Exception as e:
            err = e
            time.sleep(3 * (k + 1))
    raise RuntimeError(f"{err} {url}")
