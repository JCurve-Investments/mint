"""Worst market taken apart, cost of C2 per event, runs beside each other. python3 -B extra.py -> extra.csv"""
from attack import *
O=[]; J={'6':{},'shield':SH,'6 no crash orders':dict(crash=0.),'6 half crash orders':dict(crash=.05),'size 70':dict(k=.7),'size 70, half crash orders':dict(k=.7,crash=.05),'shield, half crash orders':SH|dict(crash=.05),'6 no gold':dict(nog=True),'2':('2',{}),'3':('3',{}),'3 shield':('3',SH)}
for w in('cap_and_gap','gold_and_bitcoin_tops','waits_for_bids'):
    R,F,_,_=study(lambda h:make(w,h),J,100)
    for j,k in enumerate(J): f=fall(R[:,j]); O.append(dict(world=w,name=k,ret=cagr(R[:,j]).mean(),fall=np.median(f),fall90=np.quantile(f,.9),worst=f.max(),tbill=cagr(F).mean()))
D=pd.DataFrame(O); D.to_csv('extra.csv',index=False,float_format='%.3g'); print(D.round(1).to_string())
n=0; sv=[]; 
for w in('prize_after_loss','waits_for_bids','cap_and_gap','plain_premium','borrowed_coin','news_shelves'):
    ev=[]; act=[]
    for h in range(100):
        k=make(w,h)[0].kd[S0:]; cr=crashrest(k,5.); ev.append((k<-.01).sum()/3); act.append(100*(k*(cr-.1)).sum()/3)
    print(w,'losing days over 1% a year',np.mean(ev).round(2),'C2 dollars, points a year',np.mean(act).round(2),'per event',(np.sum(act)/max(np.sum(ev),1e-9)).round(2))
