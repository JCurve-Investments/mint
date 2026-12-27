import sys; sys.path.insert(0,'/home/user/w/r/research/grand/learn'); from worlds import *; from math import sqrt
O={'monthly_link_of_daily':{str(l):round(l*float((PHI**np.arange(D)).sum()/D**.5),3) for l in (.0063,.02,.03,.05)}}
for i,k in enumerate(['constant','fades','reverses','switches','costs']):
    g=np.random.default_rng([888,i]); o=[run(g,k,.0063,190,25,96,4) for _ in range(20)]; O[k]={a:[round(float(np.mean([q[a][0] for q in o])),2),round(float(np.std([q[a][0] for q in o])/20**.5),2)] for a in o[0]}; print(k,O[k],flush=True)
R={}
for p in (0,1): R.update(json.load(open(f'/home/user/w/run/learn/worlds_need_4_{p}.json')))
O['enough_market_years']={}
for l in ('0.02','0.03','0.05','0.1'):
    q=[(int(j.split('|')[2])*int(j.split('|')[4])//12,j.split('|')[2]+'x'+str(int(j.split('|')[4])//12),x) for j,x in R.items() if j.split('|')[1]==l]
    O['enough_market_years'][l]={k:sorted((a,b) for a,b,x in q if x[k]['sharpe']>=.5*x['truth']['sharpe']) for k in LEARN}
    print(l,{k:(v[0] if v else None) for k,v in O['enough_market_years'][l].items()},'missed:',{k:[b for a,b,x in sorted(q,key=lambda u:u[0]) if x[k]['sharpe']<.5*x['truth']['sharpe']] for k in ('frozen','rolling','detector')})
print(O['monthly_link_of_daily']); json.dump(O,open('/home/user/w/run/learn/weak.json','w'),indent=1)
