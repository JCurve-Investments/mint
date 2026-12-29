"""python3 -B table4.py <bank> <set> : means by family; advantage at the same typical fall over smaller X0 and smaller X1 (error between worlds; spread between mechanisms)"""
import sys,glob,numpy as np,pandas as pd
def load(b,s): return pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(f'/tmp/fu/{b}_{s}_*.pkl'))])
def at(f,F,R):
    i=np.argsort(F); F=np.asarray(F)[i]; R=np.asarray(R)[i]; j=min(max(np.searchsorted(F,f),1),len(F)-1); d=F[j]-F[j-1]; return R[j-1]+(R[j]-R[j-1])*(f-F[j-1])/d if abs(d)>1e-6 else R[j]
def isriv(n): return len(n)>3 and n[2]=='k' and n[:2] in('X0','X1')
def adv(D,cell,fc='fall'):
    """per cell: candidate's mean return less that of a smaller X0 / X1 with the same typical fall"""
    G=D.groupby(cell+['name']).agg(ret=('ret','mean'),f=(fc,'median')).reset_index(); o=[]
    for c,g in G.groupby(cell):
        g=g.set_index('name'); 
        for n in g.index:
            if isriv(n) or n in('Bitcoin','T-bills'): continue
            r=dict(zip(cell,c if isinstance(c,tuple) else (c,)))|dict(name=n)
            for b in('X0','X1'):
                S=[b]+[m for m in g.index if isriv(m) and m[:2]==b]; F=np.r_[0,g.f[S]]; R=np.r_[g.ret['T-bills'],g.ret[S]]; r['adv_'+b]=g.ret[n]-at(g.f[n],F,R)
            o.append(r)
    return pd.DataFrame(o)
def summary(D,order=None):
    D=D.copy(); D['kind']=np.where(D.world.str[0]=='o','ordinary','stress'); nm=[n for n in dict.fromkeys(D.name) if not isriv(n)]; A=adv(D,['world']); A['kind']=np.where(A.world.str[0]=='o','ordinary','stress'); B=adv(D,['world','mech']); B['kind']=np.where(B.world.str[0]=='o','ordinary','stress'); se=lambda x:x.std(ddof=1)/len(x)**.5; out=[]
    for n in nm:
        d=D[D.name==n]; r=dict(name=n)
        for k in('stress','ordinary'):
            q=d[d.kind==k]; r|={k[:3]+' ret':q.ret.mean(),k[:3]+' fall':q.groupby('world').fall.median().mean(),k[:3]+' f95':q.groupby('world').fall.quantile(.95).mean()}
            for b in('X0','X1'):
                a=A[(A.name==n)&(A.kind==k)]['adv_'+b]; m=B[(B.name==n)&(B.kind==k)].groupby('mech')['adv_'+b].mean()
                if len(a): r[f'{k[:3]} v{b}']=f'{a.mean():+.2f} ({se(a):.2f}|{se(m):.2f})'
        q=d[d.kind=='stress']; r['kept']=100*d.topo.sum()/max(d.topb.sum(),1e-9) if 'topo' in d and d.topo.notna().any() else np.nan; out.append(r)
    return pd.DataFrame(out),A
if __name__=='__main__':
    pd.set_option('display.width',260,'display.max_columns',60,'display.max_rows',500); b,s=sys.argv[1:3]; D=load(b,s); T,A=summary(D); T.to_csv(f'out/{b}_{s}.csv',index=False,float_format='%.3f'); A.to_csv(f'out/{b}_{s}_adv.csv',index=False,float_format='%.3f'); print(len(D),D.h.nunique(),'histories a world'); print(T.round(2).to_string(index=False))
    N=[n for n in dict.fromkeys(A.name) if n[0]!='V']; print('ADVANTAGE OVER SMALLER X1 BY FAMILY'); print(A.pivot(index='world',columns='name',values='adv_X1')[N].round(2).to_string()); print('TYPICAL FALL'); print(D[D.name.isin(N)].pivot_table(index='world',columns='name',values='fall',aggfunc='median')[N].round(1).to_string())
