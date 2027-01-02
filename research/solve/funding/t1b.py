"""Checks on T1: always held, whole shares, $1 orders, dates moved, worst MINT months, tail"""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from t1 import *
al=pd.Series(1.,ix); al.iloc[-1]=0
R=pair(ix,w,C,B,p.tb,1); A=pair(ix,al,C,B,p.tb,1); print('sleeve T1',stat(R.main,'2022'),'always held: all',stat(A.main),'2022',stat(A.main,'2022'),years(A.main)); print('resets a year since 2022',round(R.cost['2022':].gt(0).sum()/3.5,1),'for always',round(A.cost['2022':].gt(0).sum()/3.5,1),'band cost a year %.2f'%(100*R.cost['2022':].sum()/3.5))
for z in(1.,.35):
    for M in(4000,): n=R.cost['2022':].gt(0).sum()/3.5; print(f'${z} an order at ${M}: costs {100*n*2*z/M:.2f} points on the sleeve')
g=np.random.default_rng(3); L=len(ix); v=np.array([(stat(x:=pair(ix,np.roll(w.values,int(s)),C,B,p.tb,1).main)[0],stat(x,'2022')[0]) for s in g.integers(40,L-40,200)]); print('rule moved to other dates: all mean %.2f, share as good %.3f; 2022 on mean %.2f share as good %.3f'%(v[:,0].mean(),(v[:,0]>=stat(R.main)[0]).mean(),v[:,1].mean(),(v[:,1]>=stat(R.main,'2022')[0]).mean()))
M=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True).e1/2; gb=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True).e1; M=M+gb.reindex(M.index).fillna(0)/2; mm=M.groupby(M.index.to_period('M')).sum().rename('m'); q=(.4*R.main).groupby(ix.to_period('M')).sum().rename('q'); z=pd.concat([mm,q],axis=1).dropna(); print('link months %.2f'%z.corr().iloc[0,1],'since 2022 %.2f'%z['2022':].corr().iloc[0,1],'ten worst MINT months: pair on account %.2f'%(100*z.nsmallest(10,'m').q.sum())); print('worst month of the pair on the account %.2f'%(100*q.min()),'swing a year %.2f'%(100*q['2022':].std()*12**.5))
# night jumps before the pair can be put back: short fund -1x and coin
for j in(-.5,-.25,.25,.5,.9): print('jump %+.0f%%: pair loses %.2f of the sleeve at full balance; 5%% off balance %.2f'%(100*j,0,100*.05*abs(j)))
for a,zf in(('2022','2022 on'),('2023','2023 on')): on=w[a:]>0; print(zf,'on %.2f'%on.mean(),'basis less bills when on %.2f'%(100*(p.yb-p.rf)[a:][on].mean()))
h=A.main['2022':]; 
# three keepers
K={s:yh(s).reindex(ix).pct_change() for s in('IBIT','FBTC','HODL','BTCW','EZBC')}; k3=pd.concat([K[s] for s in('IBIT','FBTC','HODL')],axis=1).mean(1,skipna=False); rk=k3.where(k3.notna(),C); print('three keepers instead of one: since 2024',stat(pair(ix,w,rk,B,p.tb,1).main,'2024-01-12'),'one',stat(R.main,'2024-01-12'))
