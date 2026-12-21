"""Tests for the gold Scout's direct feeds and 1-day news window (run: python -m pytest test_gold_feeds.py)."""
from datetime import datetime, timezone

import common
import gold_scout

NOW = datetime(2026, 11, 1, 12, 0, tzinfo=timezone.utc)


def test_kitco_digest_reads_kitco_and_approved_wire_only():
    kept, rejected = common.read_kitco_digest("Gold", 24, NOW, common.FOLDER / "test_data" / "sample_kitco_digest.html")
    assert kept, "the sample page has fresh gold stories"
    assert {s["organisation"] for s in kept} <= {"Kitco News", "Reuters"}
    assert all(s["age_hours"] <= 24 for s in kept)
    assert all(s["link"].startswith("https://www.kitco.com/") for s in kept)
    assert any("too old" in s["reason"] for s in rejected)


def test_kitco_digest_missing_json_is_a_clear_error(tmp_path):
    f = tmp_path / "page.html"
    f.write_text("<html>no data</html>")
    try:
        common.read_kitco_digest("Gold", 24, NOW, f)
    except RuntimeError as e:
        assert "Kitco" in str(e)
    else:
        raise AssertionError("expected an error")


def test_topic_free_feed_keeps_fed_releases_without_the_word_gold():
    path = common.FOLDER / "test_data" / "sample_fed_monetary.xml"
    url = "https://www.federalreserve.gov/feeds/press_monetary.xml"
    strict, _ = common.read_official_feed("Gold", "Fed", url, 24, NOW, path)
    free, _ = common.read_official_feed("Gold", "Fed", url, 24, NOW, path, topic_free=True)
    assert len(free) > len(strict)


def test_one_day_window_when_searched_every_run():
    assert gold_scout.NEWS_MAX_AGE_HOURS == 24
    report = gold_scout.run(test_mode=True, weekly=True, max_age_hours=24)
    direct = [g for g in report["weekly_news"] if g["name"].endswith("(direct feeds)")]
    assert {g["id"] for g in direct} == {"G1", "G2", "G5"}
    assert all(s["age_hours"] <= 24 for g in report["weekly_news"] for s in g["kept"])
    assert all(g["error"] is None for g in direct)
