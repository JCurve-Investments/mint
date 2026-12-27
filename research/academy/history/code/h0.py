from lib import *
M=world(); I=allin(M)
for n,(b,k,ma,ev) in {'6':('e',{},True,True),'2':('m',dict(crash=0),False,False)}.items():
    X=ledger(M,I[b],**k); S,st,p=btc_layers(M,ma,ev); print(n,X.err,'books',np.abs(S[-1].mean(0)-I[b].wb).max(),'E',X.E[-1]); G,B,gap,vg=gold_layers(M,ev); print('gold',np.abs(G[-1][1:]-I[b].wg[:-1]).max())
    r=M.p[6::6]/M.p[:-6:6]-1; bp=.5*(S[-1].mean(0)*r).reshape(-1,4).sum(1); e=X.L.div(X.E[:-1],axis=0); rg=np.r_[0,I[b].pg[1:]/I[b].pg[:-1]-1]; print('points since Oct 15',100*e.iloc[T0:].sum().round(4).to_dict() if 0 else (100*e.iloc[T0:].sum()).round(1).to_dict(),'books',100*bp[T0:].sum(),50*(G[-1]*rg)[T0:].sum())
    print([len(spells(S[-1][h][4*T0:]>0)) for h in range(4)],len(spells(S[-1].max(0)[4*T0:]>0)),len(spells(G[-1][T0:]>0)))
