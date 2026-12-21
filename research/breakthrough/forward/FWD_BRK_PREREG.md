# FWD-BRK pre-registration: three forward tests approved by AP on 21 Dec 2026 (14:26 UTC)

Branch `claude/project-thread-c02dwl`, code `brk_fwd.py` (RULES dict). The rules hash (sha256 of RULES + this file)
is written to `launch.json` before the first decision; a run that finds a different hash prints RULES CHANGED and
logs nothing. Paper only: no accounts, keys or orders. No live test (FWD-HYB, SH-1/2, FWD-CARRY, options) is edited:
the monitor only **reads** their logs. The holdout (2025-07-01 .. 2026-12-21) is never scored: the first decision is
2026-12-22; earlier prices are used only as model inputs (volatility warm-up), as every live shadow does.

Data: Yahoo daily closes BTC-USD (UTC days) and GC=F (sessions), stored append-only in `data/`.
Decision date D = the date of the latest completed close; each forecast is for the log return from close D to the
next close. A forecast is logged once and never rewritten.

## 1. FWD-RANGE (proposal "calibrated ranges forward")
Why: MAG-1 showed calibrated ranges cover the real move far better than current MINT's size rule (50 % |move| range:
EWMA-normal 44-49 %, MINT rule 29-33 %, 2020-25). It is the fastest claim on record that forward data can decide.
Models (both assets):
- **EWMA** (nominated, frozen): sigma = EWMA of daily log returns, half-life 20 observations, 250-observation warm-up,
  mean 0, normal. 50 % |move| range = [0.3186, 1.1503] x sigma; 90 % signed range = +-1.6449 x sigma.
- **MINT** (current rule, as `b_mint` in research/v3/magnitude/mag.py): |move| range [0.6, 1.4] x sd30, sd30 = standard
  deviation of the last 30 returns.
Hit = |r| inside the 50 % |move| range.
Tests (Holm over R1 BTC, R2 gold): at 120 scored decisions per asset, exact one-sided McNemar test on the discordant
pairs that EWMA hits more often than MINT. **Pass** = Holm p < 0.05 **and** EWMA's 50 % coverage within 0.40-0.60
**and** Kupiec p > 0.05 for the 90 % signed range. **Fail** = Holm p >= 0.05, or EWMA coverage gap > 10 pp.
Early verdict allowed from 60 scored decisions if the monitor's 95 % confidence sequence (section 3, alpha 0.025 per
asset) on the daily hit difference excludes 0.

## 2. FWD-LEARN (proposal P-B, "learn risk, freeze alpha")
Why: volatility is learnable in months, alpha in decades (BRK-1 P3).
- **Frozen** twin = the EWMA model above.
- **Learner** twin: half-life h chosen daily from {5, 10, 20, 40, 80} as the one with the lowest mean loss over the
  forward-scored days so far (h = 20 until 30 scored days exist), and a variance scale
  c = (n x mean(r^2 / sigma_h^2) + 60) / (n + 60) over the same days. sigma_L = sqrt(c) x sigma_h. It learns only from
  days scored after the first decision.
Loss: QLIKE-type L = log(sigma^2) + r^2 / sigma^2 per decision. Also reported: 50 % |move| coverage.
Tests (Holm over L1 BTC, L2 gold) on 2027-12-21: mean(L_frozen - L_learner) > 0, circular block bootstrap (block 10,
5,000 draws), one-sided. **Pass** = Holm p < 0.05. **Fail** = otherwise: then risk learning is deleted too, and MINT
keeps fixed risk parameters. Early verdict allowed through the monitor's confidence sequence (alpha 0.025 per asset).

## 3. MON: power-aware early-verdict monitor (proposal P-A)
Method: the asymptotic confidence sequence of Waudby-Smith et al. (2021) for the mean daily paired difference d:
mean +- s x sqrt( 2 (n r^2 + 1) / (n^2 r^2) x log( sqrt(n r^2 + 1) / alpha ) ), r^2 = (-2 log alpha + log(-2 log alpha + 1)) / 365,
alpha = 0.05 two-sided. It may be checked every day without inflating false alarms. Status per pair: EARLY PASS
(lower bound > 0), EARLY FAIL (upper bound < 0), OPEN. Pairs (read-only, from their own logs):
- FWD-CARRY daily.csv: ONEBOOK_ret - HYBK_ret; C2B_ret - B0K_ret.
- FWD-HYB journal.csv: each model's position vs its long-flat base, and gold HYB vs HYBF, valued on Yahoo closes with
  0.0875 % per side on the change in position (an approximation of each test's own accounting).
- SH-1/SH-2 decisions.csv: target_w vs base_w per strategy, valued the same way.
- FWD-RANGE / FWD-LEARN pairs above.
The monitor is **advisory**: each live test's own pre-registered verdict stays as written. An EARLY result is reported
to AP, never acted on automatically. A pair gets a status only once it has >= 20 non-zero daily differences
(statuses before that read OPEN). Launch check (recorded in launch.json): on 2,000 null simulations (BTC daily
differences from BRK-1 S5, resampled in 10-day blocks, each block's sign flipped at random, 365 days, checked daily)
the false-alarm rate must be <= 5 %; if it is above 5 %, the monitor is reported as invalid and its statuses are not
shown.

Amendment 1 (21 Dec 2026, about 14:31 UTC, before any forward decision): the first launch (14:30 UTC, hash 9399c61962e6e326)
used a de-meaned null. De-meaning turns the 86 % of days with no difference into a tiny constant, and a near-constant
sample makes any confidence sequence exclude 0: false-alarm rate 32.7 %, monitor invalid. On iid normal and t(3) nulls
the same sequence gives 1.6 % and 1.2 %. Changes: sign-flip null (keeps zero days at zero) and the 20 non-zero
differences rule. No forward data existed at either launch.

## 4. Schedule and verdict dates
Daily scheduled task (fresh session): `run` then commit data/ and log/. Mondays: `evaluate` (descriptive).
Verdicts: FWD-RANGE at 120 scored decisions per asset (about April 2027 for BTC, June 2027 for gold); FWD-LEARN on
2027-12-21; MON runs until the last live test's verdict date (2027-12-21).
