"""
MINT Paper Trading (V1)
=======================
An independent extension of MINT that turns MINT's forecasts into SIMULATED trades.

  * Paper trading only. This package holds no API keys and calls only public market-data endpoints,
    so it cannot place a real order.
  * Read-only towards MINT: it reads data/seen_events.json and never imports or changes MINT's agents,
    website, Telegram or state files. Everything it writes lives in paper/ and docs/paper/.
  * See paper/SPEC.md for the full specification.
"""
