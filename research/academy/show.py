"""python3 -B show.py <job> <bank>: joins the parts of a run into out/<job>_<bank>.csv and prints families"""
import sys,glob,pandas as pd,numpy as np
job,bank=sys.argv[1:3]; D=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f'/tmp/w/raw_{job}_{bank}_?.csv'))]); D.to_csv(f'out/{job}_{bank}.csv',index=False,float_format='%.4g'); pd.set_option('display.width',250,'display.max_rows',400,'display.max_columns',40)
fam=['neutral','rising','falling','sideways','recovery','regime','cross','extreme','operations','adversarial']; fam+=[f for f in D.family.unique() if f not in fam]
def tab(v): return D.pivot_table(index='name',columns='family',values=v,sort=False).reindex(columns=[f for f in fam if f in set(D.family)])
print('RETURN mean\n',tab('ret')[lambda x:x.index.str.len()==1].round(1)); print('typical fall\n',tab('fall_med')[lambda x:x.index.str.len()==1].round(1))
x=tab('eq'); x['mean']=x.mean(1); print('GAIN AT EQUAL SWING (vs 6; versions vs 2)\n',x.round(2)); y=tab('eq_fall'); y['mean']=y.mean(1); print('FALL CHANGE AT EQUAL SWING\n',y.round(2)); print('raw gain\n',tab('raw').round(2))
