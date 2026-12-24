# FWD-REGULATED: does a reserve on the regulated US futures market beat T-bills on new days?
Registered 24 December 2026, before its first day (1 January 2027). Paper only: no account, key or order exists. Best MINT and every other test stay as they are.

**Idea.** The price for delivery of Bitcoin or Ethereum next month is often above today's price, because buyers pay to use borrowed money. Holding the coin and selling the same amount of the future earns that difference without a view on price. Unlike FWD-RESERVE, no coin or margin sits on a crypto exchange: the coins are in own custody or a US fund, the margin is at a regulated futures broker.

**Rule, never changed.** Bitcoin and Ethereum, half the reserve each. Prices: CME monthly futures (Yahoo's daily close of each single contract), the coin on Coinbase in dollars at 16:00 New York, T-bills from FRED.
- The contract used is this month's until the last session on or before the 20th; at that close it changes to next month's, at real prices of both.
- Yearly gap = (future / coin - 1) x 365 / days to the last Friday of the contract's month. Signal = middle value of the last 5 sessions, acted on one session later: open above 10% a year and above T-bills; close below T-bills.
- 50% of the money in the coin, the same number of coins sold as futures, 50% kept in T-bills as margin. The number of coins stays fixed until the next contract change, or until the margin is below half the value sold; then both are set back to 50%. Money not in a pair earns T-bills.
- Costs: .15% of the amount to open, close or resize (both legs), .05% at each change of contract, .25% a year on the coins. A second line charges double.

**Record.** One run on the 22nd of each month works out the sessions up to the 20th, because Yahoo removes a contract once it has expired. `regulated.py` is frozen by its fingerprint (`log/frozen.json`). Prices are saved in `log/prices.csv`, results in `log/daily.csv`; both only grow, and each result row carries the fingerprint of the row before it. If a contract's prices are lost for good, the test ends there without a verdict; nothing is filled in.

**What is judged.** Extra a year over T-bills after costs. Looks after 12, 24 and 36 periods only, one-sided p below .0167 at each, period results, errors widened 1.5 times. Failed early if the reserve falls 3% from its peak at a daily close.

**What to expect.** The past (Bitcoin, December 2017 to June 2025), rebuilt by an independent reviewer with this margin: +1.4 points a year (.4), +.8 (.3) since 2022, worst fall 1.2%. At double costs the part since 2022 is not clear of zero. With so small an extra, three years will probably not prove it; the test mainly shows whether the gain is still there and catches a failure.

**Differences from the past test.** The past test had only the nearest contract and used it until it expired. Here the change comes earlier, at prices one could really trade. Both coins count instead of Bitcoin alone.

**What it can't show.** Broker margin rises, tax, custody loss, whether AP's country allows it, and contract sizes, which are too large for a small account.
