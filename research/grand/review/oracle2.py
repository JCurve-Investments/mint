import sys,json;src=open('/home/user/w/r/research/grand/review/front.py').read();a,b=src.split("# Sharpe needed")[0],src.split("# oracle: own reader")[1].split("t=time.time()")[0]
exec(a+b);O={}
for win in(40,120):
    for q in(.5,.55,.6,.65,.7,.725,.75,.8):
        v=[rd(q,np.random.default_rng([win,int(1000*q),s]),win) for s in range(400)];O[f'{win//4}d {q}']={n:[round(float(np.median([x[i]['cagr'] for x in v])),1),round(float(np.median([x[i]['sharpe'] for x in v])),2),round(float(np.mean([x[i]['cagr']>c for x in v])),2),round(float(np.mean([x[i]['sharpe']>s for x in v])),2),[round(float(np.quantile([x[i]['cagr'] for x in v],z)),1) for z in(.05,.95)]] for i,(n,c,s) in enumerate((('2020on',25.,1.47),('all',29.16,1.69)))}
json.dump(O,open('oracle2.json','w'),indent=1);[print(k,v) for k,v in O.items()]
