"""python3 -B table5.py <set> <bank...>: each candidate against E1 made smaller (k) and with only Bitcoin smaller (b), same typical fall, same 90% fall; errors between worlds"""
import sys,glob,numpy as np,pandas as pd
def load(sn,banks): return pd.concat([pd.read_pickle(f) for b in banks for f in glob.glob(f'/tmp/in/{b}_{sn}_?.pkl')])
def at(f,F,R): i=np.argsort(F); F=np.asarray(F)[i]; R=np.asarray(R)[i]; return np.interp(f,F,R) if f<=F[-1] else R[-1]+(f-F[-1])*(R[-1]-R[-2])/max(F[-1]-F[-2],1e-9)
def comp(D,by=('bank','world')):
    A=D.groupby([*by,'name']).agg(ret=('ret','mean'),fall=('fall','median'),f90=('fall',lambda x:x.quantile(.9)),inf=('infall','median'),sw=('sw','mean'),topo=('topo','sum'),topb=('topb','sum')).reset_index(); O=[]
    for w,g in A.groupby(list(by)):
        g=g.set_index('name'); N=[n for n in g.index if n!='T' and not(n[:3] in('E1k','E1b','E1g'))]
        for n in N:
            o=dict(bank=w[0],world=w[1],name=n,ret=g.ret[n],fall=g.fall[n],f90=g.f90[n],kept=100*g.topo[n]/max(g.topb[n],1e-9))
            for r in 'kbg':
                K=(['T'] if r=='k' else [])+['E1']+[z for z in g.index if z[:3]=='E1'+r]
                for m in('fall','f90','inf','sw'): o[r+'_'+m]=g.ret[n]-at(g[m][n],g[m][K],g.ret[K])
            O.append(o)
    return pd.DataFrame(O)
se=lambda x:x.std()/len(x)**.5
if __name__=='__main__':
    pd.set_option('display.width',250,'display.max_columns',50,'display.max_rows',400); D=load(sys.argv[1],sys.argv[2:]); T=comp(D); T['kind']=np.where(T.world.str[0]=='o','ord','hard')
    for k,g in T.groupby('kind'):
        G=g.groupby('name'); X=G[['ret','fall','f90','kept']].mean()
        for c in('k_fall','b_fall','g_fall','k_f90','k_inf','k_sw','b_sw'): X[c]=G[c].mean(); X[c+'_e']=G[c].apply(se)
        if k=='hard':
            for b in g.bank.unique(): X[b]=g[g.bank==b].groupby('name').k_fall.mean(); X[b+'_e']=g[g.bank==b].groupby('name').k_fall.apply(se)
            X['wins']=G.k_fall.apply(lambda x:(x>0).mean()*100)
        print(k); print(X.round(2).to_string())
    T.to_csv(f'out_{sys.argv[1]}.csv',index=False,float_format='%.3f')
