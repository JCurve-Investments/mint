import sys; from spec import *
bank,a=sys.argv[1:]; D=pd.read_pickle(f'/tmp/in/{bank}_{a}.pkl'); G=D.groupby(['world','form']).agg(ret=('ret','mean'),fall=('fall','median'),f90=('fall',lambda x:x.quantile(.9)),sw=('sw','mean'),lossy=('lossy','mean'),wyear=('wyear','median'),sharpe=('sharpe','mean'),sortino=('sortino','mean'),under=('under','median'),lose=('ret',lambda x:100*(x<0).mean())).reset_index(); O=[]
KS=['only cash','k10','k25','k40','k55','k70','k85','only E1','k120','k150','k200']
def at(x,F,R): i=np.argsort(F); return np.interp(x,np.asarray(F)[i],np.asarray(R)[i])
for w,g in G.groupby('world'):
    g=g.set_index('form')
    for f in g.index:
        if f not in KS or f=='only E1': O.append(dict(world=w,form=f,**{m:at(g[m][f],[g[m][k] for k in KS],[g.ret[k] for k in KS])*-1+g.ret[f] for m in('fall','f90','sw')}))
O=pd.DataFrame(O); O['kind']=np.where(O.world.str[2]=='o','ordinary','hard'); G['kind']=np.where(G.world.str[2]=='o','ordinary','hard'); pd.set_option('display.width',230,'display.max_rows',300)
g=O.groupby(['kind','form'])[['fall','f90','sw']]; print(bank,a,'gain a year against a smaller E1 (log points)'); print(pd.concat([g.mean(),g.sem().add_suffix('_err')],axis=1).round(2).to_string()); m=G.groupby(['kind','form'])[['ret','fall','f90','lossy','lose','wyear','sharpe','sortino','under']].mean(); print(m.round(2).to_string())
O.to_csv(f'out_{bank}_{a}.csv',index=False); G.to_csv(f'out_{bank}_{a}_levels.csv',index=False)
P=G[G.form.str.startswith('only ')].pivot(index='world',columns='form',values='ret'); P.columns=[c[5:] for c in P.columns]; print(P.round(1).to_string())
