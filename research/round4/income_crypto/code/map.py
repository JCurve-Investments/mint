import csv
H="id,mechanism,who pays,why they pay,why not competed away,when it fails,capacity,costs and main risk,link with the Bitcoin trend,private account,payer,lasting,size,unrelated,feasible,data,score,decision".split(',')
R=[
("M1","Liquidity and liquidation-backstop vault (Hyperliquid HLP)","Impatient and liquidated traders; the venue shares fees","Speed and forced closing","The venue gives this vault rights others lack (liquidations, no fees)","One manipulated coin; venue hack; informed flow","Hundreds of millions, shrinking per dollar","No trading cost; whole deposit at one new venue; 4-day lock","Low; pays most in violent weeks","Yes, if access is legal",(3,2,3,3,2,2),"T1"),
("M2","Staked coin against a short perpetual","Holders who do not stake (inflation) and leveraged buyers","Dilution; wish for leverage","Needs margin on an exchange and tolerance of exit queues","Funding below zero for months; staking token below value; exchange failure","Billions","Two legs, resets; exchange risk","Funding rises with Bitcoin","Yes, if access is legal",(3,3,2,2,2,3),"T2"),
("M3","Selling Bitcoin and ether variance with capped loss","Buyers of protection and lottery calls","Fear and hope","Sellers need margin and lose together","Jumps","Hundreds of millions","Wide option spreads; loss capped at about 1.5 times the strike","Negative in jumps, MINT gains from long moves","Needs an options venue",(2,2,2,3,1,3),"T3"),
("M4","Short the first month of new contracts","Launch buyers","Hype; early holders sell","Shorts are squeezed and pay funding","A few coins multiply","A few million a coin","Squeezes; funding","Hedged with Bitcoin","Needs contracts",(2,2,3,2,1,3),"T5"),
("M5","Staking tokens under hand-back value","Holders in a hurry","Exit queue","Known arbitrage; needs patience","Real loss of backing","Large","Rare; months of waiting in 2022","Sellers appear in falls","Yes",(3,2,1,2,2,2),"T4 measured"),
("M6","Selling spikes in market-wide rises","Liquidated shorts","Forced closing","-","Spikes go on","Small","Unlimited loss a coin","Sells what MINT buys","Contracts",(3,1,1,1,1,3),"closed: grand2/forced mirror loses"),
("M7","Token unlocks, known dates","Early investors must or want to sell","Vesting","Calendar is sold, shorts pay funding","Already priced","Small","Squeezes","Hedged","Contracts",(3,1,2,2,1,0),"blocked: no free point-in-time calendar"),
("M8","Delisting: forced holders","Holders who must leave","Venue closes","Tiny, days","Rebound pumps","Very small","Squeeze of over 100% in hours","None","Contracts",(3,1,1,3,1,0),"blocked: announcement times not archived free"),
("M9","Dollar-coin lending (Aave, exchange margin desks)","Leveraged buyers","Wish for leverage","It is competed: rate near T-bills except in spikes","Bad collateral, hack, coin breaks","Billions","Contract failure","Rate rises with Bitcoin","Yes",(3,1,1,1,2,0),"arithmetic only: hosts refused"),
("M10","Basis at quarterly expiry","Leveraged buyers","Wish for leverage","Same trade as funding","Falls with Bitcoin's 90-day rise","Large","Rolls","Rises with Bitcoin","Large accounts",(3,2,1,1,2,3),"closed: CARRY-K2, GRAND-G1"),
("M11","Interest-bearing collateral as margin","The issuer pays the T-bill rate on margin","Regulation change","Not alpha: it removes a cost","Collateral breaks in a crash","Large","Haircut 1 to 10%","None","Some venues",(2,3,1,3,2,2),"arithmetic inside T2"),
("M12","Fund and index rebalancing in coins","Index funds","Rule","Known date in a deep market","-","Small","-","None","Contracts",(2,1,1,2,1,1),"closed in kind: principle P4 and P7"),
("M13","Automated pools (Uniswap type)","Swappers pay fees; faster traders take them back","Convenience","Anyone can enter; loses to arbitrage","Trends","Large","Loss against holding exceeds fees in most studies","Short convexity","Yes",(2,1,1,2,2,0),"not tested: chain data not reachable"),
("M14","Copying other user vaults","Followers","-","-","Survivors only on the list","Small","Manager risk","Unknown","Yes",(0,0,2,1,2,0),"not tested: list of dead vaults not served"),
("M15","Points and token rewards for providing liquidity","Early investors of the venue","Growth budget","Is a one-time gift","Programme ends","Small","Cannot be repeated","Token falls with Bitcoin","Yes",(3,0,2,1,2,0),"not an income that lasts"),
("M16","Crash orders on more venues","Sellers into an empty book","Buyers withdraw","Money must wait","Exchange stops","Limited by coins, not venues","Venue failure","None","Yes if legal",(3,2,1,3,2,3),"survivor, arithmetic of supply only"),
]
with open('/home/user/mint/research/round4/income_crypto/MAP.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(H)
    for r in R: w.writerow(list(r[:10])+list(r[10])+[sum(r[10]),r[11]])
print([(r[0],sum(r[10])) for r in R])
