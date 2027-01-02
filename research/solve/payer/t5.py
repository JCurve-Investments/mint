"""T5: known years October 2015 - June 2025; MINT's ten worst months"""
from t4b import *; from sim import load
X=load(); hb=X.g_btc-(1-X.idle_btc)*X.tb; hg=X.g_gold-(1-X.idle_gold)*X.tb; E=.5*hb+.5*hg; I=X.index
shr=pd.read_csv('/mnt/project-files/track3/track3_CATASTROPHE-SHRIX.csv',index_col=0,parse_dates=True).r; x=pd.read_csv('/home/user/mint/research/doors/options/daily_M_whole.csv',index_col=0,parse_dates=True).package; re=pd.read_csv(HERE+'reinsurers_daily.csv',index_col=0,parse_dates=True)
P=pd.DataFrame(dict(MINT=E,btc=hb,gold=hg,disaster=shr.reindex(I).fillna(0),insured_shares=x.reindex(I).fillna(0),plain_shares=pd.Series(f1,CAL).reindex(I).fillna(0),bond_rule=pd.Series(fg,CAL).reindex(I).fillna(0),reins_euro=re.euro.reindex(I).fillna(0),reins_us=re.us.reindex(I).fillna(0)))
M=P.resample('ME').sum(); w=M.MINT.nsmallest(10).index; print('ten worst MINT months',[(str(d)[:7],round(100*v,1)) for d,v in M.MINT[w].items()])
rng=np.random.default_rng(1); L=len(M); J_=((rng.integers(0,L,(3000,L//6+1))[:,:,None]+np.arange(6)).reshape(3000,-1)[:,:L])%L
for c in M:
    s=M[c].std()*12**.5; cc=[np.corrcoef(M[c].values[j],M.MINT.values[j])[0,1] for j in J_] if c!='MINT' else [0]
    q=M.index.quarter; print(f'{c:15s} swing {100*s:.1f} reward {M[c].mean()*12/s:+.2f} | in the ten months: sum {100*M[c][w].sum():+.1f}, worst one {100*M[c][w].min():+.1f}, mark -half swing {-50*s:.1f} -> {"ok" if M[c][w].sum()>-.5*s else "MISS"} | link MINT {M[c].corr(M.MINT):+.2f} ({np.std(cc):.2f}) btc {M[c].corr(M.btc):+.2f} gold {M[c].corr(M.gold):+.2f} | 20 Feb-23 Mar 2020 {100*P[c]["2020-02-20":"2020-03-23"].sum():+.1f}')
H=pd.Series(f1,CAL); g20=pd.Series(fg,CAL); px=yahg=None
P.round(7).to_csv(HERE+'daily_parts.csv')
