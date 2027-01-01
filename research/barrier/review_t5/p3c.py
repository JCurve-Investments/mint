from p3 import *
o=build(U,p1); q=build(['btc'],p1); T=len(cal); rng=np.random.default_rng(8); d=pooled(q)-pooled(o); db=[(lambda i:pooled(q,idx=i)-pooled(o,idx=i))(blocks(T,60,rng)) for _ in range(400)]
print('Bitcoin less other coins, same measure: %+.3f (%.3f)'%(d,np.std(db)))
# match of P1 border noise on BTC: link of P1 after W, and W after P1
run('Bitcoin P1 after its W',build(['btc'],p1,extra=lambda a:dict(w=WB.shift(1))),150,15); run('Bitcoin W, same days',build(['btc'],lambda a:WB),150,15)
run('Bitcoin P2',build(['btc'],lambda a:P['P2'][a]),150,15)
S=obm('spent_value_ge365d_btc').rolling(7).sum()/obm('supply_btc'); sl=z365(S-( (D['btc'].SplyAct1yr.diff(7)-D['btc'].SplyCur.diff(7))/D['btc'].SplyCur)); run('Bitcoin: coins falling asleep alone (W level less P1)',build(['btc'],lambda a:sl),150,15)
# one look: error for 549 days from exam-size windows
p=price(); W=zlog(obm('spent_value_ge365d_btc'),obm('supply_btc')); Y=zlog(obm('spent_value_lt155d_btc'),obm('supply_btc')); lp=np.log(p)
L=[]; 
for st in pd.date_range('2013-01-01','2023-12-20',freq='61D'):
    dd=pd.concat([W.shift(1),lp.shift(-5)-lp,lp.diff(30),Y.shift(1)],axis=1).loc[st:st+pd.Timedelta(days=543)].dropna().values; L.append((plink(dd[:,0],dd[:,1],dd[:,2:]),shiftnull(dd[:,0],dd[:,1],dd[:,2:],step=3).std()))
L=np.array(L); se=L[:,1].mean(); print('549-day windows: mean link %.3f, spread %.3f, mean shift error %.3f, share positive %.2f'%(L[:,0].mean(),L[:,0].std(),se,(L[:,0]>0).mean()))
for e in(.1,.05): print('power one-sided 5% for',e,round(norm.sf(1.645-e/se),2),'two-sided',round(norm.sf(1.96-e/se),2),'; chance to exclude .10 if truth 0:',round(norm.sf(1.645-.1/se),2))
