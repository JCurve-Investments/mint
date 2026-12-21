"""MINT V2-R2 news reader: V2-R1 plus the seven fixes in R2_PREREG.md section 1.

Differences from reader.py (which stays unchanged):
- context: every same-asset headline MINT saw in the 7 days before detection (identical titles collapsed), plus the 8 most
  similar cross-asset headlines (reader) or every cross-asset headline sharing >= 2 content words (auditor);
- timing: publication, detection and the gap in hours; prior headlines tagged [same session] (Bitcoin: UTC day; gold: the
  24 h starting 23:00 UTC), judged by each prior headline's own publication time;
- rules: prompt_r2.md (reader) and guide_r2.md (auditors) carry the same definitions.
Validation and backends are shared with reader.py.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reader  # noqa: E402

PROMPT_R2 = HERE / "prompt_r2.md"
GUIDE_R2 = HERE / "guide_r2.md"


@dataclass
class Item:
    title: str
    seen: str        # when MINT saw it
    published: str   # source publication time (falls back to seen)
    asset: str


def build_corpus(seen: dict) -> list[Item]:
    out = []
    for e in seen["events"]:
        for s in e.get("sources", []):
            t_seen = s.get("found_at") or e["first_seen"]
            out.append(Item(s.get("title") or e["title"], t_seen, s.get("published") or t_seen, e["asset"]))
    for r in seen.get("removed", []):
        out.append(Item(r["title"], r["removed_at"], r["removed_at"], "Gold" if r["id"].startswith("GOLD") else "Bitcoin"))
    out.sort(key=lambda x: x.seen)
    return out


def session_key(asset: str, iso: str) -> str:
    t = datetime.fromisoformat(iso)
    if asset == "Gold":
        t = t + timedelta(hours=1)   # session starting 23:00 UTC belongs to the next calendar day
    return t.date().isoformat()


def _window(corpus, t0, days=7):
    lo = (datetime.fromisoformat(t0) - timedelta(days=days)).isoformat()
    return [c for c in corpus if lo <= c.seen < t0]


def _dedupe(items):
    seen, out = set(), []
    for c in items:
        k = c.title.strip().lower()
        if k not in seen:
            seen.add(k)
            out.append(c)
    return out


def _content(title):
    return set(reader.tokens(title)) - {"gold", "bitcoin", "btc", "price", "prices", "crypto"}


@dataclass
class InputR2:
    id: str
    asset: str
    headline: str
    source: str
    source_tier: str
    published: str
    detected: str
    gap_hours: float
    prior_same_asset: list = field(default_factory=list)   # [{"seen","title","same_session"}]
    prior_cross_asset: list = field(default_factory=list)


def make_input(event: dict, corpus: list[Item], mode: str = "reader") -> InputR2:
    src = event["sources"][0] if event.get("sources") else {"organisation": "unknown", "kind": "news"}
    pub = event.get("earliest_report") or src.get("published") or event["first_seen"]
    det = event["first_seen"]
    gap = round((datetime.fromisoformat(det) - datetime.fromisoformat(pub)).total_seconds() / 3600, 1)
    w = _window(corpus, det)
    own_key = session_key(event["asset"], pub)
    same = _dedupe([c for c in w if c.asset == event["asset"]])
    cross = [c for c in w if c.asset != event["asset"]]
    if mode == "reader":
        legacy = [reader.CorpusItem(c.title, c.seen, c.asset, "") for c in cross]
        top = {x.title for x in reader.tfidf_candidates(event["title"], legacy, 8)}
        cross = _dedupe([c for c in cross if c.title in top])
    else:
        q = _content(event["title"])
        cross = _dedupe([c for c in cross if len(q & _content(c.title)) >= 2])

    def row(c):
        return {"seen": c.seen[:16].replace("T", " "), "title": c.title,
                "same_session": session_key(event["asset"], c.published) == own_key}

    return InputR2(event["id"], event["asset"], event["title"], src.get("organisation", "unknown"),
                   reader.source_tier(src.get("organisation", ""), src.get("kind", "")), pub, det, gap,
                   [row(c) for c in same], [row(c) for c in cross])


def render(inp: InputR2) -> str:
    lines = [f"ID: {inp.id}", f"Asset: {inp.asset}", f"Headline: {inp.headline}",
             f"Source: {inp.source} ({inp.source_tier})",
             f"Published (UTC): {inp.published[:16].replace('T', ' ')}",
             f"Seen by MINT (UTC): {inp.detected[:16].replace('T', ' ')}  (gap {inp.gap_hours} h)",
             f"Every {inp.asset} headline MINT saw in the 7 days before (oldest first):"]
    lines += [f"- [{p['seen']}]{' [same session]' if p['same_session'] else ''} {p['title']}"
              for p in inp.prior_same_asset] or ["- (none)"]
    other = "Gold" if inp.asset == "Bitcoin" else "Bitcoin"
    lines.append(f"Related {other} headlines in the same 7 days:")
    lines += [f"- [{p['seen']}] {p['title']}" for p in inp.prior_cross_asset] or ["- (none)"]
    return "\n".join(lines)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(raw, inp: InputR2):
    legacy = reader.ReaderInput(inp.id, inp.asset, inp.headline, inp.source, inp.source_tier, inp.published, inp.detected)
    return reader.validate(raw, legacy)


def call_groq(inp: InputR2, model: str = "openai/gpt-oss-120b") -> str:
    body = {"model": model, "temperature": 0, "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": PROMPT_R2.read_text(encoding="utf-8")},
                         {"role": "user", "content": render(inp)}]}
    out = reader._post("https://api.groq.com/openai/v1/chat/completions",
                       {"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}", "Content-Type": "application/json"}, body)
    return out["choices"][0]["message"]["content"]


def write_messages(inputs: list[InputR2], path: Path):
    path.write_text("\n\n=====\n\n".join(render(i) for i in inputs), encoding="utf-8")


def to_json(inp: InputR2) -> dict:
    return asdict(inp)
