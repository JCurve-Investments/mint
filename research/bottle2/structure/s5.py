"""S5: incomes on file and E1's own parts in the weak conditions of Bitcoin and gold"""
import sys,warnings; warnings.filterwarnings('ignore'); from com import *
sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']; import os
T='/mnt/project-files/track3/'; rd=lambda f:(lambda d:d[d.index<END])(pd.read_csv(T+f,index_col=0,parse_dates=True).iloc[:,0])
F=dict(BREADTH1='track2_BREADTH1',MONTHTURN='track2_BRK-MONTH',BTC_DIPS='track2_BTC-DIPS',COIN_MOM='track2_COIN-MOMENTUM',INDEX_DIPS='track2_INDEX-DIPS',BTC_VOL_SOLD='track2_MI1-D1',ETH_VOL_SOLD='track2_MI1-D2',NEWS_BURST='track2_NEWS-BURST',FX_CARRY='track2_Q8-CARRY',MONTHEND='track2_V2-MONTHEND',PREFED='track2_V2-PREFED_index_future_cost',DISASTER='track3_CATASTROPHE-SHRIX',MERGER='track3_MERGER-MERFX',FLOATING='track3_FLOATING-FLOT',FUND_GAP_KC='track3_FG-XFUND_kc_sizecosts',FUND_GAP_HL='track3_FG-XFUND_hl_sizecosts')
X={k:rd(v+'.csv') for k,v in F.items()}; RAWSD={k:100*x.std()*365**.5 for k,x in X.items()}; X={k:x/x.std()/365**.5*.10 for k,x in X.items()}
from spec import *; import real
P={}
for a,W in(('btc',real.btc()),('gold',real.gld())):
    R,w,V=allspecs(W); d=pd.DatetimeIndex(W['days'])[:len(R['E1'])]; tb=pd.Series(R['cash'][:len(d)],d); P[a]={k:(pd.Series(R[k][:len(d)],d)-tb) for k in('E1','crash','funding') if k in R}; P[a]['tbills']=tb
S1=pd.read_pickle('/tmp/bk/structure/s1.pkl')['um'].BTC; u_=pd.read_parquet('/tmp/e8/raw/income/funding.parquet'); u_=u_[u_.s=='BTCUSDT']; uu=u_.groupby(pd.to_datetime(u_.t-60,unit='s').dt.normalize()).f.sum(); uu=uu[(uu.index>='2020-01-01')&(uu.index<END)]; P['btc']['funding']=(.75*(uu-.004/365-P['btc']['tbills'].reindex(uu.index))).dropna()
st={}
def show(L,yr,ser,nm,s0):
    Lx=L[L.index>=s0]; print(f'\n== {nm}: weak conditions of {nm}, points a year above T-bills'); print(f'{"":14s} {"all":>12s} {"sideways":>13s} {"false":>13s} {"rally_decline":>13s}  quarters'); O={}
    for k,x in ser.items():
        x=x[x.index>=s0]
        x=x.reindex(pd.date_range(x.index[0],min(x.index[-1],L.index[-1]))).fillna(0); lab=Lx.reindex(x.index,method='ffill') # calendar days
        r=[blk(x,'Q',365.)]+[blk(x[lab[c].astype(bool)],'Q',365.) if lab[c].astype(bool).sum()>60 else (np.nan,np.nan,0) for c in CO]; O[k]=r; print(f'{k:14s} '+' '.join(f'{f(t):>13s}' for t in r),' ',[t[2] for t in r[1:]])
    return O
ob=show(LB,365.,{**{'E1 (all parts)':P['btc']['E1'],'crash orders':P['btc']['crash'],'funding part':P['btc']['funding'],'T-bills':P['btc']['tbills']},**X},'Bitcoin','2015-10-01')
og=show(LG,252.,{**{'E1 gold':P['gold']['E1'],'T-bills':P['gold']['tbills'],'crash gold':P['gold']['crash']},**X},'gold','2006-01-01')
try: mine={'S1a pair':pd.read_csv('s1a_daily.csv',index_col=0,parse_dates=True).iloc[:,0],'S3 ratios':pd.read_csv('s3_daily.csv',index_col=0,parse_dates=True).iloc[:,0]}; show(LB,365.,mine,'Bitcoin','2015-10-01')
except Exception as e: print(e)
print('own swing before scaling to 10%:',{k:round(v,1) for k,v in RAWSD.items()})
# fixed share, no choosing: equal mean of all series alive that day, scaled to 10% by its own past year
D=pd.DataFrame({k:x for k,x in X.items()}).reindex(pd.date_range('2006-01-01','2025-06-30')); alive=D.notna(); alive=alive[::-1].cummax()[::-1]&alive.cummax(); D=D.where(D.notna(),0).where(alive); M=D.mean(axis=1); sc=(.10/(M.rolling(365,min_periods=180).std().shift(2)*365**.5)).clip(upper=4); EW=(M*sc).dropna()
rng=np.random.default_rng(0)
for nm,L,E,yr in(('Bitcoin',LB,P['btc']['E1'],365.),('gold',LG,P['gold']['E1'],365.)):
    s0='2015-10-01' if nm=='Bitcoin' else '2007-01-01'; ix=pd.date_range(s0,'2025-06-29'); e=E.reindex(ix).fillna(0); lab=L.reindex(ix,method='ffill'); g=EW.reindex(ix).fillna(0); res=[('all',np.ones(len(ix),bool))]+[(c,lab[c].astype(bool).values) for c in CO]
    print(f'\n-- {nm}: a fixed equal share of ALL series on file (no choosing), 10% scale: gain in points at share 1.0 (divide for less), and E1 there'); print({c:(f(blk(g[m],'Q')),'E1',f(blk(e[m],'Q'))) for c,m in res}); print('   whole life ratio E1',f(sharpe(e),2),'E1+.3',f(sharpe(e+.3*g),2),'E1+1.0',f(sharpe(e+g),2),'worst fall',[round(100*(1-(1+z).cumprod()/(1+z).cumprod().cummax()).max(),1) for z in(e,e+.3*g,e+g)],'share of E1 whose loss there it would fill at 1.0')
    Z=D.reindex(ix); full=[k for k in Z if Z[k].notna().sum()>=(365*6 if nm=='Bitcoin' else 365*9)]; Zf=Z[full].fillna(0); 
    bst={c:max(((blk(Z[k][m].dropna(),'Q')[0]) if Z[k][m].notna().sum()>200 else -99,k) for k in full) for c,m in res}
    pl={c:[] for c,_ in res}
    for _ in range(200):
        sh={k:np.roll(Z[k].dropna().values,rng.integers(200,max(201,len(Z[k].dropna())-200))) for k in full}; S_=pd.DataFrame({k:pd.Series(v,Z[k].dropna().index) for k,v in sh.items()}).reindex(ix)
        for c,m in res: pl[c].append(max(36500*S_[k][m].dropna().mean() for k in full if S_[k][m].notna().sum()>200))
    print('   HINDSIGHT best single (series with long life):',{c:(b[1],round(b[0],1),'shifted copies best: middle',round(np.median(pl[c]),1),'95%',round(np.percentile(pl[c],95),1)) for c,b in bst.items()})
    # hindsight best fixed mix over the three weak conditions together, long only, total share 1
    w=(lab.sideways|lab['false']|lab.rally_decline).astype(bool).values; mu={k:blk(Z[k][w].dropna(),'Q') for k in full}; print('   any weak condition: share of days',round(w.mean(),2),'E1',f(blk(e[w],'Q')),'equal share',f(blk(g[w],'Q')),'best three in hindsight',[(k,f(v)) for k,v in sorted(mu.items(),key=lambda t:-t[1][0])[:3]])
