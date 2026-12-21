"""Draw the 200-headline test sample and the development pool (READER_PREREG section 2) and write the inputs.

Outputs (research/v2/reader/data/):
  sample.json            test ids (100 gold + 100 Bitcoin) and development-pool ids
  reader_inputs.jsonl    what the reader sees for each test headline
  dev_inputs.jsonl       the same for the development pool
  labeller_sheet.md      what the hand labeller sees: headline, source, times and up to 15 prior headlines (word overlap)
  mint_baseline.json     MINT's own factor, prediction and novelty flag for each test headline
"""
import hashlib
import json
import random
import sys
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reader  # noqa: E402

SNAPSHOT = HERE / "data" / "seen_events_5c33b9d16.json"
SNAPSHOT_SHA = "0e6f7e441564cd72c8a98b336994cbd84ff5eb1bf24e9668203ba63e36401faa"
SEED = 20261221
CUTOFF = "2026-11-16"


def overlap_candidates(headline, window, k=15):
    q = set(reader.tokens(headline))
    scored, seen = [], set()
    for c in window:
        key = c.title.strip().lower()
        if key in seen:
            continue
        s = len(q & set(reader.tokens(c.title)))
        if s >= 1:
            seen.add(key)
            scored.append((s, c))
    scored.sort(key=lambda x: (-x[0], x[1].time))
    return sorted([c for _, c in scored[:k]], key=lambda c: c.time)


def main():
    raw = SNAPSHOT.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SNAPSHOT_SHA, "snapshot changed"
    seen = json.loads(raw)
    corpus = reader.build_corpus(seen)
    eligible = [e for e in seen["events"] if e["factor"] != "market" and e["first_seen"] >= CUTOFF]
    rng = random.Random(SEED)
    test, dev = [], []
    for asset in ("Gold", "Bitcoin"):
        ids = sorted(e["id"] for e in eligible if e["asset"] == asset)
        pick = set(rng.sample(ids, 100))
        test += [i for i in ids if i in pick]
        dev += [i for i in ids if i not in pick]
    by_id = {e["id"]: e for e in seen["events"]}
    out = HERE / "data"
    (out / "sample.json").write_text(json.dumps({"seed": SEED, "test": test, "dev": dev}, indent=1))

    for name, ids in (("reader_inputs.jsonl", test), ("dev_inputs.jsonl", dev)):
        with open(out / name, "w", encoding="utf-8") as f:
            for i in ids:
                f.write(json.dumps(asdict(reader.make_input(by_id[i], corpus)), ensure_ascii=False) + "\n")

    lines = ["# Labeller sheet (hand labels are written in labels.csv; reader output is not visible here)", ""]
    base = {}
    for n, i in enumerate(test, 1):
        e = by_id[i]
        src = e["sources"][0] if e.get("sources") else {}
        lines.append(f"## {n}. {i} | {e['asset']} | {src.get('organisation')} ({src.get('kind')})")
        lines.append(f"**{e['title']}**  ")
        lines.append(f"published {str(e.get('earliest_report'))[:16]} | seen {e['first_seen'][:16]}")
        for c in overlap_candidates(e["title"], reader.prior_window(corpus, e["first_seen"])):
            lines.append(f"- [{c.time[5:16]}] {c.title}")
        lines.append("")
        pred = (e.get("prediction") or {}).get("direction")
        dec = e.get("decision") or {}
        base[i] = {"factor": e["factor"], "prediction": pred,
                   "is_new_event": dec.get("is_new_event", True) if dec else True}
    (out / "labeller_sheet.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "mint_baseline.json").write_text(json.dumps(base, indent=1))
    print(len(test), "test,", len(dev), "dev")


if __name__ == "__main__":
    main()
