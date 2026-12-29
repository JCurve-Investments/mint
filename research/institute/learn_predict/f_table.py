"""combined warning signs: false alarms, months to detection, what an alarm means"""
from watchlib import *; import watchlib as wl; M=world(); r0,l,e,c=base(M); x0=(r0-M.ir)[ON['2015-10-01']]; Z0=(x0-x0.mean())/x0.std(); wx=pickle.load(open('/tmp/lpwork/worlds_x.pkl','rb')); ZW=np.concatenate([(v-v.mean())/v.std() for v in wx.values()]); g=np.random.default_rng(47505); N=3000; O=[]
SG={'fall 15%':lambda F,U,t:F>.15,'fall 20%':lambda F,U,t:F>.20,'fall 25%':lambda F,U,t:F>.25,'fall 30%':lambda F,U,t:F>.30,'24 months under water':lambda F,U,t:U>730,'36 months under water':lambda F,U,t:U>1095,'12 months down 10%':lambda F,U,t:t<np.log(.9),'LOOK: fall 20% or 24 months':lambda F,U,t:(F>.20)|(U>730),'STOP: fall 25% or 36 months':lambda F,U,t:(F>.25)|(U>1095),'strict stop: fall 30%, or 25% and 24 months':lambda F,U,t:(F>.30)|((F>.25)&(U>730))}
for sn,Z in(('E1 days',Z0),('made-up markets',ZW)):
    R={}
    for kd,a in(('good 1.7',1.7),('plan .85',.85),('halves',.85),('dies',.85),('fades',.85)):
        S,t=path('stays' if a==1.7 or 'plan' in kd else kd,N,g,a); r=SD*(draw(Z,N,days,g)+S/Y**.5)+IR; F,U,W=falls(r); t12=np.full(W.shape,1.); t12[:,365:]=W[:,365:]-W[:,:-365]
        for q,f in SG.items(): h=f(F,U,t12); R[kd,q]=(np.where(h.any(1),h.argmax(1)/30.4,9999),t*B/30.4)
    for q in SG:
        o=dict(source=sn,sign=q)
        for kd in('good 1.7','plan .85'): f=R[kd,q][0]; o[f'false 3y {kd}']=100*(f<36).mean(); o[f'false 10y {kd}']=100*(f<9999).mean()
        for kd in('halves','dies','fades'): f,t=R[kd,q]; k=f>t; d=np.where(f[k]>=9999,999,f[k]-t[k]); o[f'months {kd}']=np.median(d); o[f'caught 3y {kd}']=100*(d<=36).mean()
        O.append(o)
O=pd.DataFrame(O); pd.set_option('display.width',260,'display.max_columns',30); print(O.round(0).to_string()); O.round(1).to_csv('out/warning_table.csv',index=False)
