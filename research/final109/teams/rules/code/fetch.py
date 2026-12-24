"""FINAL-109 rules: downloads. Everything ends 30 June 2025 in the request."""
import json,os,sys,time,subprocess,urllib.parse,urllib.request
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
O='/tmp/e8/raw/f109_rules';P2=1751241600+86400-1
SH=dict(
goldfund="INIVX FSAGX VGPMX USERX TGLDX OPGSX BGEIX RYPMX SGGDX FKRCX UNWPX USAGX EPGFX GOLDX EKWAX PMPIX MIDSX ACGGX SCGDX",
miner="EGO NGD CGAU AUMN VGZ THM IAUX USAS EXK SVM MUX GORO TGB MTA SAND OR RGLD FNV DRD SA NG CMCL GAU GLDG IDR TRX USAU EQX SILV MAG FSM ASM ITRG HYMC CTGO PPTA CXDO VOXR GROY LGO XPL SBSW KGC.TO IMG.TO ELD.TO AGI.TO BTO.TO DPM.TO LUG.TO OGC.TO TXG.TO WDO.TO SSL.TO MND.TO KRR.TO CXB.TO PRU.TO LUN.TO ABRA.TO GGD.TO SMF.TO NGEX.TO AR.TO TKO.TO SBB.TO MAI.V GCM.TO RMS.AX RRL.AX WGX.AX PRU.AX RSG.AX SBM.AX GOR.AX EMR.AX CMM.AX BGL.AX DEG.AX SLR.AX RED.AX TIE.AX KCN.AX CHN.AX PAF.L CEY.L HOC.L SHG.L GGP.L RSG.L THX.L KEFI.L CMCL.L PDL.L",
cryptoshare="HUT BITF HIVE CLSK BTBT CAN EBON GREE WULF IREN CIFR CORZ BTDR GLXY.TO COIN BKKT ARBK.L BTCS SOS MIGI LMFA MGT ARGO.L BTCS SLNH BBIG GBTC DMG.V DGHI.V BIGG.CN FTRPF OBTC BITW NILE BTCM NCTY SDIG XNET",
newshare="AAON ABM ACIW AEIS AEO AGCO AIN AIT ALK ALKS AMKR AN ANF APOG ARCB ARW ASB ASH ASGN ATI AVA AVT AXL AZZ B BC BCO BCPC BDC BHE BIG BIO BKE BKH BLKB BMI BOH BRC BYD CACC CAKE CAL CALM CAR CASY CATY CBRL CBT CBU CCK CGNX CHDN CHE CHS CMC CNO CNX COLM CPRT CR CRS CRUS CW CWT DAR DCI DIOD DLX DNB DY EAT EGP EME ENS EPR EXP FCN FDS FICO FL FLO FLS FNB FOSL FUL FULT GATX GCO GES GGG GHC GNTX GPI GTLS HAE HAIN HE HELE HNI HOG HP HRB HUBB IBKR IBOC IDA IDCC IEX INGR IOSP ITRI JACK JBHT JBL JBLU JLL KAMN KBR KEX KFY KMT KNX LAD LANC LECO LII LPX LSCC LSTR MAN MANH MATX MDC MDU MEI MGRC MIDD MLI MMS MSA MSM MTRN MTX MUR MYGN NATI NBR NBTB NCR NEU NFG NJR NVR NYT ODFL ODP OGE OII OLN OSK PBI PDCO PII PNM POWI PTEN PZZA R RDN RGA RGR RMBS RPM RRC RS SAFM SAIA SANM SBH SCI SCL SEE SEIC SF SHOO SID SIG SKYW SLAB SLM SM SMTC SON SPWR SR SSD STLD SWN SWX SXI TDS TECH TEX THC THO THS TKR TREX TTC TTEK TTWO TUP TWI UFPI UGI UHS UMBF UNF URBN USM UTHR VAC VLY VMI VSH WABC WBS WDFC WERN WGO WLY WOR WSM WSO WTS WWD X ZD",
newforeign="ADS.DE BEI.DE FRE.DE FME.DE HEI.DE MTX.DE G1A.DE PUM.DE EVD.DE FNTN.DE AI.PA BN.PA CS.PA DG.PA EN.PA RI.PA SU.PA SW.PA TTE.PA VIE.PA PUB.PA ERF.PA ABF.L AV.L BNZL.L CPG.L CRDA.L EXPN.L HLMA.L IHG.L IMB.L JMAT.L LGEN.L NXT.L PRU.L PSON.L REL.L SGE.L SMIN.L SN.L SSE.L STAN.L SVT.L TW.L WPP.L WTB.L 4063.T 4503.T 4568.T 6098.T 6273.T 6301.T 6326.T 6367.T 6503.T 6594.T 6702.T 6861.T 6902.T 6954.T 6971.T 6981.T 7011.T 7269.T 7741.T 8001.T 8031.T 8316.T 8411.T 8591.T 8766.T 8801.T 9020.T 9433.T 9983.T 0002.HK 0003.HK 0006.HK 0011.HK 0012.HK 0017.HK 0066.HK 0101.HK 0144.HK 0267.HK 0386.HK 0688.HK 0939.HK 2388.HK 2628.HK ASIANPAINT.NS AXISBANK.NS BAJFINANCE.NS CIPLA.NS DRREDDY.NS GAIL.NS GRASIM.NS HEROMOTOCO.NS HINDUNILVR.NS KOTAKBANK.NS LT.NS M&M.NS MARUTI.NS NTPC.NS TITAN.NS ANZ.AX NAB.AX MQG.AX STO.AX WPL.AX ORG.AX SUN.AX AMP.AX BXB.AX COH.AX BMO.TO BNS.TO CM.TO CNR.TO IMO.TO MFC.TO SLF.TO TRP.TO MG.TO CTC-A.TO SAND.ST SKF-B.ST ELUX-B.ST INVE-B.ST SWED-A.ST SHB-A.ST TEL2-B.ST TELIA.ST DSV.CO CARL-B.CO COLO-B.CO TEL.OL ORK.OL STB.OL YAR.OL UPM.HE STERV.HE FORTUM.HE KNEBV.HE GEBN.SW GIVN.SW SCMN.SW SREN.SW BAER.SW ACX.MC ACS.MC FER.MC MAP.MC G.MI TIT.MI PRY.MI AGN.AS HEIA.AS KPN.AS RAND.AS WKL.AS UCB.BR KBC.BR SOLB.BR",
cta="RYMFX AQMIX ASFYX PQTIX AMFAX EQCHX LCSAX MFTFX WTMF FMF CTA KMLM DBMF AHLIX CSAIX FUTS NATIX GPFAX RYIFX DXMFX AMFNX TFSHX GMSSX WDTI CCRSX MHFAX HFXAX ABYIX SRPFX LFMAX EVOIX")
def y(a):
    k,m=a;f=f"{O}/y/{urllib.parse.quote(m,safe='')}.json"
    if os.path.exists(f) and os.path.getsize(f)>400:return
    for h in('query1','query2'):
        subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0','-o',f,f'https://{h}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(m)}?period1=-1500000000&period2={P2}&interval=1d&events=div%2Csplit'])
        if os.path.exists(f) and os.path.getsize(f)>400:return
        time.sleep(1.5)
