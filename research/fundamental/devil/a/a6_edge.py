"""Does the 91-day block draw keep the mean it was recentred to? (days near both ends are drawn less often)"""
from core_a import *
def eb(x,L=91): n=len(x); c=np.r_[np.convolve(np.ones(n-L),np.ones(L)),0.]; return 36500*float((c/c.sum()*np.asarray(x)).sum())
B=pd.read_parquet('/tmp/work/devil_a/base.parquet')['2015-10-01':'2025-06-27']; Q=pd.read_parquet(V+'parts.parquet')['2015-10-01':'2025-06-30']; o={}
for n,(b,g_) in dict(mine=(B.b,B.g),team=(Q.rb,Q.rg)).items():
    l=slice('2023-07-01','2025-06-30'); xb=(b-b.mean())/b.std()*b[l].std(); xg=(g_-g_.mean())/g_.std()*g_[l].std(); o[n]=dict(btc_half=round(eb(xb),2),gold_half=round(eb(xg),2),account_points=round(.5*eb(xb)+.5*eb(xg),2))
print(o); put('forecast_block_edge_bias',o)
