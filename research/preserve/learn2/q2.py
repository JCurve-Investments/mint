"""2: from a lesson to money. Sweep of true sizes, waterfall at 5 points, real-sized lessons. Points a year of version 6's Bitcoin book; the account feels half."""
from two import *
import ev; from ev import doubt
import importlib.util as iu
lab.ready(); doubt(); src=open(H2+'/soft2.py').read(); k_='if kc[k]<.9:'; assert src.count(k_)==1; os.makedirs('/tmp/pr_learn2/nl',exist_ok=True); open('/tmp/pr_learn2/nl/soft_nolimit.py','w').write(src.replace(k_,'if kc[k]<-9.:')); sys.path.append('/tmp/pr_learn2/nl'); import soft_nolimit as NL
PD=P1|dict(dl=1); R=[]; S0=29000; ns=int(sys.argv[1])
for b in 'ABC':
    for pts in (0,1,2,3,5,7.5,10,15,20,30):
        for s in range(S0,S0+ns):
            r1,r6,h,ci,sc,ch,X=world(b,'none',s,pts=float(pts)); g,w,f,u=r6[:4]; ge=g-w*f; g0=g; hv=h<=.75; free=lambda m:eq(aw.follow(m,g,w,f,0*u),ge); pay=lambda m:eq(lay(r6,m),ge); full=np.where(X,.5,1.); q=soft2.run(r1,**PD); F=q[2][:,ci]; bay=lab.bayes(b,r6)[1]
            d=dict(b=b,pts=pts,perfect_free=free(full),perfect=pay(full),inside=pay(np.where(X&hv,.5,1.)),best=pay(bay),D=pay(q[1]),today=pay(jl0.run(r1)[1]),waits=pay(np.where(X&(F>=.249),.5,1.)),partial=pay(np.where(X,1-.5*np.maximum(F,0),1.)),nolimit=pay(NL.run(r1,**PD)[1]))
            if pts==5: k=[r6[0],r6[1],f,u]; ge1=r1[0]-r1[1]*f; d['perfect_bestmint']=eq(aw.follow(full,*r1[:4]),ge1)
            R.append(d)
D=pd.DataFrame(R); T=D.groupby(['b','pts']).mean(); print(T.round(2).to_string()); print('typical error',D.groupby(['b','pts']).sem().max().round(2).to_dict()); T.round(3).to_csv(H2+'/out/sweep.csv')
for b in 'ABC':
    for c in ('perfect','best','D','today'):
        y=T.loc[b][c]; x=y.index.values; i=np.argmax(y.values>=1.); print(b,c,'size needed for +1.0 of the book = +.5 of the account:',round(float(np.interp(1.,y.values[i-1:i+1],x[i-1:i+1])),1))
