import sys,json; sys.path.insert(0,"/home/user/w/r/research/grand/review2"); from engine import *; import runpy
tb=tbill(); W0,W2,g=btc_hold(),btc_hold(ma=200),gold_hold(); I,D=income(income_data(),norm=True,detail=True); I=I.reindex(DAYS).fillna(tb); q=lambda s:s["2020":]
src=open("/home/user/w/run/review2/compare.py").read(); s=src[src.index("def ma_books"):src.index("for im in")]; exec(s)
A=mint(W0,g); base=mix(A,tb); B=mint(ma_books(False,False),g); C=mix(B,I); G=gold_hold(gross=True); B3=mint(ma_books(False,True),G); C3=mix(B3,I); b3=mix(mint(W0,G),tb)
o={}
for n,x,b in (("band only",C,base),("band only + 6h average + fee-free gold",C3,b3)):
    o[n]=line(q(x))|dict(gain=gain(q(x),q(b),tb,"2020"),gain22=gain(q(x),q(b),tb,"2022")); print(n,{k:(round(v,2) if isinstance(v,float) else v) for k,v in o[n].items()})
# literal wording: the pair resized with both legs charged .15%
rc=pd.Series(.5*.75*np.abs(np.diff(W0.mean(0),prepend=0.)).reshape(-1,4).sum(1)*.0015,DAYS); o["MINT, pair resizing charged"]=line(q(A-rc)); print(o["MINT, pair resizing charged"])
u=.3+.4*D.gross["2020":]; o["share of account on exchange"]=dict(avg=float(u.mean()),max=float(u.max())); print(o["share of account on exchange"]); o["bills"]=line(q(tb)); print(o["bills"]["ret"],o["bills"]["ret22"])
p="/home/user/w/r/research/grand/review2/results.json"; r=json.load(open(p)); r["extra"]=o; json.dump(r,open(p,"w"),indent=1,default=float)
