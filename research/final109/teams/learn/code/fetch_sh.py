"""New share groups for the learn team of FINAL-109: Yahoo daily, requests END 30 June 2025 in the request itself."""
import sys, time, concurrent.futures as cf, requests, pandas as pd, glob
O="/tmp/e8/raw/f109_learn"; P1=1751241600; R="/tmp/e8/raw/"
U={"china":[s+".SS" for s in "600000 600009 600010 600011 600015 600016 600018 600019 600028 600029 600030 600031 600036 600050 600085 600089 600104 600111 600115 600150 600170 600176 600188 600196 600208 600276 600309 600332 600340 600362 600383 600406 600415 600436 600438 600489 600516 600519 600547 600570 600585 600588 600606 600637 600660 600674 600690 600703 600741 600745 600795 600809 600837 600886 600887 600900".split()]+[s+".SZ" for s in "000001 000002 000063 000069 000100 000157 000338 000402 000423 000425 000538 000568 000596 000625 000651 000661 000703 000708 000725 000728 000768 000776 000783 000786 000858 000876 000895 000898 000938 000963".split()],
"malaysia":[s+".KL" for s in "1155 1295 1023 5347 6033 5183 1961 2445 4197 4863 6012 6888 6947 4707 3182 4715 5681 1066 5819 5225 1015 2488 1082 3816 4677 1562 5014 5398 6742 4588".split()],
"thailand":[s+".BK" for s in "PTT PTTEP ADVANC AOT CPALL SCC KBANK BBL KTB BDMS CPF CPN BH TTB TISCO KKP LH BANPU IRPC TOP DELTA TRUE MINT HMPRO EGCO RATCH BTS BCP TU CENTEL".split()],
"indonesia":[s+".JK" for s in "BBCA BBRI BMRI TLKM ASII UNVR GGRM HMSP INDF KLBF SMGR INTP UNTR PTBA ANTM INCO ADRO PGAS JSMR BBNI ISAT EXCL MEDC AALI LSIP CPIN BDMN TINS MYOR JPFA".split()],
"turkey":[s+".IS" for s in "SAHOL TCELL TTKOM YKBNK HALKB VAKBN FROTO TOASO ARCLK BIMAS PGSUS DOHOL ENKAI TKFEN KRDMD PETKM ULKER MGROS AEFES CCOLA OTKAR TSKB VESTL ALARK AKSA CIMSA GUBRF HEKTS SASA TAVHL".split()],
"israel":[s+".TA" for s in "TEVA LUMI POLI DSCT MZTF FIBI ICL BEZQ ESLT NICE TSEM AZRG DLEKG STRS ELTR SAE PTNR CEL HARL PHOE MGDL CLIS ISCN ORL ENOG ALHE AMOT GZT NVMI PAZ".split()],
"poland":[s+".WA" for s in "PKO PEO KGH PKN PZU SPL MBK ING BHW CPS OPL LPP CCC ACP TPE PGE JSW CDR KTY EUR BDX ATT CAR MIL ALR GTC ECH LWB".split()],
"small_europe":"VOE.VI OMV.VI EBS.VI ANDR.VI VER.VI POST.VI TKA.VI WIE.VI RBI.VI UQA.VI EVN.VI LNZ.VI EDP.LS GALP.LS JMT.LS BCP.LS SON.LS NVG.LS ALTR.LS COR.LS SEM.LS EGL.LS HTO.AT ETE.AT ALPHA.AT EUROB.AT TPEIR.AT OPAP.AT PPC.AT MYTIL.AT TITC.AT ELPE.AT MOH.AT LAMDA.AT ELLAKTOR.AT CEZ.PR KOMB.PR OTP.BD MOL.BD RICHTER.BD MTELEKOM.BD".split(),
"newzealand_chile":"FPH.NZ SPK.NZ AIA.NZ FBU.NZ MEL.NZ CEN.NZ EBO.NZ MFT.NZ RYM.NZ SKC.NZ AIR.NZ KPG.NZ IFT.NZ POT.NZ SKT.NZ VCT.NZ FRE.NZ GMT.NZ CHILE.SN BSANTANDER.SN BCI.SN COPEC.SN CMPC.SN FALABELLA.SN CENCOSUD.SN ENELAM.SN COLBUN.SN CAP.SN SQM-B.SN CCU.SN LTM.SN ANDINA-B.SN PARAUCO.SN ENTEL.SN AGUAS-A.SN VAPORES.SN ITAUCL.SN SONDA.SN".split(),
"argentina":[s+".BA" for s in "GGAL BMA YPFD PAMP TXAR ALUA TECO2 CEPU EDN TGSU2 TGNO4 SUPV CRES COME BYMA LOMA TRAN MIRG VALO BBAR IRSA BHIP LEDE MOLI".split()],
"saudi":[s+".SR" for s in "1120 2010 7010 1180 1010 1050 1060 1080 1150 2020 2280 4190 4280 2290 2060 2310 5110 7020 1211 2050 3030 3020 3040 3050 4003".split()]}
def one(a):
    g,s=a
    for k in range(3):
        try:
            r=requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}",params=dict(period1=315532800,period2=P1,interval="1d",events="div,split"),headers={"User-Agent":"Mozilla/5.0"},timeout=30)
            if r.status_code in (400,404): return s,None
            j=r.json()["chart"]["result"][0]; q=j["indicators"]["quote"][0]; ad=j["indicators"].get("adjclose",[{}])[0].get("adjclose",q["close"]); t=pd.to_datetime(j["timestamp"],unit="s",utc=True).tz_convert(j["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
            d=pd.DataFrame(dict(date=t,o=q["open"],h=q["high"],l=q["low"],c=q["close"],v=q["volume"],adj=ad)).dropna(subset=["c","adj"]); d=d[(d.date<"2025-07-01")&(d.c>0)&(d.adj>0)].drop_duplicates("date",keep="last"); return s,d.assign(m=s,g=g,etf=j["meta"].get("instrumentType"))
        except Exception as e: time.sleep(1.5+2*k)
    return s,None
if __name__=="__main__":
    old=set().union(*[set(pd.read_parquet(R+f+".parquet",columns=["m"]).m.unique()) for f in ("tech1/yahoo","r153_learn/reserve","r153_learn/reserve4")])
    old|={x[:-4].replace("_","=") for x in map(lambda f:f.split("/")[-1],glob.glob(R+"r153_info/y/*.csv"))}
    px=pd.read_parquet(R+"r153_news/px.parquet"); px["dv"]=px.c*px.v; tv=px.groupby("m").dv.median().sort_values(ascending=False); us=[m for m in tv.index if m not in old][:560]
    J=[(g,s) for g,L in U.items() for s in dict.fromkeys(L) if s not in old]+[("us",m) for m in us]; D=[]; bad=[]
    with cf.ThreadPoolExecutor(7) as ex:
        for s,d in ex.map(one,J): (bad.append(s) if d is None or len(d)<750 else D.append(d))
    A=pd.concat(D); A=A[A.etf=="EQUITY"].drop(columns="etf"); assert not set(A.m)&old and A.date.max()<pd.Timestamp("2025-07-01"); A.to_parquet(f"{O}/shares.parquet"); print(len(J),"asked",A.m.nunique(),"kept",A.date.min(),A.date.max(),"bad",len(bad),bad[:60]); print(A.groupby("g").agg(n=("m","nunique"),first=("date","min")))
