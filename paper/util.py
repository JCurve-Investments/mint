"""Small shared helpers: time, ids, safe file writes, HTTP."""

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent            # paper/
REPO = ROOT.parent                                # the MINT repository
STATE_DIR = ROOT / "state"
LEDGER_DIR = ROOT / "ledger"
DOCS_DIR = REPO / "docs" / "paper"
MINT_EVENTS = REPO / "data" / "seen_events.json"

USER_AGENT = "MINT-paper-trading/1 (public market data only)"


VALID_MODES = ("validation", "official")


class ConfigError(Exception):
    """paper/config.json is unusable. Paper trading must stop; it never guesses a mode."""


def require_mode(cfg):
    """The mode must be written in config.json and be exactly 'validation' or 'official'. There is no default,
    so a deleted or misspelt line can never silently start the official experiment."""
    mode = cfg.get("mode") if isinstance(cfg, dict) else None
    if mode not in VALID_MODES:
        raise ConfigError(f"config.json 'mode' is {'missing' if mode is None else repr(mode)}; "
                          f"it must be exactly one of {list(VALID_MODES)}. Paper trading stopped.")
    return mode


class DataError(Exception):
    """Market data missing, malformed or failing a sanity check. The engine never trades on such data."""


def utcnow():
    return datetime.now(timezone.utc)


def parse_time(s):
    """ISO time (with Z or offset), epoch seconds or epoch ms -> aware datetime (UTC)."""
    if s is None:
        return None
    if isinstance(s, datetime):
        return s if s.tzinfo else s.replace(tzinfo=timezone.utc)
    if isinstance(s, (int, float)):
        return datetime.fromtimestamp(s / 1000 if s > 1e11 else s, tz=timezone.utc)
    s = str(s).strip().replace("Z", "+00:00")
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def iso(d):
    return d.astimezone(timezone.utc).isoformat() if d else None


def ms(d):
    return int(d.timestamp() * 1000)


def hours_between(a, b):
    return (a - b).total_seconds() / 3600


def sid(*parts, n=16):
    """A short, deterministic id from its parts: the same inputs always give the same id (idempotency)."""
    return hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()[:n]


def write_json_atomic(path, obj):
    """Write to a temporary file, flush it to disk, then rename: a crash can never leave a half-written file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True, default=str)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def read_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def http_get_json(url, timeout=10, retries=1, pause=1.0):
    """GET a public JSON endpoint. No credentials are ever sent."""
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as e:
            last = e
            if isinstance(e, urllib.error.HTTPError) and e.code in (400, 401, 403, 404, 451):
                break                                  # retrying will not help
            time.sleep(pause * (attempt + 1))
    raise DataError(f"GET {url.split('?')[0]} failed: {last}")


def fnum(x):
    """A float from a number or numeric string; None if missing or not finite."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and v not in (float("inf"), float("-inf")) else None
