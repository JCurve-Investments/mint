#!/usr/bin/env python3
"""Tests of record_fixed.py without the web: an invented archive of a few pairs. usage: python3 test_record.py. The team's 20 tests, adapted to the reviewed copy, and the faults found in review."""
import os,sys,json,tempfile,io,zipfile,random,importlib.util
H=os.path.dirname(os.path.abspath(__file__)); s=importlib.util.spec_from_file_location("rec",os.path.join(H,"record_fixed.py")); R=importlib.util.module_from_spec(s); s.loader.exec_module(R); N=R.dn("2024-05-10"); OK=[0,0]
def check(name,x): OK[0 if x else 1]+=1; print("ok  " if x else "FAIL",name)
SY=["AAAUSDT","AAAUSDC","BBBUSDT","BBBUSDC","NEWUSDT","NEWUSDC","FATUSDT","FATUSDC","USDCUSDT","BTCUSDT","BTCUSDC"]; FAILS=set();GONE=set();HALF=set();HALT=[]; LAST=[N+2]
def price(b,n,sec):      # busy pair: AAA flat at 100; BBB falls 8% in one second at 10:00:30 and stays there
    return 1. if b=="USDC" else 92. if b=="BBB" and n==N and sec>=36030 else 100.
def fake(u,tries=4):
    f=u.rsplit("/",1)[-1][:-4]
    if f in FAILS: R.LOST.append(f); raise IOError(f)
    if f in GONE: return None
    if f in HALF: return b"PK half a file"
    if "aggTrades" in f: sym,_,d=f.split("-",2); k="agg"
    else: sym,k,d=f.split("-",2)
    n=R.dn(d)
    if n>=LAST[0] or sym not in SY or (sym.startswith("NEW") and n<N-3): return None
    b=sym[:-4]; vol=1e6 if sym.endswith("USDT") else 9e5 if b=="FAT" else 1e4; t0=n*86400; L=[]
    if k=="1d": L=[[t0*1000,100,100,100,100,1,0,vol]]
    if k=="1m":
        for i in range(1440):
            p=price(b,n,60*i+59); hi=price(b,n,60*i); lo=min(p,hi)
            if sym in("AAAUSDC","NEWUSDC","FATUSDC") and n==N and i==720: lo=90.
            if sym=="BBBUSDC" and n==N and i==600: lo=92.
            if i==5: hi+=.01      # shows the price step
            L.append([(t0+60*i)*1000,f"{hi:.2f}",f"{hi:.2f}",f"{lo:.2f}",f"{p:.2f}",1,0,vol/1440])
    if k=="1s": L=[[(t0+i)*1000,1,1,price(b,n,i),price(b,n,i),1,0,0 if HALT and b=="AAA" and n==N and 43000<=i<43230 else 100.] for i in range(86400)]
    if k=="agg":
        L=[[i,100.,1,0,0,(t0+i*600+5)*1000,"False"] for i in range(144)]
        if n==N and b in("AAA","NEW","FAT"): L+=[[900,"94.90",2,0,0,(t0+43210)*1000,"True"],[901,"94.00",3,0,0,(t0+43210)*1000+100,"True"],[902,"93.00",3,0,0,(t0+43215)*1000,"True"]]
        if n==N and b=="BBB": L+=[[900,"93.00",5,0,0,(t0+36031)*1000+500,"True"],[901,"92.00",5,0,0,(t0+36040)*1000,"True"]]
    z=io.BytesIO(); a=zipfile.ZipFile(z,"w"); a.writestr(f+".csv","\n".join(",".join(map(str,r)) for r in L)); a.close(); return z.getvalue()
