from sim import *
import csv,time
I0,P0,B0=PAY['I'],PAY['P'],PAY['B']
rows=[]
def out(tag,w,pl,c,e,q,rw):
    line=dict(line=tag,world=w,plan=round(100*(pl-1),1),med=round(100*q[0],2),avg=round(100*np.expm1(q[1]),2),fall=round(100*q[2],2),losing=round(100*q[3],2),fall95=round(100*q[4],1),
     reward=round(rw,3),m_med=round(c[2],3),cfall_med=round(100*c[3],2),close_med=round(100*c[4],2),m_avg=round(c[7],3),dfall_med=round(c[0],2),e1=round(e[0],2),dlose_med=round(c[1],2),e2=round(e[1],2),dfall_avg=round(c[5],2),e3=round(e[5],2),dlose_avg=round(c[6],2),e4=round(e[6],2))
    rows.append(line)
    print(f"{tag:24s} w{w} p{line['plan']:>4} | med {line['med']:.2f} fall {line['fall']:.2f} lose {line['losing']:.2f} R {rw:.3f}| m {line['m_med']:.3f}: {c[0]:+6.1f}({e[0]:.1f}) {c[1]:+5.1f}({e[1]:.2f}) | m {line['m_avg']:.3f}: {c[5]:+6.1f}({e[5]:.1f}) {c[6]:+5.1f}({e[6]:.2f})",flush=True)
base=(.5,.15,.25,.4,I0,P0,B0,0.)
def des(**k):
    d=dict(zip(('m','wi','wp','cap','a','b','d','cost'),base));d.update(k);return tuple(d.values())
D={'MAIN':des(),'without disaster bonds':des(wi=0.),'without pair':des(wp=0.),'without month end':des(cap=0.),'disaster bonds 2.0':des(a=.02),'month end .18':des(d=.18*.049),
 'payers pay nothing':des(a=0.,b=0.,d=0.),'$1 an order, $10k':des(cost=.008),'$1 an order, $50k':des(cost=.0016),'MINT .35':des(m=.35),'MINT .60':des(m=.6)}
FS=[1.25,1.5,1.75,2.,2.5,3.]
for f in FS: D['all pay x%.2f'%f]=des(a=I0*f,b=P0*f,d=B0*f)
V0={'link .3':dict(link=.3),'bad day on top':dict(badtop=1),'single 34% storm':dict(storm='lump'),'gold 2.4 above bills':dict(gold=.064),'10: cut on Bitcoin only':dict(cut='btc'),
 'plan 15.4 (14 at 2% bills)':dict(plan=1.154),'same cut each day':dict(lower='const'),'exchange takes 50%':dict(loss=1.),'one switch both halves':dict(common=1),'spells of 4 years':dict(spell=4.)}
V={k:V0[k] for k in ('one switch both halves','spells of 4 years')}
t0=time.time();S=int(sys.argv[1])
if S==0:
  for w in (1,2):
    for pl in (1.14,1.10):
      W=World(world=w,plan=pl);o=W.run(list(D.values()))
      for n,d in zip(D,o):
          c,e,q=compare(W.grid,d);r=reward(d);out(n,w,pl,c,e,q,r[2])
          if n=='MAIN': print('   payers avg %.3f swing %.3f of account; bond sleeve %.3f'%(100*r[0],100*r[1],d[0][4]),round(time.time()-t0))
else:
  for n,k in V.items():
    for w in (1,2):
      if w==1 and ('switch' in n or 'spells' in n): continue
      for pl in (1.14,1.10):
        if 'Bitcoin only' in n and pl==1.14 or '15.4' in n and pl==1.10: continue
        W=World(world=w,**{**dict(plan=pl),**k});o=W.run([des()]);c,e,q=compare(W.grid,o[0]);out(n,w,W.c['plan'],c,e,q,reward(o[0])[2])
with open('results_last_%d.csv'%S,'w') as f: x=csv.DictWriter(f,rows[0].keys());x.writeheader();x.writerows(rows)
