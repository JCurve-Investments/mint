# Review 3: G1, Bitcoin held outside an exchange against the CME month
Own engine written and first numbers saved (first_numbers.json) before regulated.py was opened. Nothing from 1 July 2025 on enters (checked in code). Extra = points a year above T-bills; error in brackets, 91-day blocks.

| | all | since 2022 | since 2023 | worst fall |
|---|---|---|---|---|
| Claim, dollar spot | 2.24 (.54) | 1.34 (.52) | not given | 1.7% |
| Claim, USDT spot | 2.68 (.51) | 1.45 (.51) | not given | 1.8% |
| Mine, first run (coins resized daily) | 1.69 (.56) | 1.00 (.36) | 1.46 (.43) | 1.9% |
| Mine with their arithmetic | 2.24 (.63) | 1.35 (.46) | 1.93 (.53) | 1.7% |
| Mine, coins fixed between rolls | 2.11 (.57) | 1.21 (.41) | 1.75 (.48) | 1.8% |
| ... 70/30, margin refilled below 30% of the short | 1.75 (.51) | 1.08 (.37) | 1.56 (.42) | 1.5% |
| **... 50/50, refilled below 50%** | **1.41 (.40)** | **.83 (.28)** | **1.20 (.32)** | **1.2%** |
| ... 50/50, costs doubled | .97 (.40) | .41 (.27) | .63 (.38) | 1.2% |
| Ethereum, fixed coins | 1.79 (.52) | 1.31 (.47) | 1.84 (.56) | 1.0% |
| Ethereum, 50/50, refilled | 1.17 (.35) | .89 (.32) | 1.25 (.39) | .7% |

**Settled differences.** My first run was low because it resized the coins every day, which nobody needs to do. With their arithmetic I get their dollar number. They add up changes in the basis; a real holding also pays to resize at each roll (-.13).

**Attacks**
1. *Switch dates: hold.* In 50 of 51 testable Bitcoin months and 33 of 34 Ethereum months the file switches right after expiry. The basis on the eve is about 5 hundredths of a percent. Flat in the last 5 sessions, before trading costs: 2.12, against 2.72 when always through expiry. The gain does not come from the switch.
2. *Timing: holds for Bitcoin.* One and two more sessions of delay: 2.09 and 1.98. Ethereum weakens to 1.32 and 1.42. 16:00 New York is clearly the right hour.
3. *Costs matter most.* Doubled: 1.51, and .62 since 2022. Tripled: .91, and .03 since 2022.
4. *Margin is the main omission.* With money moved only at rolls, the 30% is used up at 11 daily closes (21 sessions by hourly highs) of 989 held. Refilling below 30% of the short needs 40 coin sales. From memory, not checked: CME and brokers have often asked 35 to 50% of the contract, so 70/30 (43%) leaves almost no room. 50/50 never ran out.
5. *Years.* 2020 gave 7.1 of the 15.9 points; without it the extra is 1.4 a year. 2022 gave -.1, 2023 1.1, 2024 2.9, half of 2025 .3.
6. *T-bill interest* is counted once.
7. *Skill-free.* Always holding: 1.35 (.82), since 2022 .33, fall 4.6%. The rule moved to random times: average .36, 95% below 1.58; none of 250 reached 2.11. For Ethereum none of 250 reached 1.79.

**Other faults.** The 2.7 uses USDT prices; a dollar holder should quote 2.2. The rule as written sells the next month one session after expiry, so the coin is unhedged over that weekend; the engine books zero for it. Taken literally the fall is 14%. In practice the next month must be sold on expiry day, at a price this file does not have.

**Verdict: reproduced, with correction.** Best estimate after everything, Bitcoin: about +1.4 a year since 2017, +.8 since 2022, +1.2 since 2023. At doubled costs the part since 2022 is no longer clear of zero.

**Not checked:** real CME margin history, real bid and ask prices, next-month prices on expiry day, tax, custody loss, contract size for small accounts, whether a US fund was available before 2024, their block-error code.
