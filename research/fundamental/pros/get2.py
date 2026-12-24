import subprocess,json,time,os,pandas as pd,numpy as np
R="/tmp/e8/raw/fund1_pros"; os.makedirs(R+"/y",exist_ok=True); os.makedirs(R+"/fred",exist_ok=True)
C="US GB DE FR JP AU CA CH SE DK NO FI ES IT NL BE NZ AT IE PT KR ZA".split()
import subprocess
for c in C:
    for k in ("IRLTLT01","IR3TIB01"):
        p=f"{R}/fred/{k}{c}.csv"
        if not os.path.exists(p): subprocess.run(["curl","-s","-f","--retry","2","-o",p,f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={k}{c}M156N&cosd=1950-01-01&coed=2025-06-01"]); time.sleep(.3)
        try: d=pd.read_csv(p); print(k,c,d.iloc[0,0],d.iloc[-1,0],len(d))
        except Exception as e: print(k,c,"none")
T="AQMIX AHLPX ABYIX ASFYX PQTIX RYMFX WTMF LOTIX CSAIX GMSSX EVOIX DBMF KMLM CTA QSPIX QMNIX QLEIX BTAL ADAIX QAI VLUE QUAL USMV MTUM SPY QQQ IWM EFA EEM EWJ VGK FXI EWZ VNQ RWX TLT IEF LQD HYG TIP EMB BWX SLV PPLT PALL DBB DBA USO UNG DBC CORN WEAT CPER UUP FXE FXY FXB FXA FXC FXF EWA EWC EWD EWG EWH EWI EWK EWL EWM EWN EWO EWP EWQ EWS EWU EWW".split()
for t in T:
    p=f"{R}/y/{t}.parquet"
    if os.path.exists(p): continue
    u=f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=631152000&period2=1751241600&interval=1d&events=div%2Csplit"
    for k in range(4):
        r=subprocess.run(["curl","-s","-A","Mozilla/5.0",u],capture_output=True,text=True).stdout
        try:
            j=json.loads(r)["chart"]; 
            if j["result"] is None: print(t,"none"); break
            j=j["result"][0]; ix=pd.to_datetime(j["timestamp"],unit="s").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).normalize(); s=pd.Series(np.array(j["indicators"]["adjclose"][0]["adjclose"],float),ix).dropna(); s=s[(s>0)&(s.index<"2025-07-01")]; s=s[~s.index.duplicated()]; s.to_frame("adj").to_parquet(p); print(t,j["meta"].get("longName"),str(s.index[0])[:10],len(s)); break
        except Exception as e: time.sleep(15)
    time.sleep(.4)
