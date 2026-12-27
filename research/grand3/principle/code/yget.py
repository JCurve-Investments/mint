# slow Yahoo fetch, data end 30 June 2025. usage: yget.py SYM ...
import sys,os,json,time,subprocess,urllib.parse
D="/home/user/w/data/r3/principle/y"; os.makedirs(D,exist_ok=True); P2=1751328000
wait=3
for s in sys.argv[1:]:
    f=f"{D}/{s.replace('^','_').replace('=','_')}.csv"
    if os.path.exists(f): continue
    u=f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=0&period2={P2}&interval=1d&events=div%2Csplit%2CcapitalGain"
    for k in range(6):
        r=subprocess.run(["curl","-s","-m","60","-A","Mozilla/5.0","-w","\n%{http_code}",u],capture_output=True,text=True).stdout
        b,c=r.rsplit("\n",1)
        if c=="429": time.sleep(60*(k+1)); continue
        break
    try:
        j=json.loads(b)["chart"]["result"][0]; q=j["indicators"]["quote"][0]; a=j["indicators"].get("adjclose",[{}])[0].get("adjclose") or q["close"]
        off=j["meta"]["gmtoffset"]; ev=j.get("events",{}); dv={}
        for kk in ("dividends","capitalGains"):
            for z in ev.get(kk,{}).values():
                d=time.strftime("%Y-%m-%d",time.gmtime(z["date"]+off)); dv[d]=dv.get(d,0)+z["amount"]
        with open(f,"w") as h:
            h.write("date,open,high,low,close,adj,volume,div\n")
            for i,t in enumerate(j["timestamp"]):
                d=time.strftime("%Y-%m-%d",time.gmtime(t+off))
                if d>"2025-06-30" or q["close"][i] is None: continue
                h.write(",".join(str(x) for x in (d,q["open"][i],q["high"][i],q["low"][i],q["close"][i],a[i],q["volume"][i],dv.get(d,0)))+"\n")
        print(s,len(j["timestamp"]),flush=True)
    except Exception as e: print(s,"FAIL",c,str(e)[:80],b[:100],flush=True)
    time.sleep(wait)
