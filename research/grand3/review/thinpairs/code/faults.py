"""Shows the faults of the original record_thin.py on its own invented archive"""
import sys,os,json,re,io,zipfile,urllib.error
P="/home/user/w/r/research/grand3/thinpairs/live/";src=open(P+"test_thin.py").read().split('D=tempfile.mkdtemp()')[0].replace("os.path.abspath(__file__)",f"'{P}x'")
exec(src);D=tempfile.mkdtemp();run=lambda a,b,g:R.main(["--replay",a,b,"--log",g]);rows=lambda g:[json.loads(l) for l in open(g) if l.startswith("{") and l.endswith("}\n")]
f=D+"/a.jsonl";run("2024-05-10","2024-05-11",f);L=open(f).read().splitlines();first=[i for i,x in enumerate(L) if '"type":"day"' in x][0];n0=sum('"type":"fill"' in x for x in L)
g=D+"/t.jsonl";open(g,"w").write("\n".join(L[:first])+"\n");l=R.Log(g);print("after a break before the day line: void",len(l.void));l.fd.close();run("2024-05-10","2024-05-11",g);l=R.Log(g);c=[r for r in l.rows if r["type"]=="fill" and r["n"] not in l.void];print("fills that count: clean log",n0,"after broken run and repeat",len(c),"void",len(l.void));l.fd.close()
# missing file (404) of one busy pair on the day: silently booked?
o=R.raw;R.raw=lambda u,tries=4: None if ("AAAUSDC-1m-2024-05-10" in u or "AAAUSDC-aggTrades-2024-05-10" in u) else o(u);g=D+"/m.jsonl";c=run("2024-05-10","2024-05-11",g);print("late file of a pair: code",c,[ (x["fills"],x["lost"],x["ok"]) for x in rows(g) if x["type"]=="day"]);R.raw=o
# broken zip
R.raw=lambda u,tries=4: b"PK-half" if "AAAUSDC-1m-2024-05-10" in u else o(u);g=D+"/z.jsonl"
try: print("broken zip: code",run("2024-05-10","2024-05-11",g))
except Exception as e: print("broken zip: program dies with",type(e).__name__)
R.raw=o
# permanently refused day never becomes a gap
FAILS.update({"AAAUSDC-1m-2024-05-10","BBBUSDT-1m-2024-05-10","AAAUSDT-1m-2024-05-10"});g=D+"/p.jsonl";T0=R.time.time;LAST[0]=N+30
R.time.time=lambda:N*86400.+3600;R.main(["--log",g]);R.time.time=lambda:(N+15)*86400.;print("15 days later, 3 files still unreadable: code",R.main(["--log",g]),"lines",[x["type"] for x in rows(g)]);R.time.time=T0;FAILS.clear()
# verdict counts an unfinished month as full
l=R.Log(D+"/v.jsonl");B=[("start",dict(day="2025-12-31",code="x",replay=False))]
import calendar
for j in range(6):
    q=calendar.monthrange(2026,j+1)[1]
    for i in range(q-(2 if j==5 else 0)): d=f"2026-{j+1:02d}-{i+1:02d}";B+=[("fill",dict(day=d,main=True,in_top=True,delay=2,under=1000.,net=20/50*100/q+.4+j*.1)),("day",dict(day=d,code="x",replay=False))]
l.block(B);print("two days before the end of month 6:",R.verdict(l)["verdict"])
