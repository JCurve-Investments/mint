# Hybrid MINT: 3-day build plan and workstreams (21-24 Dec 2026)

Three days buys a **working research prototype with historical (development-period) results and forward shadows
running**. It does not buy statistical proof; that needs forward data (months to years, see the gap analysis power table).

All work: branch per thread, from `claude/project-thread-ll06yn` (this branch = evowtm + research/hybrid). Paper only.
Holdout locked (`sim.Data` raises). No change to main, live portfolios or existing forward rules without AP's
"Merge <branch>". Pre-register each test (push before results). Read research/v3/DO_NOT_REPEAT.md first.

## Workstreams
| WS | Owner | Scope | Day 1 | Day 2 | Day 3 |
|---|---|---|---|---|---|
| A | Lead (this thread) | Reconciliation, architecture, master prereg HYB-1, decision layer, learning variants, integration, final tables | Docs + prereg + combiner skeleton on existing components | Integrate B-E outputs; learning variants; ablations | Final comparison tables, component verdicts, report |
| B | New thread | Latency and primary-source monitoring | Diagnose gold delay; prototype direct RSS + primary-source collector; measure value of latency (share of move left vs delay, Kraken/Binance minutes) | Forward collector running (scheduled task); prereg latency test | Report: expected latency after fix; whether it helps forecasts |
| C | New thread | Anticipation engine | Release calendar (Kalshi/BLS dates), Kalshi probability history, ALFRED vintages; independent nowcasts; forward Deribit + Kalshi snapshot collectors | Tests A1-A3 (nowcast vs market; scenario maps; event-implied move calibration); anticipation features file | Hand features to A; forward shadow of pre-event briefs |
| D | New thread | Quant, positioning and risk components | Prereg H1, H2, H3, H4, H6 | Run tests; deliver forecast files with frozen twins | Deliver verdicts |
| E | Time Machine thread | Visualisation | Viewer for 5 models + trade inspector, using the replay contract (ARCHITECTURE section 5) with mock data | Wire real replays | Final replays, Bitcoin and gold views |
| F | Forward shadows thread | Forward paper for the hybrid | Read-only on SH-1/SH-2 | New prereg FWD-HYB (separate from SH-1/SH-2) | Start daily hybrid + frozen shadow logs |

## Decisions needed from AP (not blocking day 1)
1. Allow hosts in the "mint-research" environment for primary sources and nowcasts: `www.clevelandfed.org`,
   `www.bls.gov`, `www.federalreserve.gov`, `home.treasury.gov`, `www.kitco.com` (RSS), `arxiv.org` (papers).
   Without them, WS-C builds its own nowcast from ALFRED/FRED and WS-B measures primary sources only from GitHub Actions
   (which would need a merge).
2. Optional paid: historical Deribit options to test skew now instead of forward only. Default: no.
3. Forward hybrid portfolios on the live dashboard need a merge; until then they run as shadow logs.
