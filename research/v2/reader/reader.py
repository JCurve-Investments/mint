"""MINT V2 news reader: turns one headline into a structured event record.

The reader measures; it does not forecast. Deterministic parts (source tier, numbers, novelty candidates, move since
publication) are computed here. Event type, novelty, mechanism, scheduled and surprise come from one fixed prompt
(prompt.md) sent to a language model backend. Every answer is validated against the enums below.

Research only. Nothing here is imported by the live system.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import urllib.request
from collections import Counter
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROMPT_PATH = HERE / "prompt.md"

EVENT_TYPES = (
    "monetary_policy", "macro_data", "fiscal_political", "geopolitical", "regulation_legal", "security_failure",
    "fund_flows", "official_gold", "adoption_corporate", "physical_supply_demand", "market_structure",
    "price_report", "opinion_forecast", "other",
)
NON_EVENTS = ("price_report", "opinion_forecast", "other")
NOVELTY = ("new", "repeat")
CHANNELS = (
    "rates_liquidity", "usd", "risk_sentiment", "inflation_hedge", "official_demand", "investment_flows",
    "adoption_access", "security_trust", "physical_supply_demand", "none",
)
SURPRISE = ("above", "below", "inline", "none")

# ---------------------------------------------------------------- source tier
TIER_PRIMARY = {"US Securities and Exchange Commission", "Federal Reserve (Bluesky)", "European Central Bank (Bluesky)",
                "World Gold Council", "Binance announcements (Telegram)", "Donald Trump (Truth Social)"}
TIER_WIRE = {"Reuters", "Bloomberg", "Wall Street Journal", "Financial Times", "Associated Press", "CNBC", "BBC",
             "Barron's", "MarketWatch", "The Guardian"}
TIER_SPECIALIST = {"Kitco News", "CoinDesk", "The Block", "Decrypt"}


def source_tier(organisation: str, kind: str) -> str:
    """primary = the organisation that made the news; wire = general financial press; specialist = asset press;
    aggregator = social relays (Whale Alert, Watcher.Guru) and anything unknown."""
    if organisation in TIER_PRIMARY or kind in ("official", "data"):
        return "primary"
    if organisation in TIER_WIRE:
        return "wire"
    if organisation in TIER_SPECIALIST:
        return "specialist"
    return "aggregator"


# ---------------------------------------------------------------- numbers
_NUM = re.compile(
    r"(?P<cur>[$€£])?\s?(?P<val>\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s?(?P<mult>k|K|bn|billion|million|mln|m|M|trillion|tn)?"
    r"\s?(?P<unit>%|percent|bps|basis points|bp|tonnes|tons|t\b|oz|ounces|BTC|bitcoin)?"
)


def extract_numbers(text: str) -> list[dict]:
    out = []
    for m in _NUM.finditer(text):
        val = m.group("val")
        if not (m.group("cur") or m.group("mult") or m.group("unit")):
            # a bare number: keep only if it looks like a price level or count, not a year or list index
            v = float(val.replace(",", ""))
            if 1990 <= v <= 2100 or v < 10:
                continue
        out.append({"text": m.group(0).strip(), "value": float(val.replace(",", "")),
                    "currency": m.group("cur"), "multiplier": m.group("mult"), "unit": m.group("unit")})
    return out


# ---------------------------------------------------------------- novelty candidates (TF-IDF over the prior 7 days)
_STOP = set("a an the of to in on for and or as at by with from is are was be its it this that after amid over into vs "
            "new says said say up down more than ahead s report reports -".split())


def tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9$]+", text.lower())
    return [w for w in words if w not in _STOP and len(w) > 1]


@dataclass
class CorpusItem:
    title: str
    time: str       # ISO time MINT saw it
    asset: str
    origin: str     # event id or "removed:<id>"


def build_corpus(seen: dict) -> list[CorpusItem]:
    items = []
    for e in seen["events"]:
        for s in e.get("sources", []):
            items.append(CorpusItem(s.get("title") or e["title"], s.get("found_at") or e["first_seen"], e["asset"], e["id"]))
    for r in seen.get("removed", []):
        asset = "Gold" if r["id"].startswith("GOLD") else "Bitcoin"
        items.append(CorpusItem(r["title"], r["removed_at"], asset, "removed:" + r["id"]))
    items.sort(key=lambda x: x.time)
    return items


def prior_window(corpus: list[CorpusItem], t0: str, days: int = 7) -> list[CorpusItem]:
    t = datetime.fromisoformat(t0)
    lo = (t - timedelta(days=days)).isoformat()
    return [c for c in corpus if lo <= c.time < t0]


def tfidf_candidates(headline: str, window: list[CorpusItem], k: int = 8) -> list[CorpusItem]:
    if not window:
        return []
    docs = [tokens(c.title) for c in window]
    df = Counter(w for d in docs for w in set(d))
    n = len(docs) + 1

    def vec(ws):
        tf = Counter(ws)
        v = {w: (1 + math.log(c)) * math.log(n / (1 + df.get(w, 0))) for w, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {w: x / norm for w, x in v.items()}

    q = vec(tokens(headline))
    scored = []
    seen_titles = set()
    for c, d in zip(window, docs):
        dv = vec(d)
        s = sum(q.get(w, 0) * x for w, x in dv.items())
        key = c.title.strip().lower()
        if s > 0 and key not in seen_titles:
            seen_titles.add(key)
            scored.append((s, c))
    scored.sort(key=lambda x: (-x[0], x[1].time))
    return [c for _, c in scored[:k]]


# ---------------------------------------------------------------- move since publication
def move_since_publication(points: list, published: str, detected: str) -> float | None:
    """Percent change between the hourly price nearest publication and the one nearest detection, or None."""
    if not points:
        return None

    def at(ts):
        t = datetime.fromisoformat(ts).timestamp()
        best = min(points, key=lambda p: abs(p[0] / 1000 - t) if isinstance(p, (list, tuple)) else 1e18)
        if abs(best[0] / 1000 - t) > 2 * 3600:
            return None
        return best[1]

    a, b = at(published), at(detected)
    if a is None or b is None or a == 0:
        return None
    return round(100 * (b / a - 1), 3)


# ---------------------------------------------------------------- record
@dataclass
class ReaderInput:
    id: str
    asset: str
    headline: str
    source: str
    source_tier: str
    published: str
    detected: str
    prior_headlines: list[dict] = field(default_factory=list)   # [{"time":..., "title":...}]


@dataclass
class EventRecord:
    id: str
    asset: str
    headline: str
    source_tier: str
    numbers: list
    event_type: str | None = None
    novelty: str | None = None
    channel: str | None = None
    sign: int | None = None
    scheduled: bool | None = None
    surprise: str | None = None
    rationale: str = ""
    valid: bool = False
    errors: list = field(default_factory=list)
    move_since_publication_pct: float | None = None


def make_input(event: dict, corpus: list[CorpusItem], k: int = 8) -> ReaderInput:
    src = event["sources"][0] if event.get("sources") else {"organisation": "unknown", "kind": "news"}
    window = prior_window(corpus, event["first_seen"])
    cands = tfidf_candidates(event["title"], window, k)
    return ReaderInput(
        id=event["id"], asset=event["asset"], headline=event["title"], source=src.get("organisation", "unknown"),
        source_tier=source_tier(src.get("organisation", ""), src.get("kind", "")),
        published=event.get("earliest_report") or src.get("published") or event["first_seen"],
        detected=event["first_seen"],
        prior_headlines=[{"time": c.time[:16].replace("T", " "), "title": c.title} for c in cands],
    )


def render_user_message(inp: ReaderInput) -> str:
    lines = [f"ID: {inp.id}", f"Asset: {inp.asset}", f"Headline: {inp.headline}",
             f"Source: {inp.source} ({inp.source_tier})", f"Published (UTC): {inp.published[:16].replace('T', ' ')}",
             f"Seen by MINT (UTC): {inp.detected[:16].replace('T', ' ')}",
             "Most similar headlines MINT saw in the 7 days before (oldest first):"]
    prior = sorted(inp.prior_headlines, key=lambda p: p["time"])
    lines += [f"- [{p['time']}] {p['title']}" for p in prior] or ["- (none)"]
    return "\n".join(lines)


def prompt_text() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def prompt_sha256() -> str:
    return hashlib.sha256(PROMPT_PATH.read_bytes()).hexdigest()


def validate(raw: dict | str, inp: ReaderInput) -> EventRecord:
    rec = EventRecord(id=inp.id, asset=inp.asset, headline=inp.headline, source_tier=inp.source_tier,
                      numbers=extract_numbers(inp.headline))
    if isinstance(raw, str):
        m = re.search(r"\{.*\}", raw, re.S)
        try:
            raw = json.loads(m.group(0)) if m else {}
        except json.JSONDecodeError:
            raw = {}
    errs = []

    def pick(key, allowed):
        v = raw.get(key)
        if isinstance(v, str):
            v = v.strip().lower()
        if v not in allowed:
            errs.append(f"{key}={v!r}")
            return None
        return v

    rec.event_type = pick("event_type", EVENT_TYPES)
    rec.novelty = pick("novelty", NOVELTY)
    rec.channel = pick("channel", CHANNELS)
    s = raw.get("sign")
    try:
        s = int(s)
    except (TypeError, ValueError):
        s = None
    if s not in (-1, 0, 1):
        errs.append(f"sign={raw.get('sign')!r}")
        s = None
    rec.sign = s
    sch = raw.get("scheduled")
    rec.scheduled = sch if isinstance(sch, bool) else None
    rec.surprise = pick("surprise", SURPRISE)
    rec.rationale = str(raw.get("rationale", ""))[:300]
    rec.errors = errs
    rec.valid = not errs
    return rec


# ---------------------------------------------------------------- backends
def _post(url, headers, body, timeout=60):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def call_groq(inp: ReaderInput, model: str = "openai/gpt-oss-120b") -> str:
    key = os.environ["GROQ_API_KEY"]
    body = {"model": model, "temperature": 0, "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": prompt_text()},
                         {"role": "user", "content": render_user_message(inp)}]}
    out = _post("https://api.groq.com/openai/v1/chat/completions",
                {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, body)
    return out["choices"][0]["message"]["content"]


def call_anthropic(inp: ReaderInput, model: str = "claude-haiku-5-5") -> str:
    key = os.environ["ANTHROPIC_API_KEY"]
    body = {"model": model, "max_tokens": 400, "temperature": 0, "system": prompt_text(),
            "messages": [{"role": "user", "content": render_user_message(inp)}]}
    out = _post("https://api.anthropic.com/v1/messages",
                {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"}, body)
    return "".join(b.get("text", "") for b in out["content"])


def load_replay(path: Path) -> dict:
    answers = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            d = json.loads(line)
            answers[d["id"]] = d
    return answers


def read(inp: ReaderInput, backend: str = "replay", replay: dict | None = None, points: list | None = None) -> EventRecord:
    if backend == "replay":
        raw = (replay or {}).get(inp.id, {})
    elif backend == "groq":
        raw = call_groq(inp)
    elif backend == "anthropic":
        raw = call_anthropic(inp)
    else:
        raise ValueError(backend)
    rec = validate(raw, inp)
    rec.move_since_publication_pct = move_since_publication(points or [], inp.published, inp.detected)
    return rec


def to_json(rec: EventRecord) -> dict:
    return asdict(rec)
