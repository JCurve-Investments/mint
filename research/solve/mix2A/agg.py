import pandas as pd,numpy as np,glob
H='/home/user/mint/research/solve/mix2A/'; D=pd.concat([pd.read_csv(f,dtype=dict(plan=str)) for f in sorted(glob.glob(H+'raw_*.csv'))]); K=['fall_med','yrs_med','fall_avg','yrs_avg']; n=6**.5
g=D.groupby(['plan','tag'],sort=False)[K+['riv_med','rfall_med','ryrs_med','f95_med','ret_med','fall','yrs']]; T=g.mean(); e=g.std()/n
for k in K: T[k+'_e']=e[k]
T['worst_fall']=T[['fall_med','fall_avg']].max(axis=1); T['worst_yrs']=T[['yrs_med','yrs_avg']].max(axis=1); T.round(3).to_csv(H+'table.csv'); pd.set_option('display.width',250); print(T[['fall_med','fall_med_e','yrs_med','yrs_med_e','fall_avg','fall_avg_e','yrs_avg','yrs_avg_e','riv_med','ret_med','fall','yrs','f95_med','rfall_med','ryrs_med']].round(2).to_string())
M=D[D.tag=='MAIN']; x=M[M.plan=='14']; print(M[M.plan.isin(['14','10'])].groupby('plan').mean(numeric_only=True)[['planned','me_size','dayloss','pswing','crash_swing','two_swing','real_mean','crash_mean','linked','link_crash','link_crash_shape','link_two','link_all','sy_pair','sy_me']].round(3).T)
pl,ps=x.planned.mean(),x.pswing.mean(); print('reward %.3f, all costs on top off %.3f, error %.4f'%(pl/ps,x.real_mean.mean()/ps,(x.planned/x.pswing).std()/n))
R=D[D.tag=='REDRAW'].copy(); R['f']=R[['fall_med','fall_avg']].max(axis=1); R['y']=R[['yrs_med','yrs_avg']].max(axis=1); print(R[['seed','plan','f','y']].sort_values(['plan','seed']).round(1).to_string())
for p in('14','10'):
    for nm,ks,mk in(('fall',['fall_med','fall_avg'],-10),('years',['yrs_med','yrs_avg'],-3)):
        o=[]
        for s in range(11,17): q=D[(D.plan==p)&(D.seed==s)&(D.tag.str.match(r'^d-?\d?\.')|(D.tag=='MAIN'))].assign(d=lambda z:z.d.fillna(0)).sort_values('d'); o.append(np.interp(-mk,-q[ks].max(axis=1).values,q.d.values))
        d,er=np.mean(o),np.std(o,ddof=1)/n; w=x.me_size.mean(); lk=[T.loc[(p,t),ks].max() for t in('MAIN','link .2','link .3','link .4')]; print(f'{p} {nm}: extra {d:+.3f} ({er:.3f}) points -> together {pl+d:.2f}, reward {(pl+d)/ps:.2f}; crash net {.3+d:+.2f} on account; month end reward {.31+d/(w*4.9):.2f}; pair {.53+d/.25:.2f}; link {np.interp(mk,lk,[.1,.2,.3,.4]):.2f}; order cost allowed on $10,000 ${-100*d:.0f}, smallest account for $83.3 {8330/-d if d<0 else np.nan:.0f}')
