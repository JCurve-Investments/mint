"""How often did the attacked patterns occur on real prices before July 2025? python3 -B real_count.py -> real_count.json"""
import sys; sys.path.insert(0,'/home/user/mint/research/playground')
from train import *
import json
calendar(RD); p=REAL.p[::24]; n=len(p)-1; T0=pd.DatetimeIndex(RD); out={}
for tag,a in(('2015-10',pd.Timestamp('2015-10-01')),('2020',pd.Timestamp('2020-01-01'))):
    i0=RD.get_loc(a); yrs=(n-i0)/365; K=[]
    for h in range(4):
        q=REAL.p[6*h::24][:n]; d=np.r_[0,np.diff(np.log(q))]; v=eng.evol(q); s=np.zeros(n); s[30:]=q[30:]/q[:-30]-1; z=s/(v*30**.5); on=s>0; vf=ewm(q,5.)
        e=np.diff(np.r_[0,on.astype(int),0]); ep=[(x,y) for x,y in zip(np.flatnonzero(e==1),np.flatnonzero(e==-1)) if x>=i0]; top=np.array([z[x:y].max() for x,y in ep]); L=np.array([y-x for x,y in ep]); g=np.array([np.log(q[min(y,n-1)]/q[x]) for x,y in ep])
        # weighted by days: share of on-days under one swing; long climbs under one swing
        r=np.r_[d[1:],0]; O=on.copy(); O[:i0]=False
        creep=[(x,y) for x,y in ep if y-x>=60 and np.mean(z[x:y]<1)>.8]
        tt=(top>=1)&(top<1.3); big=[i for i in range(i0,n-64) if q[i]/q[i-4]-1>=.20 and (i==i0 or not q[i-1]/q[i-5]-1>=.20)]
        gl=[i for i in big if 0<np.log(q[i+60]/q[i])<2*v[i]*30**.5 and np.mean(z[i+30:i+60]<1)>.8]
        st=[i for i in range(i0,n-30) if vf[i]>1.4*v[i] and not vf[i-1]>1.4*v[i-1]]; endq=[i for i in st if np.any(vf[i:i+6]<=1.15*v[i:i+6])]; up=[i for i in endq if np.log(q[i+20]/q[i+5])>.5*v[i]*15**.5]
        m=np.array([(d[j:j+30].sum(),d[j:j+30].std()) for j in range(i0,n-30,30)]); near=np.abs(s)<.02; near[:i0]=False
        K.append(dict(trades_a_year=len(ep)/yrs,on_days_under_one_swing=100*np.mean(z[O]<1),profit_under_one=100*r[O&(z<1)].sum()/yrs,profit_over_one=100*r[O&(z>=1)].sum()/yrs,creeps_60d_a_year=len(creep)/yrs,trades_top_1_to_1p3=100*tt.mean(),their_mean_move=100*g[tt].mean() if tt.any() else 0,jumps_20pct_4d_a_year=len(big)/yrs,then_glide=len(gl)/yrs,storms_a_year=len(st)/yrs,ended_in_5_days=len(endq)/yrs,then_rise=len(up)/yrs,swing_up_months=100*365**.5*m[m[:,0]>0,1].mean(),swing_down_months=100*365**.5*m[m[:,0]<=0,1].mean(),decisions_within_2pct=100*near[i0:].mean()))
    k=pd.DataFrame(K).mean().round(2).to_dict(); dd=p[1:]/p[:-1]-1; k['days_down_25']=int((dd[i0:]<-.25).sum()); wm=REAL.p; roll24=wm[20:]/wm[:-20]-1; j=np.flatnonzero(roll24[24*i0:]<-.25); k['falls_25pct_in_20h']=int(1+(np.diff(j)>120).sum()) if len(j) else 0; w,_=btc2(REAL); w=w.reshape(-1,4).mean(1); k['mint_size_on_those_days']=[(str(RD[i0+t//24])[:10],round(float(w[max(i0+t//24-1,0)]),2)) for t in j[np.r_[True,np.diff(j)>120]]] if len(j) else []
    kd=REAL.kd; worst=np.argsort(kd[i0:])[:8]+i0; k['worst_crash_order_days']={str(RD[t])[:10]:[round(100*kd[t],2),round(100*kd[t+1:t+6].sum(),2)] for t in worst}; k['mean_5_day_profit_any_day']=round(100*kd[i0:].mean()*5,3)
    g=REAL.g; g=g[g.index>=a]; gt=[(str(g.index[i])[:10],round(100*(g.iloc[i:i+28].min()/g.iloc[i]-1),1)) for i in range(0,len(g)-28,28)]; k['gold_falls_8pct_in_40_days']=int(sum(x[1]<=-8 for x in gt)); out[tag]=k
print(json.dumps(out,indent=0)); json.dump(out,open('real_count.json','w'),indent=1)
