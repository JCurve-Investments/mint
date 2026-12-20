"""Builds the initial per-asset models (paper/unified_btc_model.json, paper/unified_gold_model.json) and the frozen
per-asset rule challengers (paper/unified_split_shadow.json) from the gate journal on origin/main. Run from the repo root:
    git show origin/main:paper/validation/gates/opportunities.json > /tmp/journal.json
    python3 research/split/make_split.py /tmp/journal.json
"""
import json, sys
from datetime import datetime, timezone
sys.path.insert(0, ".")
from paper import unified_learn as L

j = json.load(open(sys.argv[1]))
rows = [r for r in j["items"].values() if r.get("trade") and r["trade"].get("net_pct") is not None]
now = datetime.now(timezone.utc).isoformat()
for asset, tag, path in (("Bitcoin", "b1-initial", "paper/unified_btc_model.json"), ("Gold", "g1-initial", "paper/unified_gold_model.json")):
    m = L.fit_asset(rows, asset, tag)
    json.dump({"note": f"Unified Model, {asset} portfolio. 'initial' is used until a later candidate is VALIDATED on unseen {asset} "
                       "forecasts AND its id is added to 'approved' (or auto_adopt is true). Only a person edits this file.",
               "initial": tag, "approved": [], "auto_adopt": False, "built": now, "models": {tag: m}}, open(path, "w"), indent=1)
    print(asset, "intercept", m["intercept"], {f: (w, m["sharing"][f]["mode"]) for f, w in zip(m["features"], m["weights"]) if w})
json.dump({"note": "Frozen per-asset rule challengers for UB and UG, chosen from the 17 Nov - 19 Dec analysis "
                   "(research/profit). Scored only on forecasts made after frozen_at, against each portfolio's live model on the "
                   "same forecasts, by paper/unified_review.py. Never traded; never adopted without an advantage on unseen data "
                   "and the owner's approval.",
           "frozen_at": now, "fresh_max_news_age_min": 60,
           "rules": {"R0-every-forecast": "Take every forecast in MINT's direction, standard target and stop (the plain baseline).",
                     "R1-reversal": "Only forecasts that go against the last 24 hours' price trend (reversal calls).",
                     "R2-hold-to-end": "Every forecast, no target or stop: hold to the end of the forecast window.",
                     "R3-fresh": "Only forecasts whose news is at most 60 minutes old.",
                     "R4-fresh-reversal-hold": "Fresh (60 min) reversal calls, held to the end of the window."}},
          open("paper/unified_split_shadow.json", "w"), indent=1)
