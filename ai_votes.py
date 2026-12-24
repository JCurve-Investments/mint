"""
MINT AI vote log
================
A diary of what the AI news reader said BEFORE MINT's own rules could change it, and exactly when.

Why: MINT lets similar past events overrule the AI's direction (decision.past_events_disagree). To find out later
whether the AI's first opinion is worth anything, both opinions and the true times must be saved as they happen.

One line per AI answer (or failed question) goes to data/ai_votes/<YYYY-MM>.jsonl. Lines are only ever added.
Nothing in MINT reads this file: it can not change a prediction, an alert or a paper trade. If writing fails, MINT
carries on without it.

Times (all UTC): asked and answered come from the clock at that moment. run_time is the start of the run, which is what
the event itself stores. published is what the source stated; found is when MINT first saw the story.
"""

import json
from datetime import datetime, timedelta, timezone

from supervisor import data_folder, parse_time

FIELDS = ("direction", "expected_direction", "is_new_event", "event_date", "send_alert", "impact", "summary",
          "what_past_events_show", "why", "watch_next", "direction_reason", "reason")


def clock():
    return datetime.now(timezone.utc)


def last_price(asset, now):
    """The newest saved hourly price at or before now, its time, and the change over the 24 hours before it."""
    path = data_folder(False) / f"price_history_{asset.lower()}.json"
    points = [p for p in json.loads(path.read_text(encoding="utf-8"))["points"] if p[0] <= now.timestamp() * 1000]
    if not points:
        return {}
    t, price = points[-1]
    day = timedelta(days=1).total_seconds() * 1000
    old = [p for p in points if t - day - 2 * 3600 * 1000 <= p[0] <= t - day]
    return {"price": price, "price_time": datetime.fromtimestamp(t / 1000, timezone.utc).isoformat(),
            "move_24h": round((price / old[-1][1] - 1) * 100, 3) if old else None}


def record(step, ev, asked, run_time, model=None, answer=None, before=None, after=None, why=None, error=None):
    """Add one line. before and after are MINT's stored direction before and after this answer was handled."""
    try:
        answered = clock()
        similar = [s["d1"] for s in ((ev.get("prediction") or {}).get("similar") or []) if s.get("d1") is not None]
        sources = [{k: s.get(k) for k in ("organisation", "kind", "published", "found_at")} for s in ev["sources"]]
        published = [parse_time(s["published"]) for s in sources if s["published"]]
        row = {"v": 1, "step": step, "event": ev["id"], "asset": ev["asset"], "factor": ev["factor"],
               "title": ev["title"], "asked": asked.isoformat(), "answered": answered.isoformat(),
               "run_time": run_time.isoformat(), "first_seen": ev.get("first_seen"),
               "first_published": min(published).isoformat() if published else None, "sources": sources, "model": model,
               "raw": {k: answer[k] for k in FIELDS if k in answer} if answer else None,
               "before": before, "after": after, "handling": why, "similar_moves": similar,
               "error": str(error)[:200] if error else None}
        try:
            row.update(last_price(ev["asset"], answered))
        except Exception as e:
            row["price_error"] = str(e)[:100]
        folder = data_folder(False) / "ai_votes"
        folder.mkdir(exist_ok=True)
        with open(folder / f"{answered:%Y-%m}.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"   (AI vote log not written: {e})")
