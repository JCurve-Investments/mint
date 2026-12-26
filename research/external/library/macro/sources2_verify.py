"""Second look at the forecaster survey (SPF): the Philadelphia Fed's own release page for each
survey, 2020 to 2025 Q2, against the history file in the library. No page after the cut is read.
Run: python3 sources2_verify.py   (needs spf.parquet from sources2.py)"""
import html, json, os, re, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import pit
from net import OUT, get

URL = "https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/spf-q{}-{}"
DATE = (r"\b\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* [’']\d{2}\b"
        r"|(?:January|February|March|May|June|August|November) \d{1,2}, \d{4}")


def main():
    s = pit.load(f"{OUT}/spf.parquet")
    s["survey"] = pd.to_datetime(s.vintage.astype(str)).dt.to_period("Q").astype(str)
    s["quarter"] = s.event_time.dt.tz_localize(None).dt.to_period("Q").astype(str)
    level = s.set_index(["series_id", "survey", "quarter"]).value
    out = {"values": 0, "values_differ": 0, "dates": 0, "dates_differ": 0, "surveys": 0}
    surveys = [str(p) for p in pd.period_range("2020Q1", "2025Q2", freq="Q")]
    with ThreadPoolExecutor(4) as pool:
        pages = list(pool.map(lambda x: get(URL.format(x[-1], x[:4])).decode("utf8", "replace"), surveys))
    for survey, t in zip(surveys, pages):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<(script|style).*?</\1>|<[^>]+>", " ", t)))
        at = t.index("Quarterly data:")
        rows = re.findall(r"(\d{4}):Q(\d) (\S+) (\S+) (\S+) (\S+)", t[at:at + 500])[:5]
        assert len(rows) == 5, survey
        out["surveys"] += 1
        said = pd.to_datetime(re.search(DATE, t).group(0).replace("’", "20").replace("'", "20"))
        out["dates"] += 1
        out["dates_differ"] += str(said.date()) != str(s[s.survey == survey].vintage.iloc[0])[:10]
        for y, q, _, growth, _, jobless in rows:
            k = f"{y}Q{q}"
            gdp = level["spf.RGDP", survey]
            grown = 100 * ((gdp[k] / gdp[str(pd.Period(k) - 1)]) ** 4 - 1)
            for shown, held in ((growth, grown), (jobless, level["spf.UNEMP", survey, k])):
                out["values"] += 1
                out["values_differ"] += int(abs(float(shown) - held) > .0501)   # pages show one decimal
    print(out)
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources2_check.json")
    j = json.load(open(here)); j["spf_vs_release_pages"] = out
    text = json.dumps(j, indent=1)
    open(here, "w").write(text)


if __name__ == "__main__":
    main()
