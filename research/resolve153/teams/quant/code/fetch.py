"""Free Yahoo daily prices and Fed (FRED) series never used before for these questions. Ends 30 June 2025. usage: fetch.py"""
import json, time, subprocess, os, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, numpy as np
O = "/tmp/e8/raw/r153_quant"; P2 = 1751241600 + 86400 - 1                                   # last second of 30 June 2025 UTC
IDX = "^GSPC ^DJI ^DJT ^DJU ^NYA ^IXIC ^NDX ^SOX ^XAU ^HUI ^RUT ^MID ^XAX ^BKX ^OSX ^NBI ^MERV ^IPSA ^SET.BK ^OMX ^OMXC25 ^OMXH25 ^ATX ^BFX ^KQ11 ^NSEI ^NSEBANK 000001.SS 399001.SZ ^TA125.TA XU100.IS XU030.IS ^ISEQ PSI20.LS GD.AT FTSEMIB.MI ^JN0U.JO ^AORD ^MDAXI ^SDAXI ^TECDAX ^FTMC ^SBF120 ^N300 ^CASE30 ^TASI.SR IMOEX.ME RTSI.ME ^BVSP ^VLIC PSEI.PS ^CSE ^OSEAX ^OMXC20 ^HSCE ^HSNF ^HSNP".split()
FUTS = "CC=F KC=F LBS=F ZR=F HRC=F ALI=F KE=F B0=F BZ=F NKD=F RTY=F ES=F NQ=F YM=F DX=F 6L=F 6R=F PRK=F DC=F".split()
SH = dict(
 GB="AZN.L HSBA.L SHEL.L BP.L GSK.L RIO.L BATS.L DGE.L ULVR.L BARC.L LLOY.L VOD.L TSCO.L AAL.L ANTO.L RR.L BA.L NG.L SBRY.L MKS.L KGF.L ITV.L JD.L FRES.L",
 DE="SAP.DE SIE.DE ALV.DE BAS.DE BAYN.DE BMW.DE CBK.DE DBK.DE DTE.DE EOAN.DE RWE.DE LHA.DE TKA.DE IFX.DE VOW3.DE MRK.DE HEN3.DE CON.DE SDF.DE LEO.DE",
 FR="MC.PA OR.PA SAN.PA BNP.PA GLE.PA ACA.PA AIR.PA RNO.PA ORA.PA CA.PA ML.PA KER.PA CAP.PA VIV.PA ALO.PA UBI.PA AF.PA SGO.PA",
 JP="7203.T 6758.T 9984.T 8306.T 7267.T 6501.T 6502.T 7751.T 8035.T 6857.T 9432.T 4502.T 5401.T 7974.T 6752.T 8604.T 9101.T 6146.T 6920.T 7201.T 5803.T 9501.T 2914.T 8058.T",
 HK="0005.HK 0700.HK 0001.HK 0016.HK 0941.HK 0883.HK 0388.HK 0027.HK 1398.HK 2318.HK 0992.HK 2899.HK 1211.HK 0762.HK 0857.HK 1171.HK 0175.HK",
 IN="RELIANCE.NS TCS.NS INFY.NS HDFCBANK.NS ICICIBANK.NS SBIN.NS TATASTEEL.NS TATAMOTORS.NS HINDALCO.NS ITC.NS BHARTIARTL.NS ADANIENT.NS SUNPHARMA.NS WIPRO.NS ONGC.NS JINDALSTEL.NS YESBANK.NS IDEA.NS SUZLON.NS",
 BR="PETR4.SA VALE3.SA ITUB4.SA BBDC4.SA ABEV3.SA GGBR4.SA CSNA3.SA USIM5.SA BBAS3.SA MGLU3.SA LREN3.SA CMIG4.SA ELET3.SA",
 AU="BHP.AX RIO.AX CBA.AX WBC.AX CSL.AX NCM.AX FMG.AX NST.AX EVN.AX WOW.AX TLS.AX QAN.AX MIN.AX PDN.AX LYC.AX",
 CA="RY.TO TD.TO SU.TO CNQ.TO ABX.TO K.TO CCO.TO TECK-B.TO BB.TO BBD-B.TO SHOP.TO CP.TO ENB.TO AEM.TO WPM.TO FM.TO",
 KR="005930.KS 000660.KS 005380.KS 035420.KS 051910.KS 005490.KS 006400.KS 009540.KS 042660.KS 068270.KS 011200.KS",
 TW="2330.TW 2317.TW 2454.TW 2303.TW 2603.TW 2002.TW 1301.TW 2882.TW 2409.TW",
 SE="ERIC-B.ST VOLV-B.ST ATCO-A.ST HM-B.ST SEB-A.ST BOL.ST SAAB-B.ST SSAB-A.ST NOVO-B.CO MAERSK-B.CO EQNR.OL NHY.OL NOKIA.HE FRO.OL VWS.CO",
 CH="NESN.SW ROG.SW NOVN.SW UBSG.SW ZURN.SW ABBN.SW LOGN.SW",
 TR="THYAO.IS GARAN.IS AKBNK.IS EREGL.IS ISCTR.IS TUPRS.IS KCHOL.IS ASELS.IS SISE.IS PETKM.IS",
 ZA="AGL.JO SOL.JO NPN.JO GFI.JO ANG.JO IMP.JO SBK.JO MTN.JO HAR.JO SSW.JO",
 MX="WALMEX.MX CEMEXCPO.MX GMEXICOB.MX AMXB.MX BIMBOA.MX ALFAA.MX PE&OLES.MX",
 ES="SAN.MC BBVA.MC TEF.MC ITX.MC IBE.MC REP.MC ENI.MI ENEL.MI ISP.MI UCG.MI STLAM.MI ASML.AS PHIA.AS INGA.AS ABN.AS",
 US="AAL UAL GME AMC TSLA PLUG FCEL SIRI RIG CLF X BB NOK SHLD GT GOLD AEM KGC HL CDE AU GFI HMY PAAS AG IAG SSRM BTG BVN MARA RIOT MSTR AVGO CRM ILMN VRTX ENPH FSLR SEDG LVS WYNN MGM TECK VALE PBR ITUB BIDU JD BABA NTES SMCI DDS BBWI M KBH TOL MTH BZH HOV AKAM JNPR CIEN LITE VIAV COHR XRX UIS TDC NCR")
