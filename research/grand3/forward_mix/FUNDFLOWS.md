# Fund flows: what is missing and what can honestly fill it (25 December 2026)
A flow is the change of a fund's shares (or of the coins or ounces it holds) from one day to the next. Names and days only here; no value may enter the repository, because the companies forbid redistribution.

## What exists
- **Old collector** (`research/eight/collect.py`, daily, branch ...5zn00n): eight funds from Yahoo's quote service. One good reading on 23 December 10:12 UTC, then "429 Too Many Requests" at every run. Cause: that service wants a session key ("crumb") and refuses shared addresses. Its figures were also undated, so they could not say which day they belong to. It should not be retried.
- **New collector** (`research/collect/funds.py`, daily since 24 December, branch ...sac4s0): IBIT, IAU, GLD, GLDM and ARKB from the companies' own pages, dated.

## Missing, and what I found (each source asked once)
| Fund | Missing | Why | Source tested | Result |
|---|---|---|---|---|
| GLD, GLDM | all days before 23 Dec 2026, any missed run | collector started then | State Street's archive | **filled**: every day since the fund began; equal to the collector on the days both have |
| IBIT | days before 23 Dec; missed runs | page shows one day only | iShares' "latest holdings" file (linked on the fund's page) | **works for the newest day**, sometimes one day behind the page, so it can mend a run missed yesterday; asking for an older day returns the newest. The company's full history file lies on blackrock.com: blocked by this project's network settings |
| IAU | days before 23 Dec; missed runs | page shows one day only | same file | does not exist for this fund (answer 400). Only the page itself |
| ARKB | every day after 15 Dec | the company's file has stood still since then | the file again; the fund's page | file unchanged; ark-funds.com blocked here |
| FBTC, GBTC, BITB | everything | never had a source but Yahoo | pages of Fidelity, Grayscale, Bitwise | all three hosts blocked by this project's network settings, so not judged. Nasdaq's pages: blocked too |
| all trusts | - | - | SEC's EDGAR data interface | blocked here. It would give share counts once a quarter only (10-Q, 10-K), a check, not daily flows |

Nothing was tried around a block.

## Missing for good
IBIT, IAU, ARKB, FBTC, GBTC and BITB before 23 December 2026, unless blackrock.com is allowed (IBIT and IAU). From then on FBTC, GBTC and BITB stay empty until a host is allowed. **So a total of all Bitcoin funds cannot be built; IBIT alone can.** Round I and II found fund flows useless for MINT's decisions, so this is record keeping, not a gap in the trading research.

## If AP wants more
Allow these hosts in the project's cloud environment (Project settings, Cloud environment, Network access, Allowed domains): `www.blackrock.com` (history of IBIT and IAU), `etfs.grayscale.com`, `bitbetf.com`, `digital.fidelity.com`, `www.ark-funds.com`. Whether the last four show a dated daily figure without a login has to be tested after that; no reader was written for pages I could not see.

## The addition
`flows_extra.py fill <folder>` writes `extra-<month>.jsonl` beside the collector's file, each line with fund, day, source, time fetched and `"fills": true`. It only adds fund-days that have no figure, never writes twice, refuses a folder inside the repository, prints no value, and leaves unknown days missing. `flows_extra.py missing <folder>` lists them. Tested on a copy of the private folder: 32 fund-days filled (GLD and GLDM, 1 to 22 December), second run nothing, IBIT filled for the newest day when I hid the collector's own figure. The real folder was not touched.

## Schedule: exact change to propose (branch claude/project-thread-sac4s0, not made)
1. Copy the file unchanged to `research/collect/flows_extra.py`.
2. In the daily fund task, after `python3 -B research/collect/funds.py run /mnt/project-files/fund_sizes`, add the line `python3 -B research/collect/flows_extra.py fill /mnt/project-files/fund_sizes`.
3. Its errors are not urgent: report only if the same fund fails five days in a row.
4. Stop asking Yahoo in `research/eight/collect.py` (branch ...5zn00n): take `funds=funds` out of its list `P`. Its other two collections stay. That file is listed in no frozen test.
