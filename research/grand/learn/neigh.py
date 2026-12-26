import sys; sys.path.insert(0,'/home/user/w/r/research/grand/learn'); from targets import *
z=load(); f=load('fut'); O={}
J=dict(A_ridge=(z,dict(ver='A')),B_swapped=(z,dict(swap=True)),A_swapped=(z,dict(ver='A',swap=True)),B_penalty_x0p1=(z,dict(pen=.005)),B_penalty_x10=(z,dict(pen=.5)),B_no_abstain=(z,dict(ab=0.)),B_abstain1=(z,dict(ab=1.)),B_costs_x2=(z,dict(cm=2.)),B_costs_0=(z,dict(cm=0.)),A_costs_0=(z,dict(ver='A',cm=0.)),B_futures=(f,{}),B_trees=(z,dict(learner='tree')),A_trees=(z,dict(ver='A',learner='tree')))
for n,(q,k) in J.items(): O[n]=summary(*books(q,**k)); show(n,O[n])
o,_=books(z); d=z['date'][-len(o['average']):]
for n,k in (('B_before_2015',d.year<2015),('B_from_2015',d.year>=2015)): O[n]=dict(books={a:stats(v[k]) for a,v in o.items()},L1=L1({a:v[k] for a,v in o.items()})); print(n,{a[:5]:v['sharpe'] for a,v in O[n]['books'].items()},O[n]['L1']['best_t'],O[n]['L1']['p_family'])
for n in ('A_ridge','A_trees'): print(n,'avg-long',O[n]['vs_long'],'avg-trend',O[n]['vs_trend'])
json.dump(O,open(R+'neigh.json','w'),indent=1)
