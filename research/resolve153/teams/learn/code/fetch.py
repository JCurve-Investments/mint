"""Reserve markets for the learn team: large foreign shares, metals miners. Yahoo daily, requests end 30 June 2025. Only prices are kept."""
import json, sys, time, concurrent.futures as cf, requests, numpy as np, pandas as pd
O = "/tmp/e8/raw/r153_learn"; P1 = 1751241600   # 30 June 2025 00:00 UTC
U = {
"japan": "7203 6758 8306 9984 6861 9432 8035 4063 6501 7974 8316 4502 9433 6098 7267 8058 8031 6902 6954 4503 6367 7741 4568 8001 5108 6981 7751 6503 8766 9022 9020 4901 6301 7011 1925 2914 3382 4452 5401 8802 9101 7201 6752 8053 4519 6702 7269 9501 5020 2502".split(),
"uk": "HSBA AZN SHEL BP GSK ULVR RIO DGE BATS LLOY BARC VOD TSCO PRU REL NG AAL IMB BT-A SSE AV LGEN STAN CPG ABF SBRY WPP MKS KGF SMIN BA RR NXT PSON SVT UU LAND BLND ANTO HLMA".split(),
"germany": "SIE SAP ALV BAS BAYN BMW DTE DBK MBG MUV2 VOW3 RWE EOAN ADS LIN HEN3 IFX FRE FME BEI CBK CON HEI MRK TKA LHA".split(),
"france": "MC OR TTE SAN AI BNP SU AIR DG CS BN KER RI ENGI ORA VIV ACA GLE CAP SGO ML RNO CA EN PUB LR".split(),
"australia": "BHP CBA CSL NAB WBC ANZ WES WOW TLS RIO WDS STO QBE SUN ORG AMC BXB MQG ORI COH ASX SHL TAH JHX".split(),
"canada": "RY TD BNS BMO CM ENB TRP CNR CP SU CNQ IMO MFC SLF BCE T TRI L MG POW FTS NTR CCO TECK-B".split(),
"hongkong": "0005 0001 0002 0003 0006 0011 0016 0012 0017 0019 0023 0066 0083 0101 0293 0388 0700 0762 0857 0883 0939 0941 1038 1398".split(),
"korea": "005930 000660 005380 005490 051910 000270 012330 066570 015760 017670 030200 033780 009150 010950 003550 011170".split(),
"taiwan": "2330 2317 2454 2303 2002 1301 1303 2412 2882 2881 1216 2308 2357 3045".split(),
"india": "RELIANCE TCS INFY HDFCBANK ICICIBANK HINDUNILVR ITC SBIN BHARTIARTL LT AXISBANK SUNPHARMA MARUTI TATASTEEL WIPRO ONGC NTPC CIPLA DRREDDY HEROMOTOCO".split(),
"nordic": "VOLV-B.ST ERIC-B.ST ATCO-A.ST SAND.ST SEB-A.ST SHB-A.ST SWED-A.ST HM-B.ST SKF-B.ST ELUX-B.ST NOVO-B.CO MAERSK-B.CO DANSKE.CO CARL-B.CO NOKIA.HE UPM.HE SAMPO.HE FORTUM.HE EQNR.OL DNB.OL TEL.OL NHY.OL YAR.OL ORK.OL".split(),
"swiss_benelux": "NESN.SW NOVN.SW ROG.SW UBSG.SW ABBN.SW ZURN.SW HOLN.SW SIKA.SW GIVN.SW SCMN.SW ASML.AS INGA.AS PHIA.AS HEIA.AS AD.AS UNA.AS KPN.AS AGN.AS KBC.BR UCB.BR ABI.BR SOLB.BR".split(),
"south_europe": "SAN.MC BBVA.MC IBE.MC TEF.MC REP.MC ITX.MC NTGY.MC ACS.MC ENEL.MI ENI.MI ISP.MI UCG.MI G.MI TIT.MI MB.MI LDO.MI".split(),
"latin_africa": "PETR4.SA VALE3.SA ITUB4.SA BBDC4.SA ABEV3.SA BBAS3.SA GGBR4.SA CMIG4.SA USIM5.SA WALMEX.MX CEMEXCPO.MX FEMSAUBD.MX GFNORTEO.MX NPN.JO SOL.JO SBK.JO FSR.JO MTN.JO AGL.JO BIL.JO".split(),
"singapore": "D05 O39 U11 Z74 C6L S63 F34 U96 C09 BN4 G13 Y92".split(),
"goldlike": "PL=F PA=F SI=F ABX.TO K.TO AEM.TO IMG.TO FNV.TO WPM.TO PAAS.TO ELD.TO IAG CDE HL NST.AX EVN.AX RRL.AX SBM.AX PRU.AX HOC.L FRES.L CEY.L GFI.JO ANG.JO HAR.JO SSW.JO DRD.JO IMP.JO GFI AU HMY PAAS EGO KGC BVN SSRM RGLD".split()}
SFX = dict(japan=".T", uk=".L", germany=".DE", france=".PA", australia=".AX", canada=".TO", hongkong=".HK", korea=".KS", taiwan=".TW", india=".NS", singapore=".SI")
def one(a):
    g, s = a
    for k in range(4):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}", params=dict(period1=315532800, period2=P1, interval="1d", events="div,split"), headers={"User-Agent": "Mozilla/5.0"}, timeout=40)
            if r.status_code == 404: return s, None
            j = r.json()["chart"]["result"][0]; q = j["indicators"]["quote"][0]; ad = j["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"]); t = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert(j["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
            d = pd.DataFrame(dict(date=t, o=q["open"], h=q["high"], l=q["low"], c=q["close"], v=q["volume"], adj=ad)).dropna(subset=["c", "adj"]); d = d[(d.date < "2025-07-01") & (d.c > 0) & (d.adj > 0)].drop_duplicates("date", keep="last"); return s, d.assign(m=s, g=g)
        except Exception as e: err = e; time.sleep(2 + 3 * k)
    return s, None
if __name__ == "__main__":
    J = [(g, s + SFX.get(g, "")) for g, L in U.items() for s in dict.fromkeys(L)]; D = []; bad = []
    with cf.ThreadPoolExecutor(6) as ex:
        for s, d in ex.map(one, J): (bad.append(s) if d is None or len(d) < 750 else D.append(d))
    A = pd.concat(D); A.to_parquet(f"{O}/reserve.parquet"); print(len(J), "asked", A.m.nunique(), "kept", len(A), A.date.min(), A.date.max(), "bad", bad); print(A.groupby("g").agg(n=("m", "nunique"), first=("date", "min")))
