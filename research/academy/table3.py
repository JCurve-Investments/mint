"""Tables of the repair run: python3 -B table3.py repair|future2"""
import pandas as pd,glob,sys; pd.set_option('display.width',280,'display.max_rows',400,'display.max_columns',60)
j=sys.argv[1]; D=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f'/tmp/w/raw_{j}_9_?.csv'))]); D.to_csv(f'out/{j}.csv',index=False,float_format='%.4g')
W=D.groupby(['family','world','name'],sort=False).mean(numeric_only=True).reset_index()
if j=='repair':
    print('worlds',W.world.nunique()); V=W[W.name.isin(list('123456'))]
    for v in('ret','fall_med','loss','years_up'): print(v); print(V.pivot_table(index='family',columns='name',values=v,sort=False).assign(n=V.groupby('family').world.nunique()).round(1))
    print(V.groupby('name')[['ret','ret10','fall_med','fall90','es_month','years_up','loss','cost','turn','use','capture','up','side','down','under']].mean().round(2))
    X=W[~W.name.isin(list('123456'))]; q=X.pivot_table(index='name',columns='family',values='eq',sort=False); g=X.groupby('name',sort=False); q.insert(0,'mean',g.eq.mean()); q.insert(1,'err_w',g.eq.std()/g.world.nunique()**.5); q.insert(2,'fallchg',g.eq_fall.mean()); print(q.round(2))
    s=V[V.name=='6'].sort_values('ret')[['world','ret','fall_med']]; print(s.head(12).round(1).to_string(),s.tail(6).round(1).to_string())
else:
    for v in('ret_med','ret10','fall_med','fall90','years_up','loss','eq'): print(v); print(D.pivot_table(index='family',columns='name',values=v,sort=False).round(1).to_string())
