from run6 import *
from joblib import dump
for W in(real.btc(),real.gold()): w,V=weights(W); print('own E1 against spec.py, largest gap',np.abs(w['E1']-e1(W)[0]).max())
adv6.make('b_no_trend',0); T=[]; C={}; rows=[]; tm=0
for m in adv6.WORLDS:
    a='btc' if m[0]=='b' else 'gold'; yr=YR[a]
    for h in range(40):
        t=time.time(); W=adv6.make(m,h); t=time.time()-t; tm=max(tm,t) if h else tm; W2=adv6.make(m,h) if h<2 else W; B=len(W['p'])-1
        assert np.array_equal(W['p'],W2['p']) and len(W['lo'])==B and (W['lo']<=np.minimum(1,W['p'][1:]/W['p'][:-1])+1e-12).all() and np.isfinite(W['p']).all() and (W['p']>0).all() and len(W['ir'])==B//PPD[a]==len(W['fund']) and (len(W['ir'])-W['S0'])==(1095 if a=='btc' else 756)
        S0=W['S0']; w,V=e1(W); k=PPD[a]; n=B//k
        if h==0: assert np.abs(weights(W)[0]['E1']-w).max()<1e-12
        R=dict(cash=cash(W)[S0:],E1=one(W,w,V)[0][S0:],hold=one(W,weights(W)[0]['hold'],V)[0][S0:],A=ret(W,'A'),B=ret(W,'B')); R['half']=.5*R['cash']+.5*R['E1']; C[m,h]=R
        rows.append(dict(world=m,h=h,market=100*np.log(W['p'][-1]/W['p'][S0*k])/3,size=w[S0*k:].mean(),**{f'ret_{s}':cagr(np.clip(x,-.95,None),yr) for s,x in R.items()},**{f'fall_{s}':fall(x) for s,x in R.items()}))
D=pd.DataFrame(rows); D.to_csv('out_adv.csv',index=False,float_format='%.3f'); dump(C,'/tmp/adv6_C.pkl'); print('slowest world s',round(tm,3))
G=D.groupby('world',sort=False); O=pd.DataFrame({s:np.expm1(G[f'ret_{s}'].apply(lambda x:np.log1p(x/100).mean()))*100 for s in('cash','hold','E1','half')}); O['err']=G.ret_E1.std()/40**.5; O['lose']=D.assign(x=D.ret_E1<D.ret_cash).groupby('world',sort=False).x.mean()
for s in('hold','E1','half'): O[s+'_f50']=G[f'fall_{s}'].median(); O[s+'_f90']=G[f'fall_{s}'].quantile(.9)
O['market']=G.market.mean(); O['size']=G['size'].mean(); print(O.round(1).to_string())
