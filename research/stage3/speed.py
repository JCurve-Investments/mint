"""Stage 3A: SPEED-FIRST. If MINT saw each news item L minutes after publication (instead of its real median delay), could it
trade profitably? Sample: MINT's live events from 2026-11-06 (not price-triggered), clustered into 2-hour episodes per asset
(one trade per episode, first event). Train = before 2026-12-01, test = December (stage-2 split; the only period with events).
Directions tested: AI analysis, MINT forecast, always-down (MINT's base rate), and the market's own reaction over [pub, pub+L].
Oracle = perfect direction (gross |move|): the upper bound speed could ever buy, compared with the 0.18% cost.
Limit: publication times come from RSS feeds and cannot be verified independently (stage 2 found no pre-publication rise)."""
import numpy as np, json
from datetime import datetime
from common import *
EV = json.load(open("/home/user/work/mint/data/seen_events.json"))["events"]
start = datetime.fromisoformat("2026-11-06T00:00:00+00:00"); split = datetime.fromisoformat("2026-12-01T00:00:00+00:00")
R = []
for e in EV:
    if e.get("market_triggered"): continue
    tp = datetime.fromisoformat(e["earliest_report"]); td = datetime.fromisoformat(e["first_seen"])
    if tp < start: continue
    an = e.get("analysis") or {}; p = e.get("prediction") or {}; dc = e.get("decision") or {}
    R.append({"s": ASSET[e["asset"]], "tp": tp, "td": td, "ai": {"up": 1, "down": -1}.get(an.get("direction")),
              "mint": {"up": 1, "down": -1}.get(p.get("direction")), "impact": dc.get("impact")})
R.sort(key=lambda r: (r["s"], r["tp"])); ep, last = [], {}
for r in R:
    if r["s"] in last and (r["tp"] - last[r["s"]]).total_seconds() <= 7200: continue
    last[r["s"]] = r["tp"]; ep.append(r)
def go(rows, L, H, src):
    tr, orc = [], []
    for r in rows:
        i0 = idx(r["tp"]); ie = idx(r["td"]) if L == "det" else i0 + L
        if ie + H >= N: continue
        p = PX[r["s"]]
        if src == "react":
            if ie - i0 < 1: continue
            side = int(np.sign(np.log(p[ie] / p[i0]))) or None
        else: side = {"ai": r["ai"], "mint": r["mint"], "down": -1}[src]
        g = abs(np.log(p[ie + H] / p[ie])); orc.append(g)
        if side: x = trade(r["s"], ie, H, side); x is not None and tr.append((ie, x))
    return tr, orc
out = {}
for sub, rows in (("all", ep), ("high_impact", [r for r in ep if r["impact"] == "high"])):
    for L in (0, 1, 5, 15, 60, "det"):
        for H in (15, 60, 240):
            orc = go(rows, L, H, "ai")[1]
            row = {"oracle_gross_bp": round(np.mean(orc) * 1e4, 1) if orc else None, "oracle_share_above_cost": round(np.mean(np.array(orc) > COST), 2) if orc else None}
            for src in ("ai", "mint", "down", "react", "react_rev"):
                s2 = "react" if src.startswith("react") else src; tr, _ = go(rows, L, H, s2)
                if src == "react_rev": tr = [(i, -x - 2 * COST - 2 * FUND_H * H / 60) for i, x in tr]   # opposite side, same costs
                row[src] = {sp: metrics([t for t in tr if (ts(t[0]) < split) == (sp == "train")]) for sp in ("train", "test")}
            out[f"{sub} L={L} H={H}"] = row
json.dump(out, open(D + "speed.json", "w"), indent=1, default=str)
print("episodes:", len(ep), "high-impact:", sum(r["impact"] == "high" for r in ep))
for k, v in out.items():
    if "H=60" not in k and "H=240" not in k: continue
    f = lambda s, sp: (v[s][sp].get("mean_bp"), v[s][sp].get("n"))
    print(k, "| oracle", v["oracle_gross_bp"], v["oracle_share_above_cost"], "| ai", f("ai", "train"), f("ai", "test"), "| react", f("react", "train"), f("react", "test"),
          "| rev", f("react_rev", "train"), f("react_rev", "test"), "| down", f("down", "test"))
