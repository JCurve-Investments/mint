from c23 import *
rel=-(RR-FF).sub(base,axis=0);rel=rel[[s for s,_ in EV]];ag=age[rel.columns];R={}
w=rel.where(rel.notna());
for a,b in((1,2),(3,10),(11,20),(21,30),(31,45),(46,60),(61,90),(91,180),(181,365)):
    m=(ag>=a)&(ag<=b);x=rel.where(m);n=x.notna().sum(1);d=x.sum(1);d=d[n>0];nn=n[n>0];mu=d.sum()/nn.sum();q=pd.DataFrame(dict(u=d-mu*nn,m=d.index.to_period('Q'))).groupby('m').u.sum();G=len(q);se=(G/(G-1)*(q**2).sum())**.5/nn.sum()
    R[f'{a}-{b}']=[3000*mu,3000*se,int(nn.sum())];print(f'age {a}-{b}: short earns {3000*mu:.1f}% ({3000*se:.1f}) per 30 days against old coins, coin-days {nn.sum()}')
json.dump(clean(R),open(OUT+'t5_age.json','w'),indent=1)
