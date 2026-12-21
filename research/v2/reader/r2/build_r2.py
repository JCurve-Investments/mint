"""Build V2-R2 inputs from the frozen snapshot (R2_PREREG sections 2-4).

Writes r2/data/: test_ids.json (121 fresh development-pool headlines), reader_inputs.jsonl (all 410 news events 9 Nov-21 Dec,
for PR-1; includes the 121), auditor_inputs.jsonl (the 121, auditor context).
"""
import hashlib, json, sys
from dataclasses import asdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import reader_r2 as R  # noqa: E402

SNAP = ROOT / "data" / "seen_events_5c33b9d16.json"
SNAP_SHA = "0e6f7e441564cd72c8a98b336994cbd84ff5eb1bf24e9668203ba63e36401faa"


def main():
    raw = SNAP.read_bytes(); assert hashlib.sha256(raw).hexdigest() == SNAP_SHA
    seen = json.loads(raw)
    corpus = R.build_corpus(seen)
    sample = json.loads((ROOT / "data" / "sample.json").read_text())
    checked = {json.loads(l)["id"] for l in open(ROOT / "data" / "dev15_outputs.jsonl")}
    test = [i for i in sample["dev"] if i not in checked]
    events = sorted([e for e in seen["events"] if e["factor"] != "market"], key=lambda e: e["first_seen"])
    by = {e["id"]: e for e in events}
    out = HERE / "data"
    (out / "test_ids.json").write_text(json.dumps({"test_fresh_pool": test, "n": len(test)}, indent=1))
    with open(out / "reader_inputs.jsonl", "w", encoding="utf-8") as f:
        for e in events:
            f.write(json.dumps(asdict(R.make_input(e, corpus, "reader")), ensure_ascii=False) + "\n")
    with open(out / "auditor_inputs.jsonl", "w", encoding="utf-8") as f:
        for i in test:
            f.write(json.dumps(asdict(R.make_input(by[i], corpus, "auditor")), ensure_ascii=False) + "\n")
    print(len(test), "test;", len(events), "reader inputs")


if __name__ == "__main__":
    main()
