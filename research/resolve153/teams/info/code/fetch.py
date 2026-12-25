"""RESOLVE-153 info: downloads. Every request ends 30 June 2025. usage: fetch.py yahoo|fred|cot|cm|stable|wiki"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
R = "/tmp/e8/raw/r153_info"; os.makedirs(f"{R}/y", exist_ok=True); os.makedirs(f"{R}/wiki", exist_ok=True); P2 = 1751241600   # 30 June 2025 00:00 UTC
def get(u, ua="Mozilla/5.0", t=60, n=4):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": ua} if ua else {}), timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 403, 404): raise
            err = e; time.sleep((8 if e.code == 429 else 1) * 2 ** k)
        except Exception as e: err = e; time.sleep(2 ** k)
    raise err
FUT = "6C 6S 6N 6M 6L 6Z HE GF PA PL ZL ZM ZO ZR CC OJ LBS LBR RB YM RTY ZT ZF DX VX NKD KE DC BTC ETH GC SI HG CL HO NG ZC ZS ZW KC SB CT LE ZN ZB 6E 6J 6B 6A ES NQ".split()
MIN = "^XAU ^HUI NEM GDX GDXJ SIL SILJ PAAS CDE HL AG SSRM FCX SCCO COPX TECK HBM ERO XOM CVX COP OXY HES APA MRO DVN EOG XOP XLE OIH EQT RRC AR CTRA CHK EXE CNX WY LPX PCH RYN SBSW AMS.JO IMP.JO NPH.JO ANGPY IMPUY".split()
CEF = "PHYS PSLV SPPP CEF SVRZF MNT.TO MNS.TO CEF.TO PHYS.TO OBTC BITW GBTC ETHE ETCG LTCN BCHG GLD SLV PPLT ASA KF MXF MXE TWN IFN IIF CHN GF JEQ SWZ EEA TDF CEE SGF SNF IF TKF APB CH IAF NKX EWY EWW EWT EWG EWJ EWL FXI EPI INDA EWU EWP EWA ECH EIDO THD TUR VGK EZU AAXJ EWS EWQ EWI TTF GRR SPE BIF GCV ADX GAM TY USA CET".split()
NAV = "XKFFX XKFXX XMXFX XMXEX XTWNX XIFNX XIIFX XCHNX XGFNX XJEQX XSWZX XEEAX XTDFX XCEEX XAPBX XCHXX XIAFX XGRRX XADXX XGAMX XTYXX XUSAX XCETX XASAX XGCVX XGABX XZTRX XPDIX XBIFX XGGNX XBGRX XBCXX XBMEX XTKFX XNWNX XNMLX XTYGX XKYNX XHQHX XHQLX XRQIX XRNPX XUTFX XUTGX XDNPX XETYX XBDJX XGDVX XJFRX XPTYX XPCNX XPHKX XNEAX XNADX XNVGX XNUVX XMUCX XAWFX XEVVX XEVTX XHYTX XDPGX".split()
UND = {"X" + s + "X": s for s in "KF".split()}
METAL = "GOLDBEES.NS 518880.SS 1540.T 1542.T 1541.T GLDTR.IS 411060.KS CNY=X INR=X JPY=X TRY=X KRW=X EURUSD=X CHF=X DX-Y.NYB ^GSPC ^VIX ^VIX9D ^VIX3M ^GVZ ^OVX ^VXN ^RVX ^VXD ^IXIC ^RUT ^DJI ^NDX ^N225 ^STOXX50E ^GDAXI ^FTSE EEM TLT USO FXE GLD SLV QQQ IWM DIA AAPL AMZN GS GOOG IBM XLE EWZ FXI SPY SHY IEF HYG".split()
SH = """SAP.DE SIE.DE ALV.DE BAS.DE BAYN.DE BMW.DE DBK.DE DTE.DE EOAN.DE RWE.DE LIN.DE MBG.DE VOW3.DE MUV2.DE HEN3.DE ADS.DE LHA.DE CBK.DE HEI.DE IFX.DE MRK.DE FRE.DE CON.DE TKA.DE
BP.L SHEL.L HSBA.L BARC.L LLOY.L NWG.L VOD.L GSK.L AZN.L ULVR.L DGE.L RIO.L AAL.L TSCO.L SBRY.L BA.L RR.L BT-A.L NG.L PRU.L AV.L LGEN.L WPP.L STAN.L MKS.L
7203.T 6758.T 8306.T 9984.T 7267.T 6501.T 6502.T 8058.T 8031.T 4502.T 6301.T 9432.T 9433.T 8411.T 8316.T 7751.T 5401.T 6752.T 6954.T 8035.T 4063.T 7201.T 9020.T 8801.T
MC.PA OR.PA SAN.PA TTE.PA BNP.PA GLE.PA ACA.PA AIR.PA CS.PA BN.PA SU.PA DG.PA EN.PA RNO.PA VIE.PA CAP.PA ML.PA ORA.PA KER.PA HO.PA AI.PA SGO.PA
BHP.AX CBA.AX WBC.AX ANZ.AX NAB.AX WES.AX WOW.AX TLS.AX CSL.AX RIO.AX QAN.AX STO.AX WDS.AX MQG.AX ORG.AX SUN.AX QBE.AX BXB.AX AMP.AX FMG.AX
RY.TO TD.TO BNS.TO BMO.TO CM.TO ENB.TO SU.TO CNQ.TO TRP.TO CNR.TO CP.TO ABX.TO BCE.TO T.TO MFC.TO SLF.TO TECK-B.TO IMO.TO CVE.TO NTR.TO
0005.HK 0001.HK 0002.HK 0003.HK 0006.HK 0011.HK 0012.HK 0016.HK 0017.HK 0019.HK 0066.HK 0101.HK 0267.HK 0293.HK 0388.HK 0700.HK 0762.HK 0857.HK 0883.HK 0941.HK
RELIANCE.NS TCS.NS INFY.NS HDFCBANK.NS ICICIBANK.NS SBIN.NS ITC.NS LT.NS HINDUNILVR.NS BHARTIARTL.NS ONGC.NS TATASTEEL.NS TATAMOTORS.NS MARUTI.NS SUNPHARMA.NS WIPRO.NS AXISBANK.NS NTPC.NS HINDALCO.NS CIPLA.NS""".split()
def yah(s):
    f = f"{R}/y/{s.replace('^', '').replace('=', '_')}.csv"
    if os.path.exists(f): return f"{s} have"
    try: r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=-1325635200&period2={P2}&interval=1d&events=div%2Csplit", n=3))["chart"]["result"][0]
    except Exception as e: return f"{s} FAILED {repr(e)[:60]}"
    q = r["indicators"]["quote"][0]
    if "timestamp" not in r: return f"{s} FAILED empty"
    ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(); a = pd.DataFrame(dict(c=q["close"], v=q["volume"], h=q["high"], l=q["low"], adj=(r["indicators"].get("adjclose") or [{}])[0].get("adjclose", q["close"])), ix).dropna(subset=["c"]); a = a[~a.index.duplicated(keep="last")]; a = a[a.index < "2025-07-01"]
    if len(a) < 100: return f"{s} FAILED short"
    a.to_csv(f); return f"{s} {len(a)} {a.index[0].date()}"
def yahoo():
    PR = [n[1:-1] for n in NAV]   # price of each fund whose value we have (added after the first download; no outcome seen)
    L = list(dict.fromkeys(PR + ["CAD=X"] + [m + "=F" for m in FUT] + MIN + CEF + NAV + METAL + SH))
    with ThreadPoolExecutor(6) as ex: O = list(ex.map(yah, L))
    print(len(L), "ok", sum("FAILED" not in o for o in O)); print("\n".join(o for o in O if "FAILED" in o)); print(" | ".join(o for o in O if "FAILED" not in o and " have" not in o))
def fred():
    for s in "ECBASSETSW JPNASSETS BOGMBASE BASE AMBSL CPIAUCNS DGS10 DGS2 DTWEXM DTWEXBGS TB3MS VXOCLS VIXCLS GVZCLS OVXCLS EVZCLS VXEEMCLS VXNCLS RVXCLS VXDCLS VXGDXCLS VXSLVCLS VXXLECLS VXAPLCLS VXAZNCLS VXGSCLS VXGOGCLS VXIBMCLS VXEWZCLS VXFXICLS VXTYN".split():
        try: t = get(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={s}&cosd=1950-01-01&coed=2025-06-30", ua=None, n=3).decode(); open(f"{R}/{s}.csv", "w").write(t); L = t.strip().split("\n"); print(s, len(L), L[1], L[-1])
        except Exception as e: print(s, "FAILED", repr(e)[:100])
CODE = {"6C": "090741", "6S": "092741", "6N": "112741", "6M": "095741", "6L": "102741", "6Z": "122741", "HE": "054642", "GF": "061641", "PA": "075651", "PL": "076651", "ZL": "007601", "ZM": "026603", "ZO": "004603", "ZR": "039601", "CC": "073732", "OJ": "040701", "LBS": "058643", "LBR": "058644", "RB": "111659", "YM": "124603", "RTY": "239742", "ZT": "042601", "ZF": "044601", "DX": "098662", "VX": "1170E1", "NKD": "240741", "KE": "001612", "DC": "052641", "BTC": "133741", "ETH": "146021"}
def cot():
    def one(m):
        q = urllib.parse.urlencode({"$where": f"cftc_contract_market_code='{CODE[m]}' and report_date_as_yyyy_mm_dd<'2025-07-01'", "$limit": 5000, "$order": "report_date_as_yyyy_mm_dd", "$select": "report_date_as_yyyy_mm_dd,market_and_exchange_names,open_interest_all,noncomm_positions_long_all,noncomm_positions_short_all"}); a = pd.DataFrame(json.loads(get(f"https://publicreporting.cftc.gov/resource/6dca-aqww.json?{q}"))); a["m"] = m; return a
    with ThreadPoolExecutor(3) as ex: a = pd.concat(ex.map(one, CODE))
    a.to_parquet(f"{R}/cot.parquet"); print(a.groupby("m").agg(a=("report_date_as_yyyy_mm_dd", "min"), z=("report_date_as_yyyy_mm_dd", "max"), n=("m", "size"), name=("market_and_exchange_names", "last")))
def cm():
    A = []; u = "https://community-api.coinmetrics.io/v4/catalog-v2/asset-metrics?metrics=AdrActCnt,HashRate,CapMVRVCur,PriceUSD&page_size=1000"
    while u: j = json.loads(get(u)); A += j["data"]; u = j.get("next_page_url")
    S = {}
    for a in A:
        k = {m["metric"] for m in a["metrics"] for q in m["frequencies"] if q.get("community") and q["frequency"] == "1d"}
        if {"PriceUSD"} <= k and k & {"AdrActCnt", "HashRate"}: S[a["asset"]] = sorted(k)
    print(len(S), {a: "".join(m[0] for m in k) for a, k in S.items()}); json.dump(S, open(f"{R}/cm_cat.json", "w"))
    def one(a):
        L = []; f = f"{R}/cm_{a}.csv"
        if os.path.exists(f): return
        try:
            u = f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={a}&metrics={','.join(S[a])}&start_time=2010-07-01&end_time=2025-06-30&page_size=10000"
            while u: j = json.loads(get(u, n=6)); L += j["data"]; u = j.get("next_page_url"); time.sleep(.6)
            d = pd.DataFrame(L); d["time"] = d.time.str[:10]; d[d.time < "2025-07-01"].to_csv(f, index=False)
        except Exception as e: print(a, repr(e)[:80], flush=True)
    with ThreadPoolExecutor(2) as ex: list(ex.map(one, S))
    print("done", len([f for f in os.listdir(R) if f.startswith("cm_")]))
def stable():
    for c, k in {"Ethereum": "ETH", "Tron": "TRX", "BSC": "BNB", "Avalanche": "AVAX", "Solana": "SOL", "Polygon": "MATIC", "Fantom": "FTM", "Near": "NEAR", "Algorand": "ALGO", "Celo": "CELO", "Cardano": "ADA", "Tezos": "XTZ", "Hedera": "HBAR", "Aptos": "APT", "Sui": "SUI", "TON": "TON", "Osmosis": "OSMO", "Cronos": "CRO", "EOS": "EOS", "Stellar": "XLM", "Polkadot": "DOT", "Kava": "KAVA", "Harmony": "ONE", "Moonbeam": "GLMR", "Moonriver": "MOVR", "Arbitrum": "ARB", "Optimism": "OP", "Klaytn": "KLAY", "Elrond": "EGLD", "Waves": "WAVES", "NEO": "NEO", "Icon": "ICX", "Vechain": "VET", "Terra": "LUNA", "Conflux": "CFX", "Metis": "METIS", "Boba": "BOBA", "Gnosis": "GNO", "Theta": "THETA", "Mantle": "MNT", "Starknet": "STRK", "XRPL": "XRP", "Sei": "SEI", "Filecoin": "FIL", "ICP": "ICP", "Astar": "ASTR", "Zilliqa": "ZIL", "IoTeX": "IOTX", "Ontology": "ONT", "Flow": "FLOW"}.items():
        try: j = json.loads(get(f"https://stablecoins.llama.fi/stablecoincharts/{urllib.parse.quote(c)}", n=3)); s = pd.Series({pd.Timestamp(int(r["date"]), unit="s"): float(sum((r.get("totalCirculatingUSD") or r["totalCirculating"]).values())) for r in j if int(r["date"]) < 1751241600 + 86400}); s = s[s.index < "2025-07-01"]; s.to_frame("v").to_csv(f"{R}/st_{k}.csv"); print(k, len(s), s.index[0].date(), round(s.iloc[-1] / 1e6), end=" | ")
        except Exception as e: print(c, "FAILED", repr(e)[:60], end=" | ")
W = {**dict(AAPL="Apple_Inc.", MSFT="Microsoft", AMZN="Amazon_(company)", INTC="Intel", CSCO="Cisco", ORCL="Oracle_Corporation", IBM="IBM", QCOM="Qualcomm", TXN="Texas_Instruments", AMD="AMD", BA="Boeing", CAT="Caterpillar_Inc.", GE="General_Electric", MMM="3M", HON="Honeywell", LMT="Lockheed_Martin", F="Ford_Motor_Company", GM="General_Motors", T="AT%26T", VZ="Verizon", CMCSA="Comcast", DIS="The_Walt_Disney_Company", MCD="McDonald%27s", SBUX="Starbucks", KO="The_Coca-Cola_Company", PEP="PepsiCo", PG="Procter_%26_Gamble", WMT="Walmart", TGT="Target_Corporation", COST="Costco", HD="Home_Depot", LOW="Lowe%27s", NKE="Nike,_Inc.", JNJ="Johnson_%26_Johnson", PFE="Pfizer", MRK="Merck_%26_Co.", ABT="Abbott_Laboratories", LLY="Eli_Lilly_and_Company", BMY="Bristol_Myers_Squibb", AMGN="Amgen", GILD="Gilead_Sciences", UNH="UnitedHealth_Group", CVS="CVS_Health", JPM="JPMorgan_Chase", BAC="Bank_of_America", WFC="Wells_Fargo", C="Citigroup", GS="Goldman_Sachs", MS="Morgan_Stanley", AXP="American_Express", USB="U.S._Bancorp", AIG="American_International_Group", XOM="ExxonMobil", CVX="Chevron_Corporation", COP="ConocoPhillips", OXY="Occidental_Petroleum", SLB="SLB", HAL="Halliburton", NEM="Newmont", FCX="Freeport-McMoRan", DD="DuPont", DE="John_Deere", EBAY="EBay", BBY="Best_Buy")}
def wiki():
    ua = "research-script/1.0 (generic client)"; ok = 0
    for s, a in W.items():
        f = f"{R}/wiki/{s}.json"
        if os.path.exists(f): ok += 1; continue
        try: j = json.loads(get(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{a}/daily/20150701/20250630", ua=ua, n=3)); json.dump({i["timestamp"][:8]: i["views"] for i in j["items"]}, open(f, "w")); ok += 1
        except Exception as e: print(s, repr(e)[:80], flush=True)
        time.sleep(1.)
    print("wiki", ok, "of", len(W))
for k in sys.argv[1:]:
    try: globals()[k]()
    except Exception as e: print(k, "FAILED", repr(e)[:300])