def yahoo():
    import numpy as np
    os.makedirs(f'{O}/y',exist_ok=True);A=list(dict.fromkeys((k,m) for k,s in SH.items() for m in s.split()))
    with ThreadPoolExecutor(6) as e:list(e.map(y,A))
    L=[];bad=[]
    for k,m in A:
        try:
            j=json.load(open(f"{O}/y/{urllib.parse.quote(m,safe='')}.json"))['chart']['result'][0];q=j['indicators']['quote'][0];ad=j['indicators'].get('adjclose',[{}])[0].get('adjclose') or q['close'];tz=j['meta'].get('exchangeTimezoneName','UTC')
            t=pd.to_datetime(np.array(j['timestamp'],'int64'),unit='s',utc=True).tz_convert(tz).tz_localize(None).normalize();d=pd.DataFrame(dict(date=t,o=q['open'],h=q['high'],l=q['low'],c=q['close'],v=q['volume'],adj=ad));d=d.astype({x:float for x in ('o','h','l','c','v','adj')});d=d[(d.c>0)&(d.adj>0)&(d.date<'2025-07-01')].drop_duplicates('date');assert len(d)>400;d['m'],d['kind']=m,k;L.append(d)
        except Exception as e:bad.append((k,m))
    d=pd.concat(L);d.to_parquet(f'{O}/new.parquet');print('bad',len(bad),bad);g=d.groupby(['kind','m']).date.agg(['min','max','count']).reset_index();print(g.groupby('kind').agg(n=('m','size'),first=('min','min'),med=('count','median')));print(g[g.kind.isin(['goldfund','cta'])].to_string())
