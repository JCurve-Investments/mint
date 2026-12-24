"""After commit R1: my rebuild against the project's own daily file and the audit's; one difference switched at a time."""
import json, numpy as np, pandas as pd, sys
sys.path.insert(0,'/home/user/mint/research/fundamental/verify'); from rebuild import *
X=pd.read_parquet('/tmp/e8/raw/t3/best.parquet').fillna(0); E=pd.read_parquet('/tmp/e8/raw/t3/exposure.parquet')
def cmp(b,g):
    r=acct(b,g); i=pd.date_range(A,Z); d=(r-X.best).reindex(i); bb=b.r-(X.btc+X.carry); gg=g.r-X.gold
    return stats(r)|dict(te=round(float(100*d.std()*365**.5),3),corr=round(float(r[i].corr(X.best[i])),5),maxday=round(float(100*d.abs().max()),3),days_off_1bp=int((d.abs()>1e-4).sum()),btc_te=round(float(100*bb[i].std()*365**.5),3),gold_te=round(float(100*gg[i].std()*365**.5),3))
S=[('main reading',{},{}),('+ brake sees price profit only',dict(gross=True),dict(gross=True)),('+ halved before the cap',dict(rawcap=True),dict(rawcap=True)),('+ simple returns in volatility, first value as seed',dict(simple=True,adjust=False),dict(simple=True,adjust=False)),('+ gold dated a calendar day late',{},dict(dated=1)),('+ midnight cost booked to the day before',dict(costday=1),{}),('+ gold brake known at the decision, not at the fill',{},dict(blag=1)),('+ coins held constant inside the day',dict(units=True),{}),('+ gold record starts Sept 2014',{},dict(start='2014-09-29'))]
bk,gk,O_={}, {}, {'published file':stats(X.best)}; print(O_)
for n,b,g in S:
    bk|=b; gk|=g; B,W=btc(**bk); G=gold(**gk); O_[n]=cmp(B,G); print(n,O_[n])
B0,_=btc(); G0=gold(); print('main + engine btc',stats(acct(btc(gross=True,rawcap=True,simple=True,adjust=False)[0],G0))); print('main+engine gold',stats(acct(B0,gold(gross=True,rawcap=True,simple=True,adjust=False))))
for n,k in {'price profit after trade costs?':dict(gross=True),'halving before cap only':dict(rawcap=True)}.items():
    O_['only '+n]=stats(acct(btc(**k)[0],gold(**k))); print(n,O_['only '+n])
d=(acct(B,G)-X.best)[A:Z]; print(d.abs().nlargest(8)); db=(B.r-X.btc-X.carry)[A:Z]; dg=(G.r-X.gold)[A:Z]; print(db.abs().nlargest(5),dg.abs().nlargest(8))
a=pd.read_csv('/home/user/wt/main/research/profit_audit/main/best_mint_daily.csv',index_col=0,parse_dates=True).iloc[:,0]; ra=a.pct_change(); ra.iloc[0]=a.iloc[0]/1e4-1;
for k in (-2,-1,0,1,2): print('audit label shift',k,round(float(acct(B,G)[A:Z].corr(ra.shift(k))),4))
G2=gold(**{**gk,'dated':0}); r=acct(B,G2); i=ra[A:Z].index; O_['audit file']=dict(cagr=round(100*((a[Z]/1e4)**(365/len(i))-1),2),corr_with_mine=round(float(r[i].corr(ra.shift(-1)[i])),5),te=round(float(100*(r[i]-ra.shift(-1)[i]).std()*365**.5),3),mine_minus_audit_pts=round(float(36500*(r[i]-ra.shift(-1)[i]).mean()),2)); print(O_['audit file'], (r[i]-ra.shift(-1)[i]).abs().nlargest(5))
O_['main reading, gold brake known at decision']=stats(acct(B0,gold(blag=1))); print(O_['main reading, gold brake known at decision'])
json.dump(O_,open('/home/user/mint/research/fundamental/verify/r1_compare.json','w'),indent=1)
