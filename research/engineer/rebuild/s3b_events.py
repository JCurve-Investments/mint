import pandas as pd, numpy as np
D='/home/user/mint/research/engineer/rebuild/out/'
e=pd.read_csv(D+'brake_episodes.csv',parse_dates=['start','end']);s=pd.read_csv(D+'brake_switches.csv',parse_dates=['day'])
e=e.sort_values('start').reset_index(drop=True)
# account events: episodes overlapping or starting within 5 days
ev=[];cur=None;endd=None
for i,r in e.iterrows():
    if cur is None or r.start>endd+pd.Timedelta('5D'): cur=i;endd=r.end
    endd=max(endd,r.end);ev.append(cur)
e['ev']=ev
g=e.groupby('ev').agg(start=('start','min'),end=('end','max'),n=('book','size'),why=('why',lambda x:'/'.join(sorted(set(x)))),pts=('points','sum'),p20=('p2020','sum'))
g['pts']=g.pts.round(2);print(g.to_string());h=g[g.start>='2020']
t=h.p20.sum();print('n',len(h),'sum',t,'per year',t/5.486,'top',h.p20.nlargest(4).round(2).to_dict(),'winners',(h.p20>0).sum())
o=h.p20.sort_values(ascending=False);print('without best 1,2,3:',[(t-o.iloc[:k].sum())/5.486 for k in (1,2,3)])
print('by year',e.assign(y=e.start.dt.year).groupby('y').points.sum().round(2).to_dict())
on=s[(s.switch=='on')];print(on[(on.after>.62*on.before)].to_string())
b=s[s.book=='gold'];print(b)
