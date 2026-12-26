"""Yahoo daily closes, payouts and adjusted closes, cut at 30 June 2025."""
import subprocess,json,sys,time,urllib.request,urllib.parse,os,pandas as pd
O="/home/user/w/data/r2/reserves/"; P2=1751328000   # 1 July 2025 00:00 UTC
BAD=0
def y(s,p1=0):
    f=O+s.replace("^","_").replace("=","_")+".csv"
    if os.path.exists(f): return
    u=f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1={p1}&period2={P2}&interval=1d&events=div%2Csplit%2CcapitalGain"
    global BAD
    time.sleep(1.2); p=subprocess.run(["curl","-s","-m","40","-A","Mozilla/5.0","-w","\n%{http_code}",u],capture_output=True,text=True).stdout.rsplit("\n",1); er=p[-1]
    if er=="429":
        BAD+=1
        if BAD>=3: sys.exit("Yahoo is limiting: stop")
        time.sleep(30)
    j=json.loads(p[0]) if er=="200" else None
    r=j and j["chart"]["result"] and j["chart"]["result"][0]
    if not r or "timestamp" not in r: print(s,"none",er if j is None else ""); return
    ix=pd.to_datetime(r["timestamp"],unit="s",utc=True).tz_convert("America/New_York").tz_localize(None).normalize(); q=r["indicators"]["quote"][0]
    d=pd.DataFrame(dict(close=q["close"],volume=q["volume"],adj=r["indicators"].get("adjclose",[{"adjclose":q["close"]}])[0]["adjclose"]),index=ix); ev=r.get("events",{})
    d["div"]=0.
    for n in ("dividends","capitalGains"):
        for e in ev.get(n,{}).values():
            t=pd.to_datetime(e["date"],unit="s",utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
            if t in d.index: d.loc[t,"div"]+=e["amount"]
    d=d[(d.index<"2025-07-01")&d.close.notna()]; d=d[~d.index.duplicated()]; d.index.name="date"; d.to_csv(f); print(s,len(d),d.index[0].date(),d.index[-1].date(),"payouts",int((d["div"]>0).sum())); time.sleep(.5)
if __name__=="__main__":
    M="NEA NVG NZF NAD NUV MYI MQY MYD MUI MHD MVF VKQ VGM VMO IIM EIM PML PMF BLE BFK LEO DSM KTF IQI MUA".split()
    for s in ["SHRIX","SRRIX","EGRIX","CBYYX","ILS","SHRMX","XILSX","VIXY","VIXM","^VIX","^VIX3M","USO","USL","UNG","UNL","CMNIX","ADAIX","MUB","MBT=F","MET=F","BTC=F","ETH=F","IBIT","ETHA","BIL","HYG"]+M+[f"X{m}X" for m in M]: y(s)
