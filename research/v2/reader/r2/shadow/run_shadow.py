"""V2-R2 shadow mode (R2_PREREG section 5). Read-only on MINT's live data; writes only to this folder.

  python3 run_shadow.py prepare   # reads origin/main:data/seen_events.json, picks news events first seen since the
                                  # cursor, writes work/<run>/reader_chunkN.txt and auditor_chunkN.txt (<= 30 each)
  python3 run_shadow.py collect   # after reader/auditor answers exist in work/<run>/ (R_chunkN.jsonl, A1_chunkN.jsonl,
                                  # A2_chunkN.jsonl): validates, writes A3 work for disagreements or, if none remain,
                                  # appends to reader_outputs.jsonl, auditor_labels.csv, reader_feed.csv, moves cursor
The frozen prompt_r2.md / guide_r2.md are checked against their pre-registered hashes before anything runs.
"""
import csv, hashlib, json, re, subprocess, sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # research/v2/reader
sys.path.insert(0, str(ROOT))
import reader_r2 as R  # noqa: E402

PROMPT_SHA = "5eb7b3a72577deeeb986e673a620b7be1b1850bd260dbac8fa2654b632b7338c"   # r2/FREEZE_R2.md
GUIDE_SHA = "fd58349ee1b4cf10a5c1b7759a276315d575065af2a65f0bca1aac6f9a9154d9"
START = "2026-12-21T07:58:00+00:00"        # snapshot time: forward events start here (R2_PREREG section 2)
STATE = HERE / "state.json"
WORK = HERE / "work"
F = ["event_type", "novelty", "channel", "sign"]
NC = {"price_report", "opinion_forecast", "other"}
CHUNK = 30


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True, cwd=ROOT).stdout


def check_frozen():
    assert R.sha(R.PROMPT_R2) == PROMPT_SHA, "prompt_r2.md changed since the freeze"
    assert R.sha(R.GUIDE_R2) == GUIDE_SHA, "guide_r2.md changed since the freeze"


def state():
    return json.loads(STATE.read_text()) if STATE.exists() else {"cursor": START, "runs": []}


def jl(p):
    return {(r := json.loads(l))["id"]: r for l in open(p, encoding="utf-8") if l.strip()} if p.exists() else {}


