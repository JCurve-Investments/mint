# mint-feed/1: one data file for every page that shows the paper accounts
**File:** `research/compare/feed/feed.json`, branch `claude/project-thread-vwnqja`.
Read it with `https://raw.githubusercontent.com/JCurve-Investments/mint/refs/heads/claude/project-thread-vwnqja/research/compare/feed/feed.json` (public, any site may read it, refreshed by GitHub's cache within about 5 minutes).
`feed/example.json` has the same shape with **made-up** figures (`"example": true`), for building and testing only. Never publish it as a result.
Owner: the thread "Unify paper tests and comparison page". Fields are only added, never renamed, while the name says `/1`.

The file is built from the logs of the paper tests. A page never works out a result itself, apart from the live estimate below.

## Top level
| Field | Meaning |
|---|---|
| `schema`, `generated` | `"mint-feed/1"`, UTC time of the build |
| `example` | `true` only in the made-up file |
| `phase` | `"before_start"` or `"running"` |
| `start`, `start_money` | first moment of the common comparison (`2027-01-01T00:00:00Z`), `10000` |
| `accounts` | list, in display order |
| `yardsticks` | list of `{id, name, series: [[day, value], ...]}`: T-bills, holding Bitcoin, holding gold, half and half; same start and money |
| `faults` | list, newest first: `{t, account, text}` |
| `sources` | list: `{test, branch, path, last_day, ok, note}` |

## An account
| Field | Meaning |
|---|---|
| `id` | `refined_mint`, `refined_growth`, `refined_core`, `full_trend`, `best_mint` |
| `role` | `"candidate"` (the four cards) or `"benchmark"` (Best MINT) |
| `name`, `short`, `test` | names for people; the paper test behind it |
| `status` | `"waiting"` (starts on `first_day`), `"needs_approval"`, `"running"`, `"stopped"` |
| `first_day`, `last_day` | last_day is null before the first finished day |
| `about`, `rules` | one sentence; list of short sentences |
| `other_instruments` | list of sentences: what it holds besides Bitcoin and gold |
| `at_10000` | `{ok: "yes"\|"partly"\|"no", text}`: can it really be run with $10,000 |
| `value`, `profit`, `return_pct`, `day_profit` | at the end of `last_day`, after costs, before tax. Never annualised |
| `realised`, `unrealised` | average-cost method; they add up to `profit`. Costs, funding and interest are in `realised` |
| `costs`, `funding`, `interest`, `crash_income` | totals in dollars; `costs` is positive when paid |
| `max_drawdown_pct`, `drawdown_pct` | largest and present fall from the best daily close |
| `ahead_of_best_mint`, `ahead_of_bills` | dollars, same days |
| `by_asset` | `{bitcoin, gold, other}`: profit in dollars. **This feeds the Bitcoin / Gold / Combined selector.** Return of one asset = its profit / `start_money` |
| `series` | `[[day, value, profit_bitcoin, profit_gold, profit_other, drawdown_pct], ...]`, one row a finished UTC day, value = 10000 + the three profits. `[]` before the start. Draw the first point at `start` with 10000 |
| `holdings` | `[{asset: "bitcoin"\|"gold"\|"cash"\|"crash"\|"reserve", name, units, price, value, share_pct, exposure}]` at the end of `last_day`; values add up to `value`. `exposure`: dollars that move with the price; a contract has value 0 and a plus or minus exposure |
| `live` | `{btc_units, btc_mark, gold_value, gold_mark, at}` for an estimate between two closes: value + btc_units x (Bitcoin now - btc_mark) + gold_value x (gold now / gold_mark - 1). `gold_mark` is the Gold price in main's `data/prices.json` at that close (null: leave gold out), so compare it with the newest Gold price of the same file. Always call it an estimate |
| `trades` | newest first, see below |
| `checks` | newest first, at most 60: decisions that led to no trade, same fields as a trade with `side: "none"` |
| `daily` | `[[day, costs, funding, interest, crash, remark], ...]`: dollars of that day; remark is "" on a clean day |
| `exposure_pct` | `{bitcoin, gold}`: how much of the account moves with each price, now |
| `past` | `{return_pct, fall_pct, period, note}`: **simulated history**, never to be mixed with the rest |
| `before` | Best MINT only: `{first_day, last_day, value, series, daily, trades}`: its days before the common start, counted from its own $10,000 on `first_day`. Not part of the comparison |
| `days_with_remark`, `days` | operational quality |

## A trade
`{id, t, logged, asset, market, where, side: "buy"|"sell", units, price, price_kind, value, cost, realised, before_pct, after_pct, why, decision, kind, cause, missed}`
- `t`: time of the fill. `logged`: time the decision was written down; null if it was worked out afterwards by the frozen rule (then `why` says so).
- `units`: signed, minus for a sale or a bet against the price.
- `where`: venue, for example "Coinbase quote", "Kraken contract", "GLDM at New York close". `price_kind`: `quote` (real bid or ask), `close`, `model` (price plus modelled slippage).
- `before_pct`, `after_pct`: size of this asset in percent of the account.
- `why`: plain English. `decision`: the original record: `{signal, trend_price, volatility_pct, wished, held_before, held_after, below_200, brake, book, inputs_hash, row_hash, reason}`; missing items are null.
- `kind`: `"decision"` (the rules changed their mind; show these first) or `"upkeep"` (resets, refills; `decision` is null). `cause`: short label, for example `decision`, `start`, `daily reset`, `refill`, `closed by the exchange`, `reserve on`, `no trade`.
- `missed`: null, or a short phrase without a full stop when something went wrong with this fill, for example `no live quote, so the modelled price was used`.
- `decision.wished`, `held_before`, `held_after`: parts of one book from 0 to 1. `volatility_pct`: yearly, in percent. `price_seen`: the price the decision was based on. `trend_price` is always null today: the tests don't save it.

Profit by asset: Bitcoin includes its own costs and funding, gold its own costs and fund fee; `other` is interest, crash orders and CORE's reserve.
`generated` is renewed on every build, also when nothing changed. Built by `feed.py`; the example by `feed.py example`.

## Early run and one-market accounts (added 26 December 2026; every field above keeps its meaning and stays the official combined test)
Top level `periods`: `[{id: "early"|"official", name, start, end, note}]`. Early: 26 December 2026, 18:00 UTC, to 1 January 2027, 00:00 UTC. Never join the two on one line.
Each account has `runs`: `{early: {combined, bitcoin, gold}, official: {combined: null, bitcoin, gold}}`. Official combined is always null: use the account's own fields. Each of the others is null or a BOOK:

| Field | Meaning |
|---|---|
| `status` | `waiting`, `running`, `ended` |
| `start`, `end`, `first_day`, `last_day`, `start_money` | `start` is the exact moment; the first row may cover part of a day |
| `value`, `profit`, `return_pct`, `realised`, `unrealised`, `costs`, `funding`, `interest`, `crash_income`, `max_drawdown_pct`, `drawdown_pct`, `holdings`, `exposure_pct`, `live`, `days_with_remark` | as in an account |
| `series` | bitcoin, gold: `[[day, value, drawdown_pct], ...]`. Early combined: the six columns of an account |
| `trades`, `checks` | as in an account; ids differ from every other book's |
| `latest` | `{t, value, estimate: true}` or null: the book at the last full hour or the newest price. An estimate, never a row. For Best MINT and refined CORE it uses what they held at their last finished day; CORE's rows also arrive later than the others', as they wait for the published T-bill rate |
| `note` | what the $10,000 hold and leave out |
| `past` | `{return_pct, fall_pct, period, note}`: simulated history for this market alone; null for early combined |

A one-market account is run separately with its own $10,000 and its own orders. It is not scaled from the combined account. Rules: `early/RULES.md`.
Built by `early/early.py` (records) and `early/show.py` (figures).
