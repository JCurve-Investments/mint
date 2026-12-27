"""Staking rewards a year, net of about 10% commission. STAND-IN from general knowledge, rounded down; market-measured ones replace ether and solana where a token trades."""
Y=[2021,2022,2023,2024,2025]
S=dict(ETH=[5,4.0,4.0,3.0,2.8],SOL=[6,5.5,6.3,6.3,6.3],ADA=[4,3.2,3.0,2.6,2.3],DOT=[12,13,13,13,11],ATOM=[9,13,16,14,14],AVAX=[8.3,8,7.5,7,6.8],NEAR=[10,9.5,9,8,8],TRX=[4,3.5,3.5,4,4],XTZ=[5,5,5,5,7],EGLD=[12,10,8,7,6.5],KSM=[13,14,14,14,13],MATIC=[7,6,5,4.5,3.5],BNB=[4,2,2,2,2])
def rate(s,y): return S[s][min(max(y,2021),2025)-2021]/100
