"""
State, ledger and run safety.

  * Lock: a run refuses to start while another run's lock is fresh (GitHub's concurrency group already runs
    MINT one at a time; this is a second line of defence, e.g. for a manual local run).
  * State: written atomically with a checksum and a sequence number; the previous good copy is kept. A corrupted
    state is restored from that copy (and the incident logged); the engine never silently starts from scratch.
  * Ledger: append-only JSON lines, one file per UTC day. Every record has a deterministic id, so a repeated
    run cannot create duplicates (ids already present are skipped).
"""

import copy
import hashlib
import json
import os

from .util import LEDGER_DIR, STATE_DIR, iso, parse_time, read_json, utcnow, write_json_atomic

SCHEMA = 1
STATE = STATE_DIR / "state.json"
PREV = STATE_DIR / "state.prev.json"
LOCK = STATE_DIR / "lock.json"


class LockBusy(Exception):
    pass


class StateCorrupt(Exception):
    pass


def acquire_lock(run_id, now, stale_minutes, path=LOCK):
    cur = read_json(path)
    if cur and cur.get("run_id") != run_id:
        age = (now - parse_time(cur["time"])).total_seconds() / 60
        if age < stale_minutes:
            raise LockBusy(f"another paper run ({cur['run_id']}) started {age:.1f} min ago")
    write_json_atomic(path, {"run_id": run_id, "time": iso(now), "pid": os.getpid()})


def release_lock(run_id, path=LOCK):
    cur = read_json(path)
    if cur and cur.get("run_id") == run_id:
        os.remove(path)


def _checksum(body):
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()


def _valid(d):
    if not isinstance(d, dict) or d.get("schema") != SCHEMA:
        return False
    body = {k: v for k, v in d.items() if k != "checksum"}
    return d.get("checksum") == _checksum(body) and isinstance(d.get("portfolios"), dict)


def load_state(path=STATE, prev=PREV):
    """(state, incident or None). None state = first run ever."""
    if not path.exists() and not prev.exists():
        return None, None
    try:
        d = read_json(path)
        if _valid(d):
            return d, None
    except (json.JSONDecodeError, OSError):
        pass
    try:
        d = read_json(prev)
        if _valid(d):
            return d, "state.json was unreadable or failed its checksum; restored the previous good copy"
    except (json.JSONDecodeError, OSError):
        pass
    raise StateCorrupt("state.json and state.prev.json are both unreadable; refusing to run (no silent reset)")


def save_state(state, loaded_seq, path=STATE, prev=PREV):
    """Atomic save. Refuses if someone else saved since we loaded (sequence number moved)."""
    try:
        cur = read_json(path) if path.exists() else None
    except (json.JSONDecodeError, OSError):
        cur = None                                   # a corrupt current file is replaced; the good prev copy is kept
    if cur and _valid(cur) and cur.get("seq") != loaded_seq:
        raise LockBusy(f"state changed during this run (seq {loaded_seq} -> {cur.get('seq')}); not overwriting")
    if cur and _valid(cur):
        write_json_atomic(prev, cur)
    s = copy.deepcopy(state)
    s["schema"] = SCHEMA
    s["seq"] = (loaded_seq or 0) + 1
    s.pop("checksum", None)
    s["checksum"] = _checksum(s)
    write_json_atomic(path, s)
    return s["seq"]


class Ledger:
    """Append-only daily JSONL files; duplicate ids are never written twice."""

    def __init__(self, folder=LEDGER_DIR):
        self.folder = folder
        self.buffer = []
        self._known = {}

    def _ids(self, day):
        if day not in self._known:
            ids, f = set(), self.folder / f"{day}.jsonl"
            if f.exists():
                for line in f.read_text(encoding="utf-8").splitlines():
                    try:
                        ids.add(json.loads(line)["id"])
                    except (json.JSONDecodeError, KeyError):
                        continue
            self._known[day] = ids
        return self._known[day]

    def add(self, rec, when=None):
        when = when or utcnow()
        rec = dict(rec)
        rec.setdefault("logged_at", iso(when))
        day = rec["logged_at"][:10]
        if rec["id"] in self._ids(day) or any(r["id"] == rec["id"] for _, r in self.buffer):
            return False
        self.buffer.append((day, rec))
        return True

    def flush(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        by_day = {}
        for day, rec in self.buffer:
            by_day.setdefault(day, []).append(rec)
        for day, recs in by_day.items():
            with open(self.folder / f"{day}.jsonl", "a", encoding="utf-8") as f:
                for r in recs:
                    f.write(json.dumps(r, sort_keys=True, default=str) + "\n")
                f.flush()
                os.fsync(f.fileno())
            self._ids(day).update(r["id"] for r in recs)
        n = len(self.buffer)
        self.buffer = []
        return n


def read_ledger(folder=LEDGER_DIR, types=None):
    out, seen = [], set()
    if not folder.exists():
        return out
    for f in sorted(folder.glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue                          # a torn last line is ignored, never fatal
            if r.get("id") in seen:
                continue
            seen.add(r.get("id"))
            if types is None or r.get("type") in types:
                out.append(r)
    return out