R.raw=fake; R.symbols=lambda:SY
D=tempfile.mkdtemp(); f=os.path.join(D,"a.jsonl"); run=lambda a,b,g=f:R.main(["--replay",a,b,"--log",g]); rows=lambda g=f:[json.loads(l) for l in open(g)]
run("2024-05-10","2024-05-11"); r=rows(); F=[x for x in r if x["type"]=="fill" and x["delay"]==2]; d=[x for x in r if x["type"]=="day"][0]
a=[x for x in F if x["pair"]=="AAAUSDC"]; check("sweep in a thin pair is one fill, no second within 5 minutes",len(a)==1); a=a[0]
check("bid is 5% under the value read elsewhere",abs(a["bid"]-95.)<1e-9); check("dollars under the bid: only prints at least one step lower in that second",abs(a["under"]-(94.9*2+94*3))<.01); check("sold at the busy pair, cost .40",abs(a["net"]-(100*(100/95-1)-.4))<1e-3)
b=[x for x in F if x["pair"]=="BBBUSDC"]; check("coin falls 8% in a second: the two-second-old bid is hit and loses",len(b)==1 and b[0]["bid"]==95. and b[0]["net"]<-3); check("pair listed three days ago is left out",not any(x["pair"]=="NEWUSDC" for x in r if x["type"]=="fill")); check("pair with 90% of the busy volume is left out",not any(x["pair"]=="FATUSDC" for x in r if x["type"]=="fill"))
check("day line counts",d["fills"]==len(F) and d["eligible"]==3)
n=len(rows()); run("2024-05-10","2024-05-11"); check("second run adds nothing",len(rows())==n); cc=run("2024-05-10","2024-05-13"); d=[x["day"] for x in rows() if x["type"]=="day"]; check("next day added, the unpublished day waits and asks for another run",cc==2 and d==["2024-05-10","2024-05-11"])
g=os.path.join(D,"b.jsonl"); FAILS.update({"AAAUSDC-1m-2024-05-10","BBBUSDT-1m-2024-05-10","AAAUSDT-1m-2024-05-10"}); c=run("2024-05-10","2024-05-11",g); check("too many unreadable files: day refused, nothing booked",c==2 and not any(x["type"]=="day" for x in rows(g))); FAILS.clear(); run("2024-05-10","2024-05-11",g); check("and repeated later with the same result",[x["net"] for x in rows(g) if x["type"]=="fill"]==[x["net"] for x in r if x["type"]=="fill"])
t=open(f).read(); g=os.path.join(D,"c.jsonl"); open(g,"w").write(t.replace('"net":4.8632','"net":9.8632',1)); check("altered line is refused",run("2024-05-12","2024-05-13",g)==3 and t!=open(g).read())
L=t.splitlines(); open(g,"w").write("\n".join(L[:3]+L[4:])+"\n"); check("removed line is refused",run("2024-05-12","2024-05-13",g)==3)
first=[i for i,x in enumerate(L) if '"type":"day"' in x][0]; open(g,"w").write("\n".join(L[:first-1])+"\n"+L[first-1][:80]); c=run("2024-05-10","2024-05-11",g); lg=R.Log(g); check("run broken off in the middle: half line passed over, old lines void, day written again",c==0 and not lg.bad and lg.torn==1 and [r_["day"] for r_ in lg.rows if r_["type"]=="day"]==["2024-05-10"]); del lg
g=os.path.join(D,"e.jsonl"); run("2024-05-10","2024-05-11",g); check("replay log refuses a live run",R.main(["--log",g])==4)
T0=R.time.time; g=os.path.join(D,"live.jsonl"); LAST[0]=N+9; clock=lambda n,h:setattr(R.time,"time",lambda:n*86400.+h*3600)
clock(N+1,3); R.main(["--log",g]); clock(N+1,20); R.main(["--log",g]); a1=[x["type"] for x in rows(g)]; clock(N+2,4); R.main(["--log",g]); a2=len(rows(g)); clock(N+2,8); R.main(["--log",g]); R.time.time=T0
check("live: starts today, no past day, waits until 06:00 UTC of the next day",a1==["start"] and a2==1 and [x["day"] for x in rows(g) if x["type"]=="day"]==[R.ds(N+1)])
# verdict on invented months
def book(mean,k,seed):
    random.seed(seed); g=os.path.join(D,f"v{seed}{mean}{k}.jsonl"); l=R.Log(g); B=[("start",dict(day="2025-12-31",code="x",replay=False))]
    for j in range(k):
        m=f"2026-{j+1:02d}"; e=random.gauss(mean,1.2); q=R.calendar.monthrange(2026,j+1)[1]
        for i in range(q): B.append(("fill",dict(day=f"{m}-{i+1:02d}",main=True,in_top=True,in_top_usdc=True,delay=2,under=1000.,net=e*10/50*100/q+.4))); B.append(("day",dict(day=f"{m}-{i+1:02d}",code="x",replay=False,lines=1)))
    l.block(B); v=R.verdict(l)["verdict"]; l.fd.close(); return v
