from d import *
import exam
for nm,s in(('6',{}),('6 F1',F1),('6 C2',C2),('6 shield',F1|C2)):
    M,x=exam.make('wide_range',2033); r,q=ex(M,x,{},'6',s|dict(refill=1)); L=pd.DataFrame(LAST['L'][S0:],columns=eng.COL); i=slice(342,349); print(nm); print(L.iloc[i][['E','T','K','D','cx','ck','q','G','closed','low']].round(3).to_string()); print('btc',np.round(M.p[24*S0::24][i],0),'day highs/open',np.round([M.H[24*(S0+j):24*(S0+j)+24].max()/M.p[24*(S0+j)] for j in range(342,349)],2),'kd',M.kd[S0:][i].round(3))
# margin room: smallest (D+.. )/short over days, 6 against shield
R=[]
for w in exam.WORLDS:
    for h in range(15):
        M,x=exam.make(w,h+3000); c={}
        for nm,s in(('6',{}),('6 F1',F1),('6 shield',F1|C2)):
            ex(M,x,c,'6',s); L=pd.DataFrame(LAST['L'][S0:],columns=eng.COL); sh=-L.q.clip(upper=0); up=((L.D+.9*L.cx)/sh.where(sh>.02*L.E)); R.append((nm,100*(sh/L.E).mean(),up.min(),(up<.3).mean()*100))
print(pd.DataFrame(R,columns='name short_share_of_account least_room days_room_under_30%'.split()).groupby('name').agg(['mean','min']).round(3).to_string())
