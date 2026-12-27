"""New shares never used by an earlier study (names fixed before any price was read), Yahoo daily, to 30 June 2025. Slow; stops at the first refusal."""
import json,time,urllib.request,urllib.parse,os
D="/tmp/e8/raw/r4_partials/y"; os.makedirs(D,exist_ok=True)
S="""ADM AEP AFL AKAM ALB ALK AMGN2 APA APD ATI AVY AZO BALL BAX BBY BDX BEN BIIB BXP CAG CAH CCL CF CHRW CINF CLF CLX CMI CNP COST CPB CSX CTAS DHI DHR DRI DTE DVN EA ECL ED EFX EL EMN EMR ES ETR EXPE FAST FDX FITB FL GIS GLW GPS GT GWW HAS HBAN HES HOG HRL HSY HUM IFF IP IPG JNPR K KEY KIM KLAC KMB KR L LEG LEN LNC LUV MAS MAT MCO MGM MOS MRO MTB NI NKTR NTAP NTRS NUE NWL OKE OMC PAYX PCAR PCG PH PHM PNW PPG PVH R REGN RF RL ROK ROST SEE SHW SLM SNA SRE STT SWK SWKS SYY TAP TER THC TJX TSN TXT URBN VFC VLO VMC WDC WHR WMB WY X2 XEL YUM ZION
8031.T 6301.T 7201.T 9020.T 4901.T 5108.T HSBA.L ULVR.L SSE.L NXT.L MRW.L ADS.DE HEI.DE FRE.DE CS.PA DG.PA SU.PA G.MI PST.MI ACS.MC SCMN.SW ERIC-B.ST ATCO-A.ST DSV.CO TEL.OL NESTE.HE SU.TO CNR.TO RIO.AX WES.AX TLS.AX HDFCBANK.NS MARUTI.NS 0016.HK 0001.HK ABEV3.SA CSNA3.SA 066570.KS 2454.TW""".split()
if __name__=="__main__":
    n=0
    for s in S:
        f=f"{D}/{s}.json"
        if os.path.exists(f): continue
        try: open(f,"wb").write(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=946684800&period2=1751241600&interval=1d",headers={"User-Agent":"Mozilla/5.0"}),timeout=30).read()); n+=1
        except urllib.error.HTTPError as e:
            print(s,e.code,end="; ")
            if e.code==429: print("STOP"); break
        except Exception as e: print(s,type(e).__name__,end="; ")
        time.sleep(.6)
    print("saved",n,"of",len(S))
