"""python3 -B -m pytest -q test_feed.py: the data file of a made-up world adds up, and Best MINT's parts repeat its own program's days."""
import json, os
from datetime import date
import pytest
import example, feed as B


@pytest.fixture(scope="module")
def F():
    return example.feed(days=60)


def test_everything_adds_up(F):
    json.dumps(F, allow_nan=False)
    for a in F["accounts"]:
        assert a["days"] == 59 and abs(a["realised"] + a["unrealised"] - a["profit"]) < .02
        assert abs(sum(h["value"] for h in a["holdings"]) - a["value"]) < .05
        assert all(abs(10000 + sum(r[2:5]) - r[1]) < .001 for r in a["series"])
        assert abs(sum(a["by_asset"].values()) - a["profit"]) < .03
        assert abs(sum(d[1] for d in a["daily"]) - a["costs"]) < .02 and abs(sum(d[2] for d in a["daily"]) - a["funding"]) < .02


def test_trades_carry_their_own_reason(F):
    for a in F["accounts"]:
        assert a["trades"]
        for t in a["trades"]:
            assert t["why"] and "nothing changes" not in t["why"]
            if t["decision"] and t["cause"] == "decision" and t["asset"] == "bitcoin" and "contract" in t["market"]:
                assert t["decision"]["held_before"] != t["decision"]["held_after"]
            assert not t["logged"] or a["id"] == "refined_core" or t["logged"][:10] <= t["t"][:10]


def test_unreadable_log_keeps_the_old_figures(F):
    def gone():
        raise B.F.Late("no answer")
    w = {n: gone for n in ("FWD-V1", "FWD-LONG200", "FWD-REFINED", "FWD-COMPARE")} | {"gold price": lambda d: None}
    f = B.build(w, example.W.T0 + 60 * B.ONE, F)
    assert [a["value"] for a in f["accounts"]] == [a["value"] for a in F["accounts"]] and sum("could not be read" in x["text"] for x in f["faults"]) == 4 and not any(s["ok"] for s in f["sources"])


def test_one_market_accounts(F):
    """Bitcoin alone and gold alone in a world with trades: they add up, hold only their own market, and trade when the combined account does."""
    for a in F["accounts"]:
        for view in ("bitcoin", "gold"):
            b, other = a["runs"]["official"][view], "gold" if view == "bitcoin" else "bitcoin"
            assert len(b["series"]) == a["days"] and abs(b["series"][-1][1] - b["value"]) < .01 and abs(b["realised"] + b["unrealised"] - b["profit"]) < .02
            assert abs(sum(h["value"] for h in b["holdings"]) - b["value"]) < .05 and b["exposure_pct"][other] == 0
            assert (b["trades"] or a["id"] == "best_mint" and view == "gold") and all(t["asset"] == view for t in b["trades"] + b["checks"])
            mine = {t["t"] for t in b["trades"] if t["cause"] == "decision"}
            theirs = {t["t"] for t in a["trades"] if t["cause"] == "decision" and t["asset"] == view}
            assert mine == theirs, (a["id"], view, mine ^ theirs)
    best = F["accounts"][-1]
    x, y, z = (best["runs"]["official"][v]["series"] if v else best["series"] for v in ("bitcoin", "gold", None))
    g = lambda s, i: s[i][1] / (s[i - 1][1] if i else 1e4) - 1  # noqa: E731
    assert all(abs(.5 * g(x, i) + .5 * g(y, i) - g(z, i)) < 1e-6 for i in range(len(z)))
