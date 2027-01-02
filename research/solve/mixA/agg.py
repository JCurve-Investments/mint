import pandas as pd,numpy as np,glob
H='/home/user/mint/research/solve/mixA/'; D=pd.concat([pd.read_csv(f,dtype=dict(plan=str)) for f in sorted(glob.glob(H+'raw_*_?.csv'))]); K=['fall_med','yrs_med','fall_avg','yrs_avg']; n=6
a=D.groupby(['plan','tag'],sort=False)[K+['riv_med','riv_avg','rfall_med','ryrs_med','f95_med','ret_med','fall','yrs']]; m,e=a.mean(),a.std()/n**.5; T=m.copy()
for k in K: T[k+'_e']=e[k]
T=T[sum([[k,k+'_e'] for k in K],[])+['riv_med','riv_avg','rfall_med','ryrs_med','f95_med','ret_med','fall','yrs']]; T.round(3).to_csv(H+'table.csv'); pd.set_option('display.width',250); print(T.round(2).to_string())
M=D[D.tag=='MAIN']; print(M[M.plan.isin(['14','10'])].groupby('plan')[['planned','me_size','dayloss','mswing','pswing','real_mean','sy_cat','sy_pair','sy_me','btc_above_bills','gold_above_bills','link_together','link_cat','link_pair','link_me','link_cat_me']].mean().round(3).T); R=D[D.tag=='REDRAW']; print('redrawn records, spread and range',R.groupby('plan')[K].agg(['mean','std','min','max']).round(1).to_string())
x=M[M.plan=='14']; pl,ps=x.planned.mean(),x.pswing.mean(); print('planned %.3f swing %.3f reward %.3f; less shared day %.3f; reward error over seeds %.4f; extra points for .35: %.3f'%(pl,ps,pl/ps,(pl-x.dayloss.mean()/10)/ps,(x.planned/x.pswing).std()/6**.5,.35*ps-pl),'without pair tail etc: literal sizes .15/.25/.40:',.15*1.2+.25*.53+.4*1.519)
def be(plan,keys,mark,seeds=None):
    o=[]
    for s in range(1,7):
        q=D[(D.plan==plan)&(D.seed==s)&(D.tag.str.match(r'^d-?\d?\.')|(D.tag=='MAIN'))].assign(d=lambda z:z.d.fillna(0)).sort_values('d'); y=q[keys].max(axis=1).values; o.append(np.interp(-mark,-y,q.d.values))
    return np.mean(o),np.std(o,ddof=1)/6**.5
for plan in('14','10'):
    for nm,keys,mark in(('fall',['fall_med','fall_avg'],-10),('years',['yrs_med','yrs_avg'],-3)):
        d,er=be(plan,keys,mark); print(f'{plan} {nm}: extra points on account {d:+.2f} ({er:.2f}) -> together {pl+d:.2f} points, reward {(pl+d)/ps:.2f}; or disaster bonds {1.2+d/.15:.1f} points, or pair {.53+d/.25:.1f} points, or month end reward {.31+d/(x.me_size.mean()*4.9):.2f}; order cost allowed ${-100*d:.0f}')
        q=T.loc[plan]; L=[(-.3,'link with MINT -.3'),(-.15,'link with MINT -.15'),(0,'link with MINT 0'),(.1,'MAIN')]; y=[q.loc[t,keys].max() for _,t in L]; print('    link with MINT needed (others .1): %.2f'%np.interp(mark,y,[l for l,_ in L]))
