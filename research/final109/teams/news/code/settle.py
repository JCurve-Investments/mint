import sys,pickle,json,numpy as np;sys.path[:0]=["/home/user/mint/research/final109","/home/user/mint/research/resolve153"];import status as S,res
D="/tmp/e8/raw/f109_news/";d=pickle.load(open(D+"out_AB.pkl","rb"));h=pickle.load(open(D+"hr_AB.pkl","rb"));r4=pickle.load(open("r4.pkl","rb"))[0] if __import__("os").path.exists("r4.pkl") else {};n1=pickle.load(open("n1_event.pkl","rb"))[0]
B=lambda c:(d[c]["book"]["eq_pp"],d[c]["book"]["se"],d[c]["book"]["x2cost_pp"]);J=lambda j:(j["eq_pp"],j["se"],j["x2cost_pp"])
ai=J(n1["AI alone"])
btc={"READER-R2":ai,"NEWS-AI":ai,"NEWS-RULES":(-.86,1.36,-2.2),"HEADLINE-BALANCE":(-3.03,2.08,None),"S6-H7":(-.79,1.01,None),"STALE-NEWS":(-1.16,1.6,None),"WORD-MODEL":(-3.40,2.33,None),"C5-NEWS":(-1.43,1.62,None),"FOLLOW-R4":(-.51,1.05,-2.36),"GATES":(-1.56,1.31,-3.36)}
print({k:tuple(None if x is None else round(x,2) for x in v) for k,v in btc.items()});P={}
for c,b in btc.items():
    k=B("READER-R2" if c=="NEWS-AI" else c);e,se=S.pool([b[:2],k[:2]]);m,s,ch=S.shrink(e,se);st=S.settle(e,se,5,5);y=S.years_to_settle(e,se,5);bk=d["READER-R2" if c=="NEWS-AI" else c]["book"];P[c]=dict(e=e,se=se,ch=ch,up=e+1.645*se,st=st,y=y);print(f"{c:18s} bitcoin {b[0]:+.2f} ({b[1]:.2f}) coins {k[0]:+.2f} ({k[1]:.2f}) x2 {k[2]:+.2f} pooled {e:+.2f} ({se:.2f}) up {e+1.645*se:+.2f} chance {ch:.3f} settle5 {st} yrs {y} | coin SR {bk['net']:+.2f} ({bk['se_sr']:.2f}) SRchance {S.shrink(bk['net'],bk['se_sr'],S.PRIOR_SR)[2]:.3f} worth_hi {res.worth(bk['net']+1.645*bk['se_sr']):.2f}")
for c,e,se,y in(("HYBD-PREM own",-.77,.92,25),("HYBD all, 20% share",-.51,.40,80),("S5-KALSHI",-2.22,1.44,3.25),("ANT-TRADE",-.08,1.48,3.3),("ANT-WIDTH",-1.69,.50,6),("CAUSAL",-.13,1.08,9.8),("V2-D1",-1.19,.97,9.8)):
    print(c,e,se,"chance",round(S.shrink(e,se)[2],3),"up",round(e+1.645*se,2),"settle5",S.settle(e,se,y,5),"yrs",S.years_to_settle(e,se,y))
for c,a,se,y in(("HYBD-PREM",.0008,.146,80),("S5-KALSHI at .05% a side",(12.5-10)/95*17**.5,10.3/95*17**.5,8),("S5-KALSHI at .10",(12.5-20)/95*17**.5,10.3/95*17**.5,8),("ANT-TRADE others",-.97,.59,3.3),("Bitcoin events netted",-.61,.41,4.5)): print("SR",c,round(a,2),round(se,2),"chance",round(S.shrink(a,se,S.PRIOR_SR)[2],3),"worth hi",round(res.worth(a+1.645*se),2))
w=lambda s:round(res.worth(s),3)
print("V2-D1 bitcoin",w((.0311-.0269)*32**.5),"gold at .02%",w((.0311-.0106)*32**.5),"both",w(((.0311-.0269)**2+(.0311-.0106)**2)**.5*32**.5),"before any cost, one market",w(.0311*32**.5));print("CAUSAL gold",w((.0556-.0106)*8**.5),"before cost",w(.0556*8**.5))
v=14*1.88
print("size value: MAG coins",v*.1*(.033+1.645*.0256)**2/2,"MAG bitcoin",v*.05*(.10+1.645*.09)**2/2,"ANT-WIDTH",v*.05*.071/2/2, "need size error for .10 on 12% of days",(2*.10/v/.12)**.5)
# reader link pools
def pl(it): return res.pool([dict(sr=a,se=s,own=o) for a,s,o in it],0) 
f=365**.5
for c,own,sh,h_ in(("READER-R2",(-.0072,.0358),(.0227,.0067),1),("NEWS-RULES",(-.003,.011),(-.0093,.0178),1),("C5-NEWS",(.0021,.022),(.0163,.0130),1),("HEADLINE-BALANCE",(-.0196,.0284),(.0163,.0070),5),("S6-H7",(-.0013,.0184),(.0276,.0131),5),("STALE-NEWS",(-.0581,.0443),(.0504,.0397),5),("WORD-MODEL",(.0209,.0325),(-.0102,.0075),5)):
    bt=.15/(365/h_)**.5;L=d[c]["link"];it=[(own[0],own[1]),(sh[0],np.hypot(sh[1],bt)),(L["link"],np.hypot(L["se"],bt))];w_=[1/s**2 for _,s in it];m=sum(a*q for (a,_),q in zip(it,w_))/sum(w_);se=sum(w_)**-.5;print(c,"pooled link for Bitcoin",round(m,4),round(se,4),"upper",round(m+1.645*se,4))
pickle.dump(P,open("P.pkl","wb"))
