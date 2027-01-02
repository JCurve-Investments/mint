from sim import *
import csv,time,os
rows=[]
def out(tag,W,o):
    c,e,q=compare(W.grid,o);r=reward(o)
    rows.append([tag,W.c['world'],round(100*(W.c['plan']-1)),100*q[0],100*q[2],100*q[3],100*q[4],r[2],r[5],c[2],c[0],e[0],c[1],e[1],c[7],c[5],e[5],c[6],e[6]])
    print(f"{tag:24s} w{W.c['world']} p{100*W.c['plan']-100:.0f} | med {100*q[0]:.2f} fall {100*q[2]:.2f} lose {100*q[3]:.2f} f95 {100*q[4]:.1f} R {r[2]:.3f}/{r[5]:.3f} | m {c[2]:.3f}: {c[0]:+.1f}({e[0]:.1f}) {c[1]:+.2f}({e[1]:.2f}) | m {c[7]:.3f}: {c[5]:+.1f}({e[5]:.1f}) {c[6]:+.2f}({e[6]:.2f})",flush=True)
    return c,r
DD={'MAIN':{},'without pair':dict(wp=0.),'without month end':dict(cap=0.),'without crash orders':dict(wc=0.),'crash orders pay 0':dict(c=0.),'crash orders 1.0 for 10%':dict(c=.006),
 'month end .18':dict(b_=.18*.049),'payers pay nothing':dict(p=0.,b_=0.,c=0.),'$1 orders, $10k':dict(cost=.0078),'$1 orders, $50k':dict(cost=.00156)}
FS=[.5,.6,.7,.8,.9,1.,1.1,1.2,1.3,1.4,1.5,1.75,2.];CS=[0.,.0015,.003,.0045,.006,.009,.012];BS=[.1,.18,.25,.31,.4,.5]
def be(x,y,mk):
    if y[0]<=mk:return f'below {x[0]}'
    for i in range(1,len(x)):
        if y[i]<=mk:return f'{x[i-1]+(y[i-1]-mk)/(y[i-1]-y[i])*(x[i]-x[i-1]):.3f}'
    return f'above {x[-1]}'
part=sys.argv[1]
if part=='main':
  for w in (1,2):
    for pl in (1.14,1.10):
      W=World(world=w,plan=pl);ds=[W.design(**k) for k in DD.values()]+[W.design(p=PP*f,b_=PB*f,c=PC*f) for f in FS]+[W.design(c=c) for c in CS]+[W.design(b_=r*.049) for r in BS]
      o=W.run(ds);res=[out(n,W,x) for n,x in zip(DD,o)]
      r=reward(o[0]);print('   payers avg %.3f swing %.3f; after exchange failures %.3f %.3f; bond sleeve %.3f'%(r[0],r[1],r[3],r[4],o[0][0][4]))
      q=[(compare(W.grid,x)[0],reward(x)) for x in o[len(DD):]];i=0
      for nm,xs in (('common factor',FS),('crash pay a year',CS),('month-end reward',BS)):
          z=q[i:i+len(xs)];i+=len(xs)
          for j,cn in ((0,'median'),(5,'average')):print('   BE',nm,cn,'fall',be(xs,[a[j] for a,_ in z],-10),'years',be(xs,[a[j+1] for a,_ in z],-3),'either',be(xs,[-max(a[j]/-10,a[j+1]/-3) for a,_ in z],-1))
          print('   BE',nm,'reward .35 planned',be(xs,[-b[2] for _,b in z],-.35),'after failures',be(xs,[-b[5] for _,b in z],-.35),flush=True)
elif part=='alt':
  V={'link .3':dict(link=.3),'half of Bitcoin half lost':dict(loss=.5),'all crash days scaled':dict(crash='all'),'pool 2020 on':dict(start=int((idx<'2020-01-01').sum()))}
  for n,k in V.items():
    for w in (1,2):
      for pl in (1.14,1.10):
        W=World(world=w,plan=pl,**k);out(n,W,W.run([W.design()])[0])
elif part=='tail':
  for w in (1,2):
    for pl in (1.14,1.10):
      W=World(world=w,plan=pl);o=W.run([W.design()]);c=compare(W.grid,o[0])[0];ms=c[2]
      print('world',w,'plan',pl,'comparator',round(ms,3))
      for n,k in {'everything':{},'no exchange failures':dict(noexch=1),'no crash without rebound':dict(nocrash=1),'neither':dict(noexch=1,nocrash=1),'one shared failure forced':dict(force=1),'one crash w/o rebound forced':dict(force=2)}.items():
        V=World(world=w,plan=pl,**k);d0=W.design() if k.get('force') else V.design()
        z=V.run([d0,(ms,0.,0.,0.,0.,0.,0.,0.,0.),V.design(wc=0.)],grid=False)
        q=np.array([[np.quantile(x[1],.95),np.median(x[1]),x[2].mean()] for zz in z for x in zz]).reshape(3,-1,3)
        f=[(np.quantile(cat(x,1),.95)*100,np.median(cat(x,1))*100,cat(x,2).mean()*100) for x in z];df=(q[0,:,0]-q[1,:,0])*100
        print(f"  {n:30s} 1-in-20 fall mix {f[0][0]:.1f} MINT {f[1][0]:.1f} diff error {df.std(ddof=1)/10**.5:.2f} mix without crash orders {f[2][0]:.1f}| typical {f[0][1]:.1f} {f[1][1]:.1f} {f[2][1]:.1f}| losing {f[0][2]:.1f} {f[1][2]:.1f} {f[2][2]:.1f}",flush=True)
if rows:
  with open(f'cells_{part}.csv','w') as f:
    x=csv.writer(f);x.writerow('line,world,plan,median_return,fall,losing,fall_1in20,reward_planned,reward_after_failures,size_median,fall_chg_median,err,losing_chg_median,err,size_avg,fall_chg_avg,err,losing_chg_avg,err'.split(','));x.writerows([[round(v,3) if isinstance(v,float) else v for v in r] for r in rows])
