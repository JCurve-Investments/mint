"""Frame of headline numbers (written before any was checked) and the random draw."""
import random
F='''crash|fill share of $1,000 orders on pairs 96%, contracts 100%
crash|old rule strict 1.41 against 1.57
crash|pooled base 1.65 (.29)
crash|pooled C 2.88 (.50)
crash|C over base 1.24 (.26), Holm p .0002
crash|pooled B 2.18 (.44), over base .53 (.21)
crash|C double cost 2.72, worst day -.1%
crash|MINT + C fresh pairs 27.3 / 11.6 / 1.59
crash|winners missed 30/50/70: C 1.27, .63, -.23
crash|price move per dollar +2.2 (.9) on fresh pairs
crash|worst minute fall 2.3 / 1.6 / 2.6
crash|61% of fills within five minutes
bids|rule N half A +22.3 (1.9), 722 fills, 369 events
bids|rule N half B +16.7 (2.1), 716 fills
bids|B2 +13.6 (3.4)
bids|B3 -4.6 (6.0) against +13.2 (1.8), p .003
bids|B4 +9.7 (3.9), p .007
bids|B5 +3.25 (.22), 11,890 fills
bids|$2,000 ranked earns $10,200, unranked $5,900
bids|Kalshi cap 100: $11,800 on $4,800
bids|12 senders over $1,000, 2% of profit
bids|weekly link .08 between venues
principle|P6 +3.2 (.4)
principle|P8 +.83 (.11), 438 fills, worst -1.8
principle|P9 +.65 (.24), 6,186 fills, 228 days
principle|P5 +.72 (.08), 546 fills, 84 episodes
principle|P2 +.20 (.22)
principle|P3 -.27 (.13)
principle|P9 money 1.0 (.4) a month since 2023
thinpairs|H1 +3.38 (.12), 926 fills, 292 days
thinpairs|H2 2.7 (.7) a month, 2.3 over T-bills
thinpairs|H3 +3.2 (.4), 51 fills, 42 days
thinpairs|ages 1,5,10,60 s: 3.7 2.8 2.1 .3
thinpairs|H1 since January 2025 1.9 (.4)
thinpairs|gate opens 250 times a year
learner|T1 1.46 (.37)
learner|T2 .44 (.18), p .017
learner|T3 .43 (.26), p .0445
learner|3-year sharing 1.02 (.36)
learner|BAYES 95% -2.20, keeps 27%
learner|screen rate with gap 2.2 (.9)
learner|212 admitted, 57 died, 89 lived, 66 unclear
macro|MIX3 .47 (.28), p .046
macro|OLD .25 (.24), p .14
macro|NEWB .54 (.17), p .0006
macro|A6f .041 (.011), p .0001
macro|C3a +2.5 (1.4), p .033
macro|C3c .058 (.033), p .038, money +2.4 (1.0)
macro|MIX3 .03 without 2008 and 2022
portfolio|CORE 16.2 / 5.7
portfolio|GROWTH 22.7 / 8.6
portfolio|SPREAD 23.6 / 8.8
portfolio|MINT+200 at 62% 16.0 / 5.7
portfolio|D4 +.3 (.1), Holm .053
portfolio|10% limit: GROWTH 22.1 / 9.1
portfolio|crash orders in losing months +.53 (.12), 29 of 66
portfolio|frontier 6.6 / 1.0
portfolio|recovery 580 days against 55
portfolio|12 months above 30%: MINT 46%, CORE 20%
smallbook|X1 6.57 (1.89)
smallbook|X2 2.06 (.72)
smallbook|$10,000: 16.5 / 5.0, 20/5 18%
smallbook|30/5 best 3 to 4%
smallbook|bids 2,490 an hour, 654 under 500
smallbook|20/5 even at $3,300
audit|cash beats fixed by 16.8 (9.0)
audit|keeps 10% at Sharpe 1
audit|own build 20.0 (10.9)'''.splitlines()
if __name__=='__main__':
    r=random.Random(20261225); s=sorted(r.sample(range(len(F)),20))
    print(len(F)); [print(i,F[i]) for i in s]
