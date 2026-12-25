"""Own estimate of the middle (14%): Sharpe of each half by shrinkage, then a yearly return."""
from l1_lock import *
YR=365.; u1,u2,old,_,W=markets(); O={}
def sh(x): return x.mean()/x.std()*YR**.5
def bs(x,L=91,B=2000,seed=2): n=len(x); a=(np.random.default_rng(seed).integers(0,n,(B,n//L))[...,None]+np.arange(L))%n; z=x[a.reshape(B,-1)]; return (z.mean(1)/z.std(1)*YR**.5).std()
# ---- the record, split in legs (whole account, points)
P=btc6(); tb=bill().reindex(DAYS).values; F=funding(False); g=gold('fund'); G,gv=gold_size(g); H=books(P)[0]; p=P.values; r=p[1:]/p[:-1]-1; w=H.mean(0); sv=np.zeros(len(w))
for h in range(4): sv[h::4]=np.nan_to_num(evol(p[:-1][h::4]),nan=.04)
def leg(w): return (.5*(w*r-w*.03/1460-np.abs(np.diff(w,prepend=0))*(.0008+.02*sv))).reshape(-1,4).sum(1)
bt=leg(w); c=g.reindex(pd.date_range(g.index[0],DAYS[-1])).ffill().reindex(DAYS).values; rg=np.r_[0,c[1:]/c[:-1]-1]; G0=np.r_[0,G.values[:-1]]; gl=.5*(G0*(rg-tb/365-.004/365)-np.abs(np.diff(G.values,prepend=0))*(.0032+.02*gv.fillna(.01).values)); tot=record(P,H,g,G,gv,F,tb).values; k=DAYS>=T('2015-10-01'); k20=DAYS>=A
for n,s in(('2015',k),('2020',k20)): O['record '+n]=dict(btc=sh(bt[s]),btc_se=bs(bt[s]),gold=sh(gl[s]),gold_se=bs(gl[s]),btc_vol=100*bt[s].std()*YR**.5,gold_vol=100*gl[s].std()*YR**.5,total_arith=36500*tot[s].mean(),rest=36500*(tot-bt-gl)[s].mean(),vol=100*tot[s].std()*YR**.5,growth=growth(tot[s]))
print(pd.DataFrame(O).round(2).to_string())
yr=pd.Series(bt,DAYS)[k]; print('Bitcoin half Sharpe by year',yr.groupby(yr.index.year).apply(sh).round(2).to_dict())
# choice of the look-back: every look-back on Bitcoin
LB=[5,10,15,20,30,45,60,90,120,180,250]; q=[sh(leg(books(P,look=l)[0].mean(0))[k]) for l in LB]; print('Bitcoin Sharpe by look-back since 2015',dict(zip(LB,np.round(q,2))),'mean %.2f sd %.2f'%(np.mean(q),np.std(q)))
# Bitcoin before the design window
b0=W['btc'].dropna(); 
for a,b in(('2011-01-01','2015-09-30'),('2013-01-01','2015-09-30')): ix,z=clean_(b0['2010-08-01':b]); x=pd.Series(one(z,False)['x'],ix)[a:b].values[:-1]; print('Bitcoin, daily close',a,b,'Sharpe %.2f (%.2f)'%(sh(x),bs(x)))
# coins
def coins(M,nm,mn=600):
    S=[];Tt=[];cal=pd.date_range('2013-01-01','2025-06-30'); Z=np.full((len(cal),len(M)),np.nan)
    for j,(ix,z) in enumerate(M.values()):
        x=one(z,False)['x'][60:-1]; 
        if len(x)<mn or x.std()<1e-6: continue
        S.append(sh(x)); Tt.append(len(x)/YR); i=(ix[60]-cal[0]).days; a=max(-i,0); Z[max(i,0):i+len(x),j]=(x/x.std())[a:]
    S=np.array(S);Tt=np.array(Tt); m=np.nanmean(Z,1); m=m[np.isfinite(m)]; n=len(Z); a=(np.random.default_rng(1).integers(0,n,(1000,n//91))[...,None]+np.arange(91))%n; a=a.reshape(1000,-1); num=np.nan_to_num(Z).sum(1); den=np.isfinite(Z).sum(1); wp=num.sum()/den.sum()*YR**.5; e=(num[a].sum(1)/den[a].sum(1)).std()*YR**.5
    C=pd.DataFrame(Z).corr(min_periods=300).values; rho=np.nanmean(C[np.triu_indices_from(C,1)]); tau2=S.var()-np.mean(1/Tt)*(1-rho); print(f'{nm}: {len(S)} coins, mean Sharpe {S.mean():.2f}, day-weighted {wp:.2f} ({e:.2f}), spread between coins {S.std():.2f}, link {rho:.2f}, true spread {max(tau2,0)**.5:.2f}'); return wp,e,max(tau2,0)**.5,S.mean()
R={}; R['used']=coins(old,'used Binance coins'); R['unused']=coins(u1,'unused coins'); R['old']=coins(u2,'coins 2013-17',400)
B=pd.read_parquet(RAW+'income/coins.parquet',columns=['s','date','qv']); first=B[pd.to_datetime(B.date)<'2019-01-01'].groupby('s').qv.median().sort_values(ascending=False).index[:21]; R['big']=coins({s:old[s] for s in first if s in old},'20 largest coins of 2017-18')
al=dict(old); al.update(u1); R['all']=coins(al,'all coins since 2017')
# ---- gold rule elsewhere
gf=pd.read_csv(RAW+'b1/GCF.csv',index_col=0,parse_dates=True); gf=cut(gf).close.dropna()
def grule(s,cost=.0032,tbd=None):
    s=s.dropna(); cal=s.reindex(pd.date_range(s.index[0],s.index[-1])).ffill(); sg=(cal.rolling(50).mean()>cal.rolling(200).mean()).reindex(s.index).astype(float).values; v=evol(s.values); H=gbook(s.values,sg,np.nan_to_num(v,nan=.01),0,.2); q=s.values; rr=np.r_[0,q[1:]/q[:-1]-1]; H0=np.r_[0,H[:-1]]; return pd.Series(H0*(rr-(tbd if tbd is not None else 0))-np.abs(np.diff(H,prepend=0))*cost,s.index).iloc[200:]
bl=pd.to_numeric(pd.read_csv(RAW+'t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').ffill()
z=grule(gf,tbd=(bl.reindex(gf.index,method='ffill')/100/252).values); s252=lambda x:x.mean()/x.std()*252**.5; e252=lambda x:bs(x.values,63)*(252/365)**.5
for a,b in(('2001-06-01','2015-09-30'),('2015-10-01','2025-06-30'),('2001-06-01','2025-06-30')): print('gold rule',a,b,'Sharpe over T-bills %.2f (%.2f)'%(s252(z[a:b]),e252(z[a:b])))
E_=pd.read_csv(RAW+'mind/etf22.csv',index_col=0,parse_dates=True); E_=cut(E_); Z=[]
for k_ in E_:
    if k_.upper() in('GLD','GC=F','IAU'): continue
    s=E_[k_].dropna()['2004':]; 
    if len(s)>1500: x=grule(s,.0005,(bl.reindex(s.index,method='ffill')/100/252).values); Z.append((x/x.std()).rename(k_))
Z=pd.concat(Z,axis=1); m=Z.mean(1).values; print('gold rule on',Z.shape[1],'other funds: mean Sharpe %.2f (%.2f)'%(np.nanmean(Z.values)*252**.5,(lambda a:(m[a].mean(1)).std()*252**.5)(((np.random.default_rng(1).integers(0,len(m),(1000,len(m)//63))[...,None]+np.arange(63))%len(m)).reshape(1000,-1))))
json.dump(dict(O=O,R=R,look=dict(zip(map(str,LB),q))),open(OUT+'middle_inputs.json','w'),default=float,indent=1)
