# post-hoc lead: gold, move over 2 swings, follow 13:00 to 13:30 NY. Description only, seen after both openings.
import fixed; from lib import *
x=fixed.load('xauusd'); R={}
for k in range(48):
    t=(810+30*k)%1440; T=trades(x,'xauusd','2025-03-21',(0,NY,t//60,t%60,2)); 
    if len(T)<2400: continue
    y=np.sign(T.sig)*T.ret; w=(T.sig/T.ss).abs()>=2; R[f'{t//60:02d}:{t%60:02d}']={p:(y[w][a:z].mean(),y[w][a:z].std()/len(y[w][a:z])**.5) for p,(a,z) in dict(dev=('2009','2016'),open=('2017','2025')).items()}
D=pd.DataFrame({k:{'dev':v['dev'][0],'dev_e':v['dev'][1],'open':v['open'][0],'open_e':v['open'][1]} for k,v in R.items()}).T; D['worse']=D[['dev','open']].min(axis=1); print(len(D)); print(D.sort_values('worse').tail(6).round(1)); print('ranks dev, open',(D.dev>D.dev['13:30']).sum()+1,(D.open>D.open['13:30']).sum()+1,'mean',D.dev.mean().round(2),D.open.mean().round(2))
T=trades(x,'xauusd','2025-03-21'); w=(T.sig/T.ss).abs()>=2; n=((np.sign(T.sig)*T.ret-2)*w)/1e2; print('on 1x gold: net % a year',round(n.sum()/15.9,2),'swing',round(n.std()*252**.5,2),'worst day',round(n.min(),2),'worst fall',round((n.cumsum().cummax()-n.cumsum()).max(),2),'days a year',round(w.sum()/15.9),'Mar 2020',round(n['2020-03'].sum(),2),'2018',round(n['2018'].sum(),2),'2022',round(n['2022'].sum(),2))
h='/home/user/mint/research/bottle2/base_'; E=pd.DataFrame({a:pd.read_csv(h+a+'.csv',index_col=0,parse_dates=True).e1 for a in('btc','gold')}).loc['2015-10-01':].fillna(0); q=lambda x:x.groupby(x.index.to_period('M')).sum(); J=pd.DataFrame(dict(b=q(E.btc),g=q(E.gold),x=q(n))).dropna(); L=J[J.b+J.g<0]; print('links',J.corr().x.round(2).to_dict(),'losing months',len(L),round(L.x.mean(),3),round(L.x.std()/len(L)**.5,3),'all',round(J.x.mean(),3))
