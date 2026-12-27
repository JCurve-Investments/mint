"""python3 -B table.py <job> <bank> <sev>: prints families and mechanisms, writes out/<job>_<bank>_<sev>.csv"""
import sys,glob,pickle,numpy as np,pandas as pd
def load(pat): return sum([pickle.load(open(f,'rb')) for f in sorted(glob.glob(pat))],[])
def report(O,out=None,mech=4):
    rows=[]; er=lambda v:np.std(v,ddof=1)/len(v)**.5
    for o in O: rows.append({k:o[k] for k in('family','world','name','scale','kept','losers','cost','use')}|dict(ret=o['ret'].mean(),fall=np.median(o['fall']),eq=o['eq'].mean(),err=er(o['eq']),dn=o['dn'].mean() if 'dn' in o else np.nan,eqfall=o['eqfall'].mean())|{f'm{m}':o['eq'][m::mech].mean() for m in range(mech)})
    D=pd.DataFrame(rows); pd.set_option('display.width',230,'display.max_rows',500,'display.max_columns',40)
    if out: D.to_csv(out,index=False,float_format='%.4g')
    nm=list(dict.fromkeys(D.name)); g=D.groupby(['name','family']); E=g.eq.mean().unstack().loc[nm]; S=g.err.apply(lambda e:(e**2).sum()**.5/len(e)).unstack().loc[nm]
    print('GAIN AT EQUAL SWING (error)\n',(E.round(2).astype(str)+' ('+S.round(2).astype(str)+')').to_string()); print('SAME WITHOUT A LOAN\n',g.dn.mean().unstack().loc[nm].round(2).to_string()); print('FALL CHANGE AT EQUAL SWING\n',g.eqfall.mean().unstack().loc[nm].round(1).to_string()); print('GREAT WINNERS KEPT %\n',g.kept.mean().unstack().loc[nm].round(0).to_string())
    print('RETURN\n',g.ret.mean().unstack().loc[nm].round(1).to_string()); print('TYPICAL FALL\n',g.fall.mean().unstack().loc[nm].round(1).to_string()); print('BY MECHANISM\n',D.groupby(['name','family'])[[f'm{m}' for m in range(mech)]].mean().round(2).unstack(0).swaplevel(axis=1).sort_index(axis=1)[[n for n in nm if n!='6' and n!='small' and n!='RH'][:9]].to_string()); return D
if __name__=='__main__': j,b,s=sys.argv[1:4]; report(load(f'/tmp/w/pg_{j}_{b}_{s}_?.pkl'),f'out/{j}_{b}_{s}.csv',5 if b=='1' else 4)