FRED = "DEXJPUS DEXUSUK DEXCAUS DEXSZUS DEXUSAL DEXUSNZ DEXSDUS DEXNOUS DEXDNUS DEXINUS DEXTHUS DEXSFUS DEXTAUS DEXSIUS DEXHKUS DEXMAUS DEXKOUS DEXSLUS DCOILWTICO DCOILBRENTEU DHHNGSP DGASNYH DHOILNYH DJFUELUSGULF DPROPANEMBTX NASDAQCOM DEXGEUS DEXFRUS DEXITUS DEXNEUS DEXBEUS DEXSPUS DEXIRUS DEXFNUS DEXPOUS DEXGRUS DEXAUUS".split()
def one(a):
    k, m = a; f = f"{O}/y/{urllib.parse.quote(m, safe='')}.json"
    if os.path.exists(f) and os.path.getsize(f) > 400: return
    for h in ("query1", "query2", "query1"):
        subprocess.run(["curl", "-s", "-m", "60", "-A", "Mozilla/5.0", "-o", f, f"https://{h}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(m)}?period1=-1500000000&period2={P2}&interval=1d&events=div%2Csplit"])
        if os.path.exists(f) and os.path.getsize(f) > 400: return
        time.sleep(2)
def parse():
    L = []; bad = []
    for k, m in ALL:
        f = f"{O}/y/{urllib.parse.quote(m, safe='')}.json"
        try:
            j = json.load(open(f))["chart"]["result"][0]; q = j["indicators"]["quote"][0]; ad = j["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["close"]
            tz = j["meta"].get("exchangeTimezoneName", "UTC"); t = pd.to_datetime(np.array(j["timestamp"], "int64"), unit="s", utc=True).tz_convert(tz).tz_localize(None).normalize()
            d = pd.DataFrame(dict(date=t, o=q["open"], h=q["high"], l=q["low"], c=q["close"], v=q["volume"], adj=ad)).astype({x: float for x in "ohlcv"} | {"adj": float}); d = d[(d.c > 0) & (d.adj > 0) & (d.date < "2025-07-01")].drop_duplicates("date"); assert len(d) > 500; d["m"], d["kind"] = m, k; L.append(d)
        except Exception as e: bad.append((m, type(e).__name__))
    d = pd.concat(L); d.to_parquet(f"{O}/new.parquet"); g = d.groupby(["kind", "m"]).date.agg(["min", "max", "count"]); print(len(L), "ok; bad", bad); print(g[g.index.get_level_values(0).isin(["index", "future"])].to_string()); print(g.reset_index().groupby("kind").agg(n=("m", "size"), first=("min", "min"), med=("count", "median")))
ALL = [("index", m) for m in IDX] + [("future", m) for m in FUTS] + [(f"share_{c}", m) for c, s in SH.items() for m in s.split()]
if __name__ == "__main__":
    os.makedirs(f"{O}/y", exist_ok=True); os.makedirs(f"{O}/fred", exist_ok=True)
    with ThreadPoolExecutor(6) as ex: list(ex.map(one, ALL))
    for s in FRED:
        f = f"{O}/fred/{s}.csv"
        if not os.path.exists(f): subprocess.run(["curl", "-s", "-m", "60", "-o", f, f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&coed=2025-06-30"])
    parse()
    for s in FRED:
        try: a = pd.read_csv(f"{O}/fred/{s}.csv", index_col=0, parse_dates=True).iloc[:, 0]; a = pd.to_numeric(a, errors="coerce").dropna(); print(s, a.index[0].date(), a.index[-1].date(), len(a))
        except Exception as e: print(s, "bad", type(e).__name__)
