import sys; sys.path.insert(0,'/home/user/exam5'); import exam5 as E,numpy as np
A=[];F=[];n=0;C=[]
for w in E.WORLDS:
    for h in range(30): o,_=E.history(w,h); A+=[b-a for a,b,_ in o.plan]; F+=[(b-a) for a,b,z in o.glegs if z]; n+=sum(1 for i in range(1,len(o.glegs)) if o.glegs[i][2]*o.glegs[i-1][2]<0 and o.glegs[i][0]==o.glegs[i-1][1])
q=[1,10,25,50,75,90,99]; print('Bitcoin planned phases, days',len(A),np.percentile(A,q).round()); print('gold planned legs, sessions',len(F),np.percentile(F,q).round(),'legs a history',round(len(F)/28/30,1))
