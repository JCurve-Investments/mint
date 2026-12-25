# Economic information with the time it became public
Paper research. Nothing here tests a trade. Every row in the store carries its release time, and nothing released from 1 July 2025 is in it. Figures are in `information.csv`, `encompassing.csv`, `verification.csv`, `consensus_timing.csv`; sources and links are in `catalogue.csv`.

## Answer
- **MINT can now ask "what was known at time t?"** for the main US releases (most from 1994 to 2001 on, jobless claims from 2009, GDP growth from 2014), for Fed texts from 2000 and for Treasury releases by the minute from 2018. All store files pass the schema and the "never a later row" test.
- **The missing piece, what people expected, exists for free.** A survey consensus covers 2007 to April 2025. We proved from dated public saves that it was almost always fixed before the release, but only for 11 months of 2019-20 and 6 months of 2025. Outside those windows the time stamp is our inference.
- **It cannot be redistributed.** The values belong to Forex Factory and Trading Economics. They stay outside the repo.
- Earlier MINT work found that the price move is over within a minute. Better expectations do not reopen that question.

## Usable expectation before each release
Events up to June 2025. "Cut" is how much smaller the average miss is than simply repeating the last value, without 2020-21. The bracket is a 95% range.

| Release | Survey consensus (inferred stamp) | Cleveland Fed or GDPNow (day stamp) | Kalshi, one hour before (exact stamp) |
|---|---|---|---|
| CPI, month | 219 from 2007, cut 65% (59 to 70) | 133 from June 2014, cut 58% (49 to 67) | 30 from 2023, cut 58% (34 to 73) |
| Core CPI | 219 from 2007, cut 17% (4 to 28) | 133 from 2014, cut 3% (-17 to 19) | 28 from 2023, cut 22% (-9 to 46) |
| Core PCE | 218 from 2007, cut 48% (38 to 57) | 133 from 2014, cut 33% (17 to 45) | 5, too few |
| Payrolls | 220 from 2007, cut 29% (20 to 39) | none | 26 from April 2023, cut 22% (-8 to 46) |
| Unemployment | 220 from 2007, cut 13% (5 to 21) | none | 28 from 2023, no cut (-24 to 18) |
| Jobless claims | 826 from June 2009, cut 12% (8 to 16) | none | not used |
| Retail sales | 219 from 2007, cut 54% (47 to 60) | none | none |
| GDP, first estimate | 41 from 2015, cut 59% (45 to 69) | GDPNow 36 from July 2016, cut 62% (44 to 74) | not fetched |
| Fed decision | 145 from 2007, not scored | none | 18 from May 2023: favourite right 17 times |

In bits, the consensus is worth about 1.4 for CPI, 1.2 for retail sales, 0.9 for core PCE, 0.5 for payrolls and 0.3 for core CPI and unemployment.

## Which sources really differ
- **The two calendars are one source.** Their misses move together (.92 to .997).
- **Cleveland's core CPI nowcast is a 12-month average** (misses move together .997). It adds nothing. Its headline CPI nowcast is good, but slightly worse than the consensus.
- **Kalshi adds most against Cleveland**: the best mix puts about 73% (error 15) on Kalshi for CPI. For core CPI it also leads the consensus (weight 77%, error 25), but on 26 events and among some 50 comparisons. This is a lead, not a finding.
- **GDPNow beats the consensus** on the same 27 quarters (.52 against .65 points; best weight on GDPNow 83%, error 18). The sample is small.
- The St. Louis Fed nowcast is hardly better than the last value.

## Was the consensus fixed before the release?
| Archive | US events | Last save before release equals the final value | Main releases |
|---|---|---|---|
| Forex Factory, saved each midnight UTC, Nov 2019 to Oct 2020 | 734 | 95.4% | 96.1% of 154 |
| Trading Economics, saved hourly, Jan to June 2025 | 698 | 91.5% | 96.6% of 116 |

- The save times are believable: a result shows before its event in 0 of 7,340 and 1 of 6,083 rows.
- The late changes went towards the result 39 times and away 24 times. A few may have been typed in after the release. So up to 4% of main events could carry a small look-ahead.
- Old forecasts are not rewritten: 2 of 3,169 differ between a scrape of March 2023 and one of April 2025.
- Commit times can in principle be set by hand, so the first check matters most.

## Accuracy and traps found
- First values from ALFRED match the original releases in all but 1 payroll, 1 claims and 1 PCE figure (1,989 checked). In the payroll and claims cases two other sources agree against ALFRED. ALFRED also lacks the claims release of 22 March 2018.
- **PCE prices came out at 10:00, not 08:30, on ten days** since 2014. Corrected. Days before 2010 are unknown.
- **Treasury marks New York times as UTC.** All 30 refunding statements since 2018 prove it. Corrected. Before 2018 only the day is real.
- The long Forex Factory file has wrong times of day. Use its dates only.
- The minute of 81 Fed statements matches the printed page in every case. The other 74 of 213 statements carry the usual hour, marked "inferred".
- Kalshi's settled value matches in 158 of 159 cases. One core PCE event (November 2024) differs.
- Revisions matter: since 2019 the first payroll figure typically (median) differs by 58,000 from the one known in June 2025.
- Not verified by a second source, so not "verified" under our rule: Federal Register dates, St. Louis nowcast, Michigan, yields and breakevens, speeches, minutes, press releases as a whole. Old Cleveland values could not be compared with a copy of their time; only 302 recent ones were. Its file starts in August 2013, but the public page opened on 20 May 2014, so earlier rows are not used.

## Added on 25 December, after AP allowed five more hosts
| Source | Loaded | Check |
|---|---|---|
| Survey of Professional Forecasters | 6,858 forecasts from 140 surveys, August 1990 to May 2025, day stamp | 220 values and 22 release dates against the bank's own release pages (2020 on): none differ |
| GDPNow, the Atlanta Fed's archive | 1,697 estimates since July 2014, day stamp | 732 compared with ALFRED, 10 differ. In all 10 ALFRED holds an earlier estimate from the archive, so the archive is the better copy |
| Federal Register, crypto documents | 815 since March 2009: 73 rules, 96 proposals, 639 notices, 7 presidential | No second source reached. The agency's own announcement is often days earlier |

First GDP estimate, 34 quarters from late 2014 without 2020 and 2021, average miss in points: GDPNow .53, forecaster survey 1.10, repeating the last figure 1.35. The survey is made months before the release and GDPNow just before it, so this is no fair contest of skill. No trading value was tested. Code: `sources2.py`, `sources2_verify.py`.

## Roadmap
| | What |
|---|---|
| Free now | Use the consensus for surprise studies with the "inferred" warning. Save both calendars ourselves twice a day: this gives an exact stamp from today, if their terms allow it. Add Kalshi GDP and the rest of core PCE (hosts are open, the rate limit is slow). Retry Yahoo fed funds futures, which answered "too many requests" three times. |
| Needs one host allowed | api.fiscaldata.treasury.gov (auctions), bls.gov. |
| Refuses automated reading | Press releases of cftc.gov and sec.gov. Both hosts are allowed since 25 December, but the sites answer 403. We did not work around it. |
| Needs waiting | An exactly stamped consensus for 100 monthly releases takes over 8 years; for weekly claims about 2 years. Kalshi gains about 12 events a year for each release. |
| Paid, not bought | ISM figures at the source, and professional consensus archives with a time for each forecast. Prices were not looked up. |
