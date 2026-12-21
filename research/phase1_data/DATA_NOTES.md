# Phase 1 data ingestion (V2-P1 prereg section 0), 21 Dec 2026

Free sources only, no keys, nothing paid. All series in `research/timemachine/data/store/`, fetched by
`python3 research/timemachine/data/pit.py fetch-phase1 /path/to/fomc_surprises_jk.csv` (needs pandas + xlrd for GPR).
Leakage tests: `research/timemachine/data/test_pit.py` (Phase 1 block). Verification: `python3 research/phase1_data/verify.py`
(output in `verify.json`). No returns or test statistics were computed with these series.

| series | source | coverage | available_at rule | verification |
|---|---|---|---|---|
| `y_spx_lh` | Yahoo ^GSPC | 2000-01-03 .. 2025-06-30, 6,411 days | NY trading date D -> D+1 00:00 UTC | daily-return corr with SPY 0.997; identical trading dates to SPY 2014-2025; no weekend bars |
| `f_dgs2_lh` | FRED DGS2 | 1976-06-01 .. 2025-06-30 | next business day 22:00 UTC (as DFII10) | daily-change corr with DGS10 0.82; 2s10s inverted in 2023 as expected |
| `e_cpi_release` | ALFRED vintages of CPIAUCSL | 299 releases, ref months 2000-07 .. 2025-05 | t = 08:30 New York on the release day; available_at = t (calendar public in advance) | all 41 Kalshi CPI dates 2022-02 .. 2025-06 match, none extra; 12 per year; Oct 2013 shutdown date (30 Oct) captured |
| `e_nfp_release` | ALFRED vintages of PAYEMS | 299 releases, ref months 2000-07 .. 2025-05 | same | all 27 Kalshi payroll dates match; 12 per year |
| `e_fomc_release` | Jarocinski-Karadi file (branch claude/project-thread-kbd9og) | 199 scheduled decisions 2000-08-22 .. 2025-06-18 | exact announcement time (NY) in UTC; available_at = t | 8 per year (7 in 2020: March meeting replaced by emergency moves); 3 Mar 2020 and all unscheduled events excluded; all 18 Kalshi FOMC dates match; 12:30 ET press-conference days 2011-12 kept at 12:30 |
| `d_btc_dvol_1d` | Deribit public API | 2021-03-24 .. 2026-12-20, no missing days | daily candle opening 00:00 UTC -> t+1d | level corr with trailing 30-day realised BTC vol 0.80; range 32-156 |
| `b_btc_funding_8h_v` | Binance Vision monthly bulk files | 2020-01-01 .. 2026-11-30, 7,578 settlements, no gaps | settled at t, available at t | **identical** (max diff 0) to the old Hugging Face mirror `b_btc_funding_8h` on all 5,295 common settlements; extends it back 16 months |
| `b_btc_oi_1d` | Binance Vision daily `metrics` files | 2020-09-01 .. 2026-12-20, 2,302 days, no missing days | last 5-min record of UTC day D (about 23:55) -> D+1 00:00 UTC | OI 24k-167k BTC; 2 days with zero OI (2022-03-07, 2024-07-10) stored as missing; 2 days whose last record is before 23:00 UTC (2021-02-19, 2024-02-16); daily-change corr with Kraken OI 0.26 (different venue, small Kraken market). Also stores top-trader and global long/short ratios and taker buy/sell ratio |
| `g_gpr_1d` | Caldara-Iacoviello daily GPR | 1985-01-01 .. 2026-12-14 | D + 14 days 00:00 UTC | spikes in the right places (12 Sep 2001: 726; 25 Feb 2022: 516; 9 Oct 2023: 227) |

## Caveats
- **Release times.** CPI and payrolls are stamped 08:30 ET for every release, the BLS standard. FOMC times are the JK file's.
- **Release dates as public schedule.** available_at = release time assumes the date was known beforehand. True for the BLS
  and FOMC calendars; for the 2013 shutdown releases the new dates were announced days ahead.
- **GPR** is a latest-vintage file updated weekly (observed lag 7 days on 21 Dec 2026). Day D counts articles in newspapers
  dated D, so an event shows up the next day. The 14-day availability lag (twice the observed) is deliberately conservative.
- **DVOL** begins 2021-03-24, so implied-vol tests have about 4.3 development years.
- **Binance funding** monthly files only: the current month appears after Binance publishes it.
- **Not obtained:** WGC files (need a free sign-in), Bybit (geo-blocked; Binance covers the same data).
- **ALFRED quirk** found and handled: `alfredgraph.csv` silently drops columns past about 12 vintages per request; the fetcher
  reads 10 at a time and asserts every column came back.
