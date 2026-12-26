# scored before any outcome of this folder was computed. 1 (bad) .. 5 (good). total = value x power x data x open x access
import csv
H=["id","setting","who_pays","why_cannot_wait","moment_known","risk_we_take","speed_of_rivals","free_data_to_June_2025","events","expected_points_a_year","small_account","value","power","data","open","access"]
R=[
("F01","Treasury auctions, 10 and 30 years","Taxpayer, through dealers who want room for the new bond","Law and calendar: the debt must be sold that day","Known weeks ahead","Rates rise after the sale","Slow (days), published 2013","Dates: three public copies of the Treasury list on GitHub agree; prices Yahoo; Treasury sites refused",246,"1 to 3 on its money, .3 to .8 at 30% of money","yes, TLT and IEF",3,3,5,3,5),
("F02","Closed-end funds far below asset value","Small holders selling in fear or for tax","Fear, tax year, no way to redeem","Seen the same evening","Gap widens; fund cut or crisis","Slow (weeks): holders cannot redeem, so arbitrage is weak","Prices and asset values at Yahoo for living funds only",500,"3 on its money, .3 to .8","yes, .2% a side",3,5,3,4,4),
("F03","Dollar coins and wrapped coins below their value","Holders in fear","Redemption closed (night, weekend, bank failure)","Seen at once","Coin is really broken (UST lost all)","Minutes to days","Binance, Coinbase, Kraken minute bars",25,".1 to .4 and it can use the idle cash of the crash orders","yes",3,2,5,3,5),
("F04","Leveraged share funds at the close","Holders of 2x and 3x funds","Contract: same exposure must be restored by the close","Seen at 15:45","The day's move goes on overnight","Hours; well known since 2009","Yahoo open and close; decision price at 15:45 missing",400,"1 to 2 on its money, .2 to .5","yes",3,4,3,3,5),
("F05","Extreme funding payments","Traders who avoid or collect the payment","Contract time: 00, 08, 16 UTC","Seen before","Coin goes on moving, single coin news","Seconds to minutes","All Binance rates and minute bars",3000,"0 to 1","yes, taker fee .1% round trip",3,4,5,2,5),
("F06","Shares thrown out of the S&P 500","Index funds","Index rule: sell at the close of the change day","Known about 5 days ahead","Weak companies","Slow, published several times","Member lists on GitHub; Yahoo only for shares that still trade",150,".1 to .4","yes",2,2,3,4,5),
("F07","Shares added to the S&P 500 (sell to them)","Index funds","Index rule","Known 5 days ahead","Short squeeze","Fast; published effect gone since 2010","as F06",400,"0 to .2","needs shorts",1,3,4,1,2),
("F08","Coin contracts being removed","Holders who must close before settlement","Contract ends","Announced about 5 days ahead; date only from last bar","Hedge needs borrowing of a dying coin","Hours","Prices yes; announcements refused",150,".1 to .3","hedge not possible for discounts",2,3,3,3,2),
("F09","Coins delisted from spot","Holders of the coin","Exchange stops trading","Announcement time not in free data","Coin goes to zero","Minutes","No announcement times (site refused)",200,"0 to .3","yes",2,3,1,3,4),
("F10","Quarter contract of coins at expiry","Hedgers who roll","Contract ends","Known","Small","Very fast","Binance coin contracts",120,"0 to .1","yes",1,2,5,1,4),
("F11","Settlement windows (Deribit Friday 08 UTC, CME month, 16:00 New York funds)","Option and future hedgers, fund creations","Settlement price is an average over a fixed window","Known","Move goes on","Seconds","Binance minutes",290,"0 to .3; move of .1 to .2% against .1% cost","yes",1,4,5,2,5),
("F12","Token unlocks","Early investors, staff","Tax and need for cash","Known, but calendar is not free","Short squeeze","Weeks ahead","No free dated list known",300,"0 to .5","needs shorts",2,3,1,2,3),
("F13","Commodity index rolls (5th to 9th business day)","Index holders","Index rule","Known","Curve moves","Fully taken; published 2011","Expired month prices not free",200,"0 to .1","needs two futures",1,3,1,1,2),
("F14","Weekend gaps in CME bitcoin","Fund holders who cannot act","Market shut","Known","Bitcoin moves","Hours","Yahoo daily, Binance",280,"0 to .3; close to the dead daily dips","yes",1,2,4,2,4),
("F15","Coin trusts below value (Grayscale)","Holders without redemption","Lock-up, no redemption","Seen","No end date until 2024","Years","Yahoo prices; values partly",3,"was large once, now zero","yes",1,1,3,1,4),
("F16","Bond funds below value in stress (March 2020)","Funds that must raise cash","Redemptions","Seen","More stress","Days","Values of exchange funds not on Yahoo",2,"0 to .1","yes",1,1,1,3,5),
("F17","Spin-offs","Funds whose rules forbid the new share","Index and mandate rules","Known","Weak companies","Months","No free dated list with dead shares",200,".1 to .3","yes",2,2,1,3,5),
("F18","December tax selling in losers (shares)","Private holders","Tax date","Known","Losers go on losing","Known since the 1980s","Free lists hold living shares only",20,"0 to .2","yes",1,1,2,1,4),
("F19","Convertible bonds and shelf offerings","Companies in a hurry for cash","Cash runs out","Seen","Bad companies","Hours","Filings refused (sec.gov)",0,".1 to .3","needs shorts",2,3,1,3,1),
("F20","Margin deadlines (shares, 10:00 and 14:00 New York)","Borrowers","Broker sells by rule","Large falls only","Fall goes on","Minutes","No free intraday before July 2025",50,"0 to .2","yes",1,1,1,2,4),
("F21","Closing and opening auctions","Funds that need the official price","Mandate","Each day","News overnight","Very fast","Only daily open and close",5000,"0 to .1","yes",1,3,2,1,4),
("F22","Foreign government bond auctions","Taxpayer","Law","Known","Rates","Days","No free dated list reached",400,".1 to .4","needs futures",2,3,1,3,2),
("F23","Dividend and withholding tax dates","Foreign holders","Tax law","Known","Price falls more than dividend","Taken by banks","Yahoo dividends",3000,"0 to .1; needs tax status","no",1,4,4,1,1),
("F24","Volatility funds' daily roll","Holders of volatility funds","Contract","Known","Volatility jump","Known","Yahoo; earlier round found +.3 (1.4)",200,"dead end","yes",1,3,4,1,4),
("F25","Month-end of pension and index funds","Rebalancers","Mandate","Known","Market move","Known","Yahoo; earlier round: dead end",250,"dead end","yes",1,3,5,1,5),
("F26","Lenders on crypto margin desks in a crash","Borrowers who are squeezed","Margin rule","Seen","Venue fails","Minutes","Binance margin rates not free",20,"0 to .2","yes",1,1,1,3,3),
("F27","Coin-pair leveraged tokens resetting","Holders of 3x tokens","Contract of the token","Seen","Move goes on","Seconds","Binance bars",0,"tokens gone since 2024","yes",1,2,4,1,2),
]
rows=[]
for r in R:
    d=dict(zip(H,r)); d["score"]=d["value"]*d["power"]*d["data"]; d["score_all"]=d["score"]*d["open"]*d["access"]; rows.append(d)
rows.sort(key=lambda d:(-d["score_all"]))
with open("FRAMEWORK.csv","w",newline="") as f:
    w=csv.DictWriter(f,H+["score","score_all"]); w.writeheader(); w.writerows(rows)
for i,d in enumerate(rows): print(i+1,d["id"],d["setting"],d["score"],d["score_all"])