# plant: 10 a year only in sideways
z=X['MONTHTURN'].reindex(pd.date_range('2015-10-01','2025-06-29')).fillna(0); lab=LB.reindex(z.index,method='ffill').sideways.astype(bool); print('plant +10 a year in sideways:',f(blk((z+.10/365*lab)[lab],'Q')),'without',f(blk(z[lab],'Q')))

# added after the first look: (a) does any series pay MORE in the weak conditions than elsewhere, (b) shrunken to what the ledger believes
bel=pd.read_csv('/home/user/mint/research/track2/out/track2_29_ideas.csv').set_index('id'); m={'BREADTH1':'BREADTH1','MONTHTURN':'BRK-MONTH','BTC_DIPS':'BTC-DIPS','COIN_MOM':'COIN-MOMENTUM','INDEX_DIPS':'INDEX-DIPS','BTC_VOL_SOLD':'MI1-D1','ETH_VOL_SOLD':'MI1-D2','NEWS_BURST':'NEWS-BURST','FX_CARRY':'Q8-CARRY','MONTHEND':'V2-MONTHEND','PREFED':'V2-PREFED'}
B=bel.loc[list(m.values())]; q=B.believable_gain_points_a_year.sum()/B.past_gain_points_a_year.sum(); print('\nbelieved share of the past gain, 11 series:',round(q,2),{k:(B.past_gain_points_a_year[v],B.believable_gain_points_a_year[v],B.status[v]) for k,v in m.items()})
for nm,L,s0 in(('Bitcoin',LB,'2015-10-01'),('gold',LG,'2007-01-01')):
    ix=pd.date_range(s0,'2025-06-29'); lab=L.reindex(ix,method='ffill'); w=(lab.sideways|lab['false']|lab.rally_decline).astype(bool).values; Z=D.reindex(ix); o={}
    for k in Z:
        a,b=blk(Z[k][w].dropna(),'Q'),blk(Z[k][~w].dropna(),'Q'); o[k]=((a[0]-b[0])/(a[1]**2+b[1]**2)**.5,a[0]-b[0])
    print(nm,'weak minus other days, in errors:',{k:(round(v[0],1),round(v[1],1)) for k,v in sorted(o.items(),key=lambda t:-t[1][0])}); g=EW.reindex(ix).fillna(0); e=P['btc' if nm=='Bitcoin' else 'gold']['E1'].reindex(ix).fillna(0)
    for sh in(.3,.5,1.): x=(e+sh*(g-(1-q)*g.mean())); print('  share',sh,'believed gain in points: all',round(36500*sh*q*g.mean(),1),'weak days',round(36500*sh*(g[w].mean()-(1-q)*g.mean()),1),'worst fall',round(100*(1-(1+x).cumprod()/(1+x).cumprod().cummax()).max(),1),'E1 alone',round(100*(1-(1+e).cumprod()/(1+e).cumprod().cummax()).max(),1),'risk',round(100*x.std()*365**.5,1),round(100*e.std()*365**.5,1),'at equal swing',round(36500*((x*e.std()/x.std()).mean()-e.mean()),1))
fp=P['btc']['funding']; print('\nfunding part by year',(100*fp.groupby(fp.index.year).sum()).round(1).to_dict()); 
for nm,z in(('without 2021',fp[fp.index.year!=2021]),('from 2022',fp['2022':])): print('funding part',nm,f(blk(z,'Q')),cond(z))
c_=P['btc']['crash']; print('crash orders by year',(100*c_.groupby(c_.index.year).sum()).round(1).to_dict())