def prepare():
    check_frozen()
    st = state()
    if st.get("open_run"):
        print("open run", st["open_run"], "- run collect first"); return
    seen = json.loads(git("show", "origin/main:data/seen_events.json"))
    corpus = R.build_corpus(seen)
    done = set(jl(HERE / "reader_outputs.jsonl"))
    ev = sorted([e for e in seen["events"] if e["factor"] != "market" and e["first_seen"] > st["cursor"]
                 and e["id"] not in done], key=lambda e: e["first_seen"])
    if not ev:
        print("no new events"); return
    run = datetime.now(timezone.utc).strftime("%Y%m%dT%H%MZ")
    d = WORK / run; d.mkdir(parents=True)
    ri = [R.make_input(e, corpus, "reader") for e in ev]
    ai = [R.make_input(e, corpus, "auditor") for e in ev]
    with open(d / "inputs.jsonl", "w", encoding="utf-8") as f:
        for x in ri:
            f.write(json.dumps(asdict(x), ensure_ascii=False) + "\n")
    for k in range(0, len(ev), CHUNK):
        R.write_messages(ri[k:k + CHUNK], d / f"reader_chunk{k // CHUNK}.txt")
        R.write_messages(ai[k:k + CHUNK], d / f"auditor_chunk{k // CHUNK}.txt")
    st["open_run"] = run; st["open_ids"] = [e["id"] for e in ev]; st["open_cursor"] = ev[-1]["first_seen"]
    STATE.write_text(json.dumps(st, indent=1))
    print(json.dumps({"run": run, "events": len(ev), "chunks": (len(ev) + CHUNK - 1) // CHUNK, "dir": str(d)}))


def merged(d, prefix):
    out = {}
    for p in sorted(d.glob(f"{prefix}_chunk*.jsonl")):
        out.update(jl(p))
    return out


def collect():
    check_frozen()
    st = state(); run = st.get("open_run")
    if not run:
        print("nothing open"); return
    d = WORK / run; ids = st["open_ids"]
    inp = {i: R.InputR2(**x) for i, x in jl(d / "inputs.jsonl").items()}
    Rr, A1, A2 = merged(d, "R"), merged(d, "A1"), merged(d, "A2")
    missing = [i for i in ids if i not in Rr or i not in A1 or i not in A2]
    if missing:
        print("missing answers:", missing); return
    dis = [i for i in ids if any(str(A1[i].get(f)) != str(A2[i].get(f)) for f in F)]
    A3 = merged(d, "A3")
    if [i for i in dis if i not in A3]:
        txt = "\n\n=====\n\n".join(_aud_block(d, i) for i in dis)
        (d / "auditor_chunkT.txt").write_text(txt, encoding="utf-8")
        print(json.dumps({"need_A3": len(dis), "file": str(d / "auditor_chunkT.txt")})); return
    now = datetime.now(timezone.utc).isoformat()
    with open(HERE / "reader_outputs.jsonl", "a", encoding="utf-8") as f:
        for i in ids:
            rec = R.reader.to_json(R.validate({k: v for k, v in Rr[i].items() if k != "id"}, inp[i]))
            rec["run"] = run; rec["committed_after"] = now
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    for name, src in (("A1", A1), ("A2", A2), ("A3", A3)):
        with open(HERE / f"auditor_{name}.jsonl", "a", encoding="utf-8") as f:
            for i in ids:
                if i in src:
                    f.write(json.dumps(src[i], ensure_ascii=False) + "\n")
    lab = HERE / "auditor_labels.csv"; new = not lab.exists()
    with open(lab, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id"] + F + ["run"])
        if new:
            w.writeheader()
        for i in ids:
            row = {"id": i, "run": run}
            for fl in F:
                a, b = str(A1[i].get(fl)), str(A2[i].get(fl))
                c = str(A3.get(i, {}).get(fl))
                row[fl] = a if a == b or c == a else b if c == b else ""
            w.writerow(row)
    feed = HERE / "reader_feed.csv"; new = not feed.exists()
    with open(feed, "a", newline="", encoding="utf-8") as f:
        cols = ["published", "detected", "asset", "id", "event_type", "novelty", "channel", "sign", "scheduled",
                "surprise", "call", "headline", "run"]
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        for i in ids:
            r = R.validate({k: v for k, v in Rr[i].items() if k != "id"}, inp[i])
            q = r.novelty == "new" and r.event_type not in NC and int(r.sign) != 0
            w.writerow({"published": inp[i].published, "detected": inp[i].detected, "asset": inp[i].asset, "id": i,
                        "event_type": r.event_type, "novelty": r.novelty, "channel": r.channel, "sign": r.sign,
                        "scheduled": r.scheduled, "surprise": r.surprise, "call": int(r.sign) if q else 0,
                        "headline": inp[i].headline, "run": run})
    st["cursor"] = st["open_cursor"]; st["runs"].append({"run": run, "events": len(ids), "disagreements": len(dis)})
    for k in ("open_run", "open_ids", "open_cursor"):
        st.pop(k)
    STATE.write_text(json.dumps(st, indent=1))
    print(json.dumps({"run": run, "appended": len(ids), "A3": len(dis)}))


def _aud_block(d, i):
    for p in sorted(d.glob("auditor_chunk[0-9]*.txt")):
        for b in p.read_text(encoding="utf-8").split("=====\n"):
            if re.match(rf"\s*ID: {re.escape(i)}\n", b):
                return b.strip()
    raise KeyError(i)


if __name__ == "__main__":
    {"prepare": prepare, "collect": collect}[sys.argv[1]]()
