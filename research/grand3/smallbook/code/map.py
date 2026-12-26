"""Grid over mixes, sizes, access and the two ways of counting. Best mix found on half of the histories, chance read on the other half. usage: map.py [K|W]"""
from book import *
d=draw();GO=dict(g30_5=(30,5),g30_3=(30,3),g30_1=(30,1),g25_5=(25,5),g20_5=(20,5),g20_2=(20,2),g15_2=(15,2),g15_1=(15,1));O={};ROW=[]
W_=[0,.05,.1,.15,.2,.3,.4,.5,.6,.7,.8,.9,1.];kk=sys.argv[1];out=kk=='W';B=len(d['mu']);tr=np.arange(B)<B//2
for A in (SZ if len(sys.argv)<3 else [float(x) for x in sys.argv[2:]]):
    X=[]
    for w in W_:
        for pot in(0,.05,.1):
            for ev in((0,.05,.1,.15,.2,.25) if A<250000 else (0,.02)):
                if ev*A>5000*1.3: continue
                for res in((0,.2,.4) if A>=50000 else (0,)):
                    for mix in((True,False) if w>0 else (False,)):
                        if w+pot+ev+res>1.0001: continue
                        r=run(d,A,w,pot,ev,res,mix,out);X.append(((w,pot,ev,res,mix),r[:,:4].astype('f4')))
    for sc,ok in(('a all venues',lambda m:True),('b no prediction markets',lambda m:m[2]==0),('c broker only',lambda m:m[2]==0 and m[1]==0 and not m[4])):
        Y=[x for x in X if ok(x[0])];M=[x[0] for x in Y];med=np.array([np.median(x[1],0) for x in Y]);o={}
        nm=lambda m:dict(trend=m[0],form='exchange up to 25%' if m[4] else 'funds',pot=m[1],event_cash=m[2],reserve=m[3],bills=round(1-sum(m[:4]),2))
        for f in(1,2,5):
            i=max((i for i in range(len(M)) if med[i,2]<f),key=lambda i:med[i,0]);r=Y[i][1];o[f'middle fall under {f}%']=dict(mix=nm(M[i]),ret=med[i,0],ret_90=[np.quantile(r[:,0],.05),np.quantile(r[:,0],.95)],fall=med[i,2],fall_at_cost=med[i,1],fall_95=np.quantile(r[:,2],.95),chance_fall_kept=(r[:,2]<f).mean(),chance_under_1=(r[:,2]<1).mean(),event_dollars=med[i,3],**{g:((r[:,0]>=a)&(r[:,2]<b)).mean() for g,(a,b) in GO.items()})
        for g,(a,b) in GO.items():
            h=np.array([((r[:,0]>=a)&(r[:,2]<b)) for _,r in Y]);i=int(h[:,tr].mean(1).argmax());o[g]=dict(chance=h[i][~tr].mean(),mix=nm(M[i]),chance_with_stakes_at_cost=((Y[i][1][:,0]>=a)&(Y[i][1][:,1]<b))[~tr].mean(),ret=med[i,0],fall=med[i,2])
        O[f'{int(A)} {sc}']=o;print(kk,int(A),sc,'|',' '.join(f"{g} {o[g]['chance']:.2f}" for g in GO),'|',' '.join(f"<{f}: {o[f'middle fall under {f}%']['ret']:.1f}/{o[f'middle fall under {f}%']['fall']:.1f}" for f in(1,2,5)),list(o['middle fall under 5%']['mix'].values()),flush=True)
if len(sys.argv)>2: O=json.load(open(OUT+f'map_{kk}.json'))|O
json.dump(json.loads(json.dumps(O,default=float),parse_float=lambda v:round(float(v),3)),open(OUT+f'map_{kk}.json','w'),indent=1)
