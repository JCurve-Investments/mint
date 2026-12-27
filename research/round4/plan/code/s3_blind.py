from sim import *
X=load(); w=pool_w(X); print('shape growth by blend',{k:round(100*np.expm1(365*(w*np.log1p(X[k])).sum()),2) for k in 'mlf'})
c=pd.read_csv(REP+'refine/final/out/candidates.csv').set_index('candidate'); c.index=['MINT original','MINT refined','CORE original','CORE refined','GROWTH original','GROWTH refined','Full trend + crash','CORE refined, no insurance','60% refined MINT+200']
R=many(X); J={}; P=['plan_return','plan_low','plan_high','plan_fall_5y','plan_fall_5y_low','plan_fall_5y_high','plan_fall_10y','plan_fall_10y_low','plan_fall_10y_high','fall_10y_one_in_five']
for k,o in R.items(): s=summary(o); J[k]={a:round(float(b),2) for a,b in s.items()}; v=[s[a] for a in('ret','lo','hi','f5','f5lo','f5hi','f10','f10lo','f10hi','one5')]; print(f'{k:27s}',' '.join(f'{a:6.2f}({a-b:+.2f})' for a,b in zip(v,c.loc[k,P].astype(float))))
json.dump(J,open(OUT+'blind_candidates.json','w'),indent=1)
# review B's table: share of original MINT, rest T-bills
Z=many(X,{str(s):('m',s/100,0,0,0,0) for s in(100,80,60,40,20,10)},seed=2)
for k,o in Z.items(): s=summary(o); print('MINT',k,{a:round(float(b),2) for a,b in s.items()}); J['size '+k]={a:round(float(b),2) for a,b in s.items()}
json.dump(J,open(OUT+'blind_candidates.json','w'),indent=1)
