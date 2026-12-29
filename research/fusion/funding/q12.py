from lib import *
def err(a,b): ix=eng.cb(len(a),1000,seed=11); return (cagr(a[ix])-cagr(b[ix])).std()
I=targets(M); r0=one3(M,X0,'6',{},{})[0]; h,L,Q=hedge(M,I); print('identity',np.abs(h-r0).max())
f0,_,_=hedge(M,I,fund=M.ir*365,mult=0.); p0,_=plain(M,I,mult=0.); w=win('2015-10-01'); print('no costs, funding = T-bills: hedge, plain',cagr(f0[w]),cagr(p0[w]))
P=paths(M); rows=[]; dec=[]; RET={}
for a2 in(0,1):
    I=targets(M,a2); pl_,pq=plain(M,I); fu,W,G=funds(M,I,a2); fn,_,_=funds(M,I,a2,crash=0.); wait=pl_-np.clip(.425-pq.B.values,0,None)*M.ir; RET[a2,'plain']=pl_; RET[a2,'funds']=fu
    grid=np.arange(-.10,.201,.05); H={}
    for k,f in (P|{f'g{x:.2f}':np.full(len(RD),x) for x in grid}).items(): H[k]=hedge(M,I,fund=f); RET[a2,'h'+k]=H[k][0]
    for s,s0 in STARTS.items():
        w=win(s0)
        for n,x in dict(plain=pl_,plain_dollars_wait_at_exchange=wait,funds=fu,funds_no_crash=fn).items(): rows.append((a2,s,n,cagr(x[w]),fall(x[w]),0,0,0,0))
        for k in P: x=H[k][0]; rows.append((a2,s,'hedge '+k,cagr(x[w]),fall(x[w]),cagr(x[w])-cagr(pl_[w]),err(x[w],pl_[w]),cagr(x[w])-cagr(fu[w]),err(x[w],fu[w])))
        y=np.array([cagr(H[f'g{x:.2f}'][0][w]) for x in grid]); print(a2,s,'breakeven vs plain, wait, funds',[round(100*np.interp(cagr(z[w]),y,grid),2) for z in(pl_,wait,fu)],'slope per 1%',(y[-1]-y[0])/30, 'T-bill avg',M.ir[w].mean()*36500,'actual fund avg',P['actual'][w].mean()*100)
        for k in P:
            q=H[k][2][w].mean()*36500; l=H[k][1]; c=np.diff(l.cost.values)/l.E.values[:-1]; tot=c[w].mean()*36500; q0=H[k][2].q0[w].mean()*100; sf=(P[k]*H[k][2].q0)[w].sum()/H[k][2].q0[w].sum()*100
            dec.append((a2,s,'hedge '+k,q.fund_recv,q.fund_paid,q.fund_long,-q.c_contract,-(tot-q.c_contract-q.c_goldtrade),q.coinfee,q.dint,q.tbill,q0,sf))
        q=pq[w].mean(); dec.append((a2,s,'plain',0,0,0,-q.c_coin*36500,0,0,0,q.tbill*36500,q.B*100,0)); print('gold trade',q.c_gold*36500,H['3%'][2].c_goldtrade[w].mean()*36500,'plain trades/y',q.n*365,'turn',q.turn*365)
pd.set_option('display.width',250); R=pd.DataFrame(rows,columns='A2 start form ret fall less_plain err less_funds errf'.split()); D=pd.DataFrame(dec,columns='A2 start form recv paid long c_contract c_cointrades coinfundfee dollar_interest tbill short_avg fund_when_short'.split())
R.to_csv(OUTF+'q1_returns.csv',index=False,float_format='%.3f'); D.to_csv(OUTF+'q1_split.csv',index=False,float_format='%.3f'); print(R.round(2).to_string()); print(D.round(2).to_string())
import pickle; pickle.dump(RET,open('/tmp/fu_ret.pkl','wb'))
print('---- Q2')
I=targets(M)
for k in('3%','actual','-10%','linked'):
    h,L,Q=hedge(M,I,fund=P[k])
    for s,s0 in STARTS.items():
        w=win(s0); q=Q[w]; l=L.iloc[:-1][w]; yr=w.sum()/365; print(k,s,'moves/y dollars %.1f coins %.1f crash %.1f'%(q.nD.sum()/yr,q.nCoin.sum()/yr,q.nK.sum()/yr),'size dollars mean %.1f max %.1f coins mean %.1f max %.1f'%tuple(100*z for z in(q.m_D[q.nD>0].mean(),q.m_D.max(),q.m_coin[q.nCoin>0].mean() if q.nCoin.sum() else 0,q.m_coin.max())),'close-mult min %.2f 1pct %.2f 5pct %.2f med %.2f'%tuple(np.quantile(q.mult_close,z) for z in(0,.01,.05,.5)),'day',str(RD[w][q.mult_close.values.argmin()])[:10],'cover min %.2f'%q.cover.min(),'day',str(RD[w][q.cover.values.argmin()])[:10],'max hour rise',q.hourrise.max(),'D/E min %.3f max %.3f'%((l.D/l.E).min(),(l.D/l.E).max()),'free T min %.3f'%((l['T']/l.E).min()),'T+K min %.3f'%(((l['T']+l.K)/l.E).min()),'net to exch in worst day')
r=np.concatenate([M.H/M.p[:-1]-1]); print('largest hourly high rise, all hours',np.sort(r)[-5:],'max close-to-close 5 days',(M.p[120:]/M.p[:-120]).max())
