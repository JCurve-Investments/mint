"""Fresh shares for cycle 3 (names fixed before any price was read)."""
import json, time, urllib.request, urllib.parse, os
D = "/tmp/e8/raw/refine_decide/z"; os.makedirs(D, exist_ok=True)
S = """7203.T 6758.T 9984.T 8306.T 6501.T 7974.T 9432.T 4502.T 6902.T 8058.T 5401.T 9501.T 6752.T 7751.T 4063.T 8035.T 9101.T 3382.T
BARC.L LLOY.L TSCO.L RR.L VOD.L BA.L GLEN.L AAL.L BATS.L PRU.L STAN.L MKS.L ITV.L EZJ.L KGF.L SBRY.L
SIE.DE BMW.DE BAS.DE ALV.DE DTE.DE VOW3.DE BAYN.DE DBK.DE CBK.DE LHA.DE TKA.DE IFX.DE RWE.DE
MC.PA AIR.PA BNP.PA GLE.PA RNO.PA ORA.PA CA.PA STMPA.PA VIE.PA
ENEL.MI ISP.MI UCG.MI TIT.MI STLAM.MI ITX.MC TEF.MC BBVA.MC IBE.MC REP.MC
NESN.SW ROG.SW ABBN.SW VOLV-B.ST SAND.ST HM-B.ST NOVO-B.CO CARL-B.CO DANSKE.CO EQNR.OL MOWI.OL NHY.OL NOKIA.HE UPM.HE
SHOP.TO BB.TO TECK-B.TO ABX.TO K.TO AC.TO BHP.AX CBA.AX FMG.AX QAN.AX WOW.AX CSL.AX
RELIANCE.NS TCS.NS INFY.NS SBIN.NS TATAMOTORS.NS ITC.NS TATASTEEL.NS SUNPHARMA.NS
0700.HK 0005.HK 0941.HK 2318.HK 1398.HK 0883.HK 0027.HK 0857.HK
PETR4.SA VALE3.SA ITUB4.SA BBAS3.SA MGLU3.SA GGBR4.SA 005930.KS 000660.KS 005380.KS 035420.KS 2330.TW 2317.TW 2603.TW
GME AMC BBBY PLUG FCEL GPRO JBLU SIRI NOV RRC AR CNX X CRK UUUU DNN CCJ HL CDE EXK AG PAAS SSRM NG SBSW GFI AU HMY KGC BTG IAG EGO
SM MUR CVE PTEN HP RIG VAL WLL OAS DHT FRO NAT GOGL SBLK ZIM MATX SAVE HA BLDP ENPH SEDG FSLR RUN SPWR TELL MNKD NVAX OCGN SRPT IONS ACAD EXEL GERN""".split()
if __name__ == "__main__":
    n = 0
    for s in S:
        f = f"{D}/{s}.json"
        if os.path.exists(f): continue
        try: open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=631152000&period2=1751241600&interval=1d", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()); n += 1
        except urllib.error.HTTPError as e:
            print(s, e.code, end="; ")
            if e.code == 429: print("STOP"); break
        except Exception as e: print(s, type(e).__name__, end="; ")
        time.sleep(.1)
    print("saved", n, "of", len(S))
