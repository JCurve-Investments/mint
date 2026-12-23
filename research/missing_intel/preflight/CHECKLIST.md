# Pre-flight audit: the three live fixes, and the outside audit's claims (23 Dec 2026)

Code under test: branch `claude/mint-learning-fixes`, commit `d4b871e2d`. Merged to main as `5df2593b4` on 23 Dec 2026 with AP's approval.

## 1. What a check can and cannot prove
- **Can show:** on every forecast we hold, the learner's facts equal what MINT's own files said at the time, and changing the future does not change them.
- **Cannot show:** that no leak is possible in every future case, that a news site's own timestamp is honest, or that MINT will make money.
- So this is strong evidence on 458 records plus tests that fail if the old mistake returns. It is not a mathematical guarantee.

## 2. Checklist
| # | Check | Pass mark | Result |
|---|---|---|---|
| 1 | Point in time: each record against `data/seen_events.json` as committed within 6 minutes after the forecast (`point_in_time.py`) | 0 mismatches in sources, news age, direction, size, probability, window, factor, title, relevance, state | **458 of 458 match** |
| 2 | Negative control: same check on the values first recorded by the old code | It must fail | **Fails: 82 source counts, 18 news ages** |
| 3 | Future shock: add three later reports, back-date the first report, change state and outcome (`future_shock.py`) | 0 facts change | **0 of 464 change** (7 more are market signals with no reports) |
| 4 | Price shock: change prices after the forecast (`test_gates.py`) | Same facts and gates | Pass |
| 5 | Nothing is recorded before its forecast window has ended | 0 early records | **0 of 458** |
| 6 | Correcting old records leaves the paper trade and its result alone, keeps the first values, and runs once | 0 trades changed | **0 of 340 changed**; 82 corrected, 8 "fresh" labels flipped |
| 7 | No forecast lost: joined or removed events are archived once, with the reports as they were | Test 28 of `test_supervisor.py` | Pass; the 125 lost forecasts recovered, 122 of them new to the journal at the next runs |
| 8 | "Stop trading" can win only against a losing model, on unseen data, and still needs AP's approval | Tests in `test_unified.py` | Pass |
| 9 | All MINT tests | No failures | Pass (paper suite, Supervisor 28/28, Telegram 28/28, gold feeds) |
| 10 | Go live: AP says so; merge; watch the first paper runs: records corrected, no errors, portfolios and ledger untouched | All true | **Live since 09:25 UTC.** First paper run (09:27): all 340 old records checked, 82 corrected, 0 trades changed, no errors. The 118 recovered forecasts whose windows have ended are being added at up to 8 a run |
| 11 | Before any new model is approved (first possible 17 Jan 2027): rerun checks 1, 3 and 5 | As above | Later |

Rollback: revert the merge. Corrected records keep their first values in `first_recorded`.

## 3. What the leak was worth
Descriptive, on records the models have already seen.
| Bitcoin model in use | Trades it would take | Sum of results |
|---|---|---|
| Records with later facts (147) | 7 | +12.4% |
| Records as known at the time (163) | 0 | 0 |

The whole apparent Bitcoin gain came from facts found after the forecast. A model refitted today drops the "number of sources" weight.
Gold is little changed in kind: model in use 1 trade either way.

## 4. Outside audit, section 4, checked against today's code
Reproduction on development data only: `outside_audit_hybrid.py`. The unpatched run matches the saved journals to rounding.
| Claim | Real? | Changes a past verdict? | Running test | Fix |
|---|---|---|---|---|
| Gold brake sees the next session (`hybrid.py` 247-250) | Yes | No: 0 days change | Not triggered since launch; can only matter on a backfilled day | Count a return only once its closing price is known. The same line is in `research/ideal/sim/fast.py` |
| Bitcoin 7-day funding includes the decision day's later payments (`hybrid.py` 67, `sim.py` `_funding`) | Yes | No: 6 days change, 40.8% to 41.5% a year, still no better than quant-only | Not affected: the forward store has no funding series, so the feature is a constant 8% there and adds nothing | In any new build, use funding up to the day before |
| June labels ending in locked July | Yes, in the forward code. The launch fit is clean | No past verdict | **Hybrid:** the gold and Bitcoin skill gate already reads 5-6 late-June rows whose results end in July 2025, and the gold learner would train on them at its 1 Jan 2027 refit. **SH-2 learning twin:** its monthly refit can include up to 10 such Bitcoin rows, already since 22 Dec. | Drop rows whose result ends after 30 Jun 2025 |
| Logging key without the asset | Yes, already fixed today (5ec8d80) | No | Fixed | None |
| Skill gate opens too easily | Yes, known | No: the gate never led to a pass | Gold gate is open now. On clean development rows alone it is also open (2.52, needs 1.645; 1.83 on every fifth row), so the July rows did not cause it | Keep the running test as is; use the fixed learner in new builds |
| `e_net` label uses the absolute value | Yes | No, display only | Label in the log is misleading for negative forecasts | Signed value in new builds |
| Scaler and overlapping labels in the inner fit | Yes, mild: affects only the choice of shrinkage, uses no later data | Not measured separately | Same | Fit scaling on the training part, leave a gap, in new builds |
| Regime prior `P.sd / P.sd` is always 1 | Yes | No: 1 gold day changes, +0.42 to +0.40 points a year over quant-only, neither significant | Gold learner has it | New builds only: it changes the model |
| Rebuilt or late rows could see the future | Partly. Logged decisions are never rewritten and late rows are labelled `backfilled`, but the evaluation counts them | No | Late rows can see the future only through the funding and brake faults above | Fix those two, and report results with and without late rows |

Also found while checking: my own sensitivity S3 (`math/ev_rule.py`) used the same-day funding. It had already failed, and the four registered maths tests don't use it.

## 5. Amendments made with AP's approval, 23 Dec 2026
`claude/project-thread-evowtm` 7da93e175: late-June rows removed from the Hybrid gate and refits and from SH-2's learning twin; the gold brake waits for the known close. Rerunning 22 and 23 Dec gives the same positions for all 26 logged rows. The funding fault needed no change there. The regime prior was left alone, because fixing it would change the model under test.

No price history from the locked period was loaded for section 4. Sections 2 and 3 use MINT's live forecast journal (Nov-Dec 2026), as the daily system does.
