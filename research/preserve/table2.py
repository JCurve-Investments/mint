"""python3 -B table2.py <bank> [mechanisms] : advantage over the two rivals at the same typical fall, by family; error between worlds (or mechanisms where there is one world)"""
import sys,glob,numpy as np,pandas as pd
def load(b): return pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(f'/tmp/pr/{b}_?.pkl'))])
def at(f,F,R):
    """return of the rival whose typical fall is f; straight line between sizes, extended at the ends"""
    i=np.argsort(F); F=np.asarray(F)[i]; R=np.asarray(R)[i]; j=min(max(np.searchsorted(F,f),1),len(F)-1); d=F[j]-F[j-1]; return R[j-1]+(R[j]-R[j-1])*(f-F[j-1])/d if abs(d)>1e-6 else R[j]
def table(D,names=None):
    G=D.groupby(['fam','ver','cell','name']).agg(ret=('ret','mean'),fall=('fall','median'),f90=('fall',lambda x:x.quantile(.9)),b=('topb','sum'),o=('topo','sum')).reset_index(); out=[]
    for (fa,v,c),g in G.groupby(['fam','ver','cell']):
        g=g.set_index('name'); 
        for n in g.index:
            if n[0]=='k': continue
            r=dict(fam=fa,ver=v,cell=c,name=n,ret=g.ret[n],fall=g.fall[n],f90=g.f90[n],dret=g.ret[n]-g.ret['base'],dfall=g.fall[n]-g.fall['base'],kept=100*g.o[n]/max(g.b[n],1e-9))
            for q in('k','kb'):
                S=['base']+[m for m in g.index if m.rstrip('0123456789')==q]; r['adv_'+q]=g.ret[n]-at(g.fall[n],g.fall[S],g.ret[S])
            r['adv']=min(r['adv_k'],r['adv_kb']); out.append(r)
    return pd.DataFrame(out)
def show(T,vers='6'):
    for v in vers:
        t=T[T.ver==v]; nm=list(dict.fromkeys(t.name)); e=lambda x:x.std(ddof=1)/len(x)**.5
        for q,l in(('ret','RETURN'),('fall','TYPICAL FALL'),('kept','WINNERS KEPT')): print(f'version {v} {l}\n',t.groupby(['name','fam'])[q].mean().unstack().loc[nm].round(1).to_string())
        for q,l in(('adv_k','AGAINST A SMALLER VERSION AT THE SAME FALL (error between worlds)'),('adv_kb','AGAINST LESS BITCOIN AT THE SAME FALL')):
            g=t.groupby(['name','fam'])[q]; print(f'version {v} {l}\n',(g.mean().round(2).astype(str)+' ('+g.apply(e).round(2).astype(str)+')').unstack().loc[nm].to_string())
def swap(T,D,crash,ords):
    """rival sized to the same fall in the crash family: its ordinary return against the candidate's"""
    out=[]
    for v in '2346':
        m=D[D.ver==v].groupby(['fam','name']).agg(ret=('ret','mean'),fall=('fall','median'))
        for n in dict.fromkeys(D.name):
            if n[0]=='k' or n=='base' or ('calm_crash',n) not in m.index and (crash,n) not in m.index: continue
            r=dict(ver=v,name=n,crash_fall=m.fall[crash,n],was=m.fall[crash,'base'])
            for q in('k','kb'):
                S=['base']+[z for z in dict.fromkeys(D.name) if z.rstrip('0123456789')==q]
                for o in ords: r[f'{o} less {q}']=m.ret[o,n]-at(m.fall[crash,n],m.fall[crash][S].values,m.ret[o][S].values)
            out.append(r)
    return pd.DataFrame(out)
if __name__=='__main__':
    pd.set_option('display.width',230,'display.max_columns',40,'display.max_rows',500); b=sys.argv[1]; D=load(b); D['cell']=D.world if b!='calm' else D.h%8; T=table(D); T.to_csv(f'out/{b}.csv',index=False,float_format='%.3f'); show(T,sys.argv[2] if len(sys.argv)>2 else '6')
