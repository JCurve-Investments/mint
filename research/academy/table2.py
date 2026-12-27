import pandas as pd,glob,sys; pd.set_option('display.width',260,'display.max_rows',400,'display.max_columns',40)
job,bank=sys.argv[1:3]; D=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f'/tmp/w/raw_{job}_{bank}_?.csv'))]); D.to_csv(f'/home/user/mint/research/academy/out/{job}_{bank}.csv',index=False,float_format='%.4g')
T=lambda v,q=D:q.pivot_table(index='name',columns='family',values=v,sort=False)
if job=='level2':
    x=T('eq'); x.insert(0,'mean',x.mean(axis=1)); print(x.round(2)); y=T('eq_fall'); y.insert(0,'mean',y.mean(axis=1)); print(y.round(2))
    print(D[D.name.isin(list('12346')+['R2','R3','R4','R6'])].groupby('name',sort=False)[['ret','ret10','fall_med','fall90','es_month','years_up','loss','cost','turn','use','capture','up','side','down','under','cash','swing']].mean().round(2))
else:
    for v in('ret_med','ret10','fall_med','fall90','years_up','loss','eq','capture','under'): print(v); print(T(v).T.round(1).to_string())
    print(D.groupby('family',sort=False).tbill.mean())
