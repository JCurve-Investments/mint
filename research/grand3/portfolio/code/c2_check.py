"""Check part of the five registered designs (once)."""
from designs import *; import json
w=shrunk(risk=.082); O=build(w); ALL={**RIV,'CORE':CORE,'GROWTH':GROWTH,**O}; a='2022'; r=RIV['MINT + 200-day']; r0=RIV['MINT']; Q=dict(weights=w)
for k,v in ALL.items():
    Q[k]=dict(since2020=stats(v['2020':]),since2022=stats(v[a:]))
    if k!='MINT + 200-day': Q[k]|=dict(test=versus(v[a:],r[a:]),full=versus(v['2020':],r['2020':]),vs_mint=versus(v[a:],r0[a:],falls=False),vs_mint_full=versus(v['2020':],r0['2020':],falls=False),vs_growth=versus(v[a:],GROWTH[a:],falls=False) if k!='GROWTH' else None)
n=[k for k in ALL if k[0]=='D']; h=holm([Q[k]['test']['p'] for k in n]); Q['holm']=dict(zip(n,h.round(3)))
t=BL.reindex(D); Q['planted +5']=versus((r+5/36500)[a:],r[a:],falls=False)
g=np.random.default_rng(3); z=[]
for i in range(100):
    e=(r-t)[a:]; b=np.repeat(g.uniform(.5,1,len(e)//30+1),30)[:len(e)]; z.append(versus(t[a:]+b*e,r[a:],B=400,falls=False)['p'])
Q['empty: share p<.05']=float(np.mean(np.array(z)<.05))
json.dump(Q,open('../out/designs.json','w'),indent=1,default=float)
for k,v in Q.items(): print(k,json.dumps(v,default=float))
pd.DataFrame(ALL)['2020':].to_csv('/home/user/w/run/r3/portfolio/books.csv')