def cm():
    R=json.load(open('/tmp/work/f109_rules/cat.json'));bn=pd.read_parquet('/tmp/e8/raw/income/coins.parquet',columns=['s','date']).groupby('s').date.agg(['min','max'])
    A=[a for a,f,l in R if f<'2024-01-01'];print(len(A));L=[];tok=0
    for i in range(0,len(A),12):
        u='https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?'+urllib.parse.urlencode(dict(assets=','.join(A[i:i+12]),metrics='PriceUSD',frequency='1d',start_time='2010-01-01',end_time='2025-06-30',page_size=10000))
        while u:
            for t in range(6):
                try:d=json.load(urllib.request.urlopen(u,timeout=90));break
                except Exception as e:time.sleep(4+4*t);d=None
            if d is None:print('fail',A[i:i+12]);break
            L+=[(x['asset'],x['time'][:10],x.get('PriceUSD')) for x in d['data']];u=d.get('next_page_url');time.sleep(.7)
    d=pd.DataFrame(L,columns=['s','date','p']);d['p']=pd.to_numeric(d.p);d['date']=pd.to_datetime(d.date);d=d[(d.p>0)&(d.date<'2025-07-01')];d.to_parquet(f'{O}/cm.parquet');print(d.s.nunique(),len(d),d.date.min(),d.date.max())
def hourly():
    """Binance hourly summaries of coins (not Project 226's ten, not Bitcoin) from listing to November 2021."""
    import io,zipfile
    bn=pd.read_parquet('/tmp/e8/raw/income/coins.parquet',columns=['s','date']);bn=bn.groupby('s').date.agg(['min','max','size']);TEN=[t+'USDT' for t in 'BTC ETH SOL XRP DOGE ADA LTC LINK BCH AVAX DOT'.split()];ST=('USDC','BUSD','TUSD','FDUSD','USDP','DAI','EUR','GBP','PAX','USDS','SUSD','AUD','UST','WBTC')
    S=[s for s in bn.index[(bn['min']<'2021-01-01')] if s not in TEN and not s.startswith(ST) and not s.endswith(('UPUSDT','DOWNUSDT','BULLUSDT','BEARUSDT'))];print(len(S),flush=True);J=[(s,str(m)) for s in S for m in pd.period_range(bn.loc[s,'min'],min(bn.loc[s,'max'],pd.Timestamp('2021-11-30')),freq='M')];print(len(J),flush=True)
    def g(a):
        s,m=a;u=f'https://data.binance.vision/data/spot/monthly/klines/{s}/1h/{s}-1h-{m}.zip'
        for t in range(3):
            try:
                z=urllib.request.urlopen(u,timeout=60).read();d=pd.read_csv(zipfile.ZipFile(io.BytesIO(z)).open(f'{s}-1h-{m}.csv'),header=None,usecols=[0,1,2,3,4]);d.columns=['t','o','hi','lo','c'];d['s']=s;return d
            except Exception as e:
                if '404' in str(e):return None
                time.sleep(1)
    with ThreadPoolExecutor(8) as e:L=[x for x in e.map(g,J) if x is not None]
    d=pd.concat(L);d['h']=d.t//3600000;d=d.drop(columns='t').drop_duplicates(['s','h']);d.to_parquet(f'{O}/h1_early.parquet');print(d.s.nunique(),len(d),pd.to_datetime(d.h.min()*3600,unit='s'),pd.to_datetime(d.h.max()*3600,unit='s'))
globals()[sys.argv[1]]()
