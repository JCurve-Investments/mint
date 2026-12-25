# Run order (raw files in /tmp/ext/macro, nothing licensed goes into the repo)
1. `alfred.py` (about an hour: the site answers one request in 10 seconds), `cleveland.py`, `daily.py`, `fed.py all`, `treasury.py`.
2. `kalshi.py KXCPI KXU3 KXPCECORE KXGDP`, then `kalshi_store.py <ANT-1 kalshi_candles.json.gz>`.
3. Clone (bare) pakonda/FxCalendar, krishangguptafibonacciresearch/TradingEconomicsCalendar and EPSOFT/dataset-forexfactory into /tmp/ext/macro/gh; save the Hugging Face file as /tmp/ext/macro/ff.csv and the 2015-2024 sheet as te/hist.xlsx; save ZipLime's `events` file as zl/events.parquet. Then `consensus.py a`, `consensus.py b`, `consensus_table.py`, `consensus_check.py`.
4. `sources2.py spf`, `sources2.py gdpnow`, `sources2.py register`, `sources2.py check`, then `sources2_verify.py`.
5. `verify.py <ANT-1 cleveland snapshot>`, `info.py`, `check_store.py`.

Limit: each vintage is read 6 years back (claims, Michigan and nowcasts 1 to 2). An `as_of` picture is therefore exact for the last 6 years before t; older months can carry an earlier index base. Compute changes inside that window. A vintage that repeats a value adds no row.
