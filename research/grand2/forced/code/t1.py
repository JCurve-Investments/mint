from an import *
import sys
r=get('2020-02','2022-12')
print(len(r),r.y.value_counts().to_dict())
R=[]
for (v,s,ex),g in r.groupby(['v','s','ex']):
    for hd in('none','btc','own'):
        n=net(g,None if hd=='none' else hd);k=ev(g,n);y=[ev(g[g.y==q],n[g.y==q])[2] if (g.y==q).any() else np.nan for q in(2020,2021,2022)]
        w=.005*pd.Series(n.values).groupby(g.day.values).sum();qd=pd.Series(n.values).groupby(g.day.values).mean().sort_values()
        R.append((v,int(s),ex,hd,k[0],k[1],k[2],k[3],k[2]/k[3],*y,100*n.mean(),100*g.raw.min(),100*qd[:-5].mean(),100*w.sum()/2.92,100*w.min(),100*g.mark.mean(),100*g.late.mean()))
R=pd.DataFrame(R,columns='v side ex hedge n days dayavg se t y20 y21 y22 fillavg worst no5 pts_yr worstday mark late'.split())
R.to_csv(OUT+'design_grid.csv',index=False,float_format='%.3f')
pd.set_option('display.width',220);pd.set_option('display.max_rows',500)
for s in(1,-1): print(R[(R.side==s)&(R.hedge=='btc')].round(2).drop(columns=['hedge','side']).to_string(index=False))