v=[book(.35,12,s) for s in range(300)]; fa=sum(x.startswith("PASS") for x in v)/300; check(f"no better than T-bills: false pass in {fa:.0%} of 300 trials (at most 7%)",fa<=.07); v=[book(2.,12,s) for s in range(300,400)]; p=sum(x.startswith("PASS") for x in v)/100; check(f"2% a month: passes in {p:.0%}",p>.8); check("fresh log is running",book(1.,2,999)=="running")
# ---- faults found in review
cnt=lambda g:(lambda l:(len([r for r in l.rows if r["type"]=="fill" and r["n"] not in l.void]),l.fd.close())[0])(R.Log(g))
g=os.path.join(D,"q.jsonl"); open(g,"w").write("\n".join(L[:first])+"\n"); run("2024-05-10","2024-05-11",g); check("fills of a broken run are not counted a second time after the repeat",cnt(g)==cnt(f)==6)
g=os.path.join(D,"h.jsonl"); HALF.add("AAAUSDC-1m-2024-05-10"); c=run("2024-05-10","2024-05-11",g); d=[x for x in rows(g) if x["type"]=="day"]; HALF.clear(); check("half a file: program goes on, file named, coin counted as unreadable",c==0 and d[0]["lost"]==1)
def live(g,steps):
    R.time.time=lambda:N*86400.+3600; R.main(["--log",g]); o=[]
    for n,h in steps: R.time.time=lambda:n*86400.+h*3600; o.append(R.main(["--log",g]))
    R.time.time=T0; return o
g=os.path.join(D,"i.jsonl"); GONE.update({x+"-1m-2024-05-10" for x in("AAAUSDC","AAAUSDT","BBBUSDC","BTCUSDC")}); c=live(g,[(N+1,8)]); a1=[x["type"] for x in rows(g)]; live(g,[(N+2,8)]); d=[x for x in rows(g) if x["type"]=="day"]; GONE.clear(); check("newest day with many files not there: waits; a day later booked, names written",a1==["start"] and d and d[0]["absent"]>=3)
g=os.path.join(D,"j.jsonl"); FAILS.update({x+"-1m-2024-05-10" for x in("AAAUSDC","AAAUSDT","BBBUSDC","BBBUSDT")}); LAST[0]=N+30; c=live(g,[(N+1,8),(N+8,8)]); FAILS.clear(); check("a day that can never be read becomes a gap after 5 days and the record goes on",c[0]==2 and [x["type"] for x in rows(g)][1]=="gap" and sum(x["type"]=="day" for x in rows(g))>=5)
g=os.path.join(D,"k.jsonl"); HALT.append(1); run("2024-05-10","2024-05-11",g); HALT.clear(); check("busy pair halted for over a minute: no order there",not any(x["type"]=="fill" and x["pair"]=="AAAUSDC" for x in rows(g)))
l=R.Log(os.path.join(D,"m.jsonl")); B=[("start",dict(day="2025-12-31",code="x",replay=False))]
for j in range(6):
    q=R.calendar.monthrange(2026,j+1)[1]
    for i in range(q-(2 if j==5 else 0)): d_=f"2026-{j+1:02d}-{i+1:02d}"; B+=[("fill",dict(day=d_,main=True,in_top=True,in_top_usdc=True,delay=2,under=1000.,net=20/50*100/q+.4+j*.1)),("day",dict(day=d_,code="x",replay=False,lines=1,quote_moves=0))]
l.block(B); a1=R.verdict(l)["verdict"]; l.block([("day",dict(day=f"2026-06-{i}",code="x",replay=False,lines=0)) for i in(29,30)]); check("no look before the last day of the month is in",a1=="running" and R.verdict(l)["verdict"]=="PASS at 6 months"); l.fd.close()
print("passed",OK[0],"failed",OK[1]); sys.exit(OK[1]>0)
